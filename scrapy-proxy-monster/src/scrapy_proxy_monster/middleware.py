"""The proxy.monster downloader middleware.

Credential formats (https://github.com/proxy-monster/docs/blob/main/docs/proxies/connection.md):

* residential: targeting and session go after the password,
  ``pass_country-US_lifetime-10_session-a1b2c3d4``;
* rotating datacenter and IPv6: the session goes in the username,
  ``user-session-a1b2c3d4``.
"""

from __future__ import annotations

import logging
import os
import re
import secrets
from typing import Optional
from urllib.parse import quote

from scrapy import signals
from scrapy.exceptions import NotConfigured

logger = logging.getLogger(__name__)

DEFAULT_HOST = "gw.proxy.monster"
DEFAULT_PORT = 1080
MODES = ("residential", "username")
SESSIONS = ("rotating", "sticky")
_COUNTRY = re.compile(r"^[A-Za-z]{2}$")
_SESSION_ID = re.compile(r"^[A-Za-z0-9]{1,32}$")

META_COUNTRY = "proxy_monster_country"
META_SESSION = "proxy_monster_session"
META_BAN_RETRIES = "proxy_monster_ban_retries"


def new_session_id() -> str:
    """A random 8-character session id (letters and digits only)."""
    return secrets.token_hex(4)


def build_proxy_url(
    username: str,
    password: str,
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    country: Optional[str] = None,
    session_id: Optional[str] = None,
    session_minutes: int = 10,
    mode: str = "residential",
    scheme: str = "http",
) -> str:
    """Build a proxy URL with the targeting and session suffixes applied.

    >>> build_proxy_url("user", "pass", country="us")
    'http://user:pass_country-US@gw.proxy.monster:1080'
    >>> build_proxy_url("user", "pass", country="DE", session_id="a1b2c3d4")
    'http://user:pass_country-DE_lifetime-10_session-a1b2c3d4@gw.proxy.monster:1080'
    >>> build_proxy_url("user", "pass", port=7777, session_id="a1b2", mode="username")
    'http://user-session-a1b2:pass@gw.proxy.monster:7777'
    """
    if not username or not password:
        raise ValueError("username and password are required")
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}, got {mode!r}")
    if country is not None and not _COUNTRY.match(country):
        raise ValueError(f"country must be an ISO 3166-1 alpha-2 code such as US, got {country!r}")
    if session_id is not None and not _SESSION_ID.match(session_id):
        raise ValueError("session id must be 1-32 letters or digits")
    if not 1 <= int(session_minutes) <= 1440:
        raise ValueError("session_minutes must be between 1 and 1440")

    user, pwd = username, password
    if mode == "residential":
        if country:
            pwd += f"_country-{country.upper()}"
        if session_id:
            pwd += f"_lifetime-{int(session_minutes)}_session-{session_id}"
    elif session_id:
        user += f"-session-{session_id}"

    return f"{scheme}://{quote(user, safe='')}:{quote(pwd, safe='')}@{host}:{int(port)}"


class ProxyMonsterMiddleware:
    """Send requests through proxy.monster.

    Enable it in ``settings.py``::

        DOWNLOADER_MIDDLEWARES = {
            "scrapy_proxy_monster.ProxyMonsterMiddleware": 740,
        }
        PROXY_MONSTER_USERNAME = "..."   # or the env var of the same name
        PROXY_MONSTER_PASSWORD = "..."
        PROXY_MONSTER_COUNTRY = "US"     # optional

    Per request, ``meta`` may carry ``proxy_monster_country`` (overrides the
    setting), ``proxy_monster_session`` (a session id: keeps the same IP for
    every request that carries it) or ``dont_proxy`` (skip the proxy).
    """

    def __init__(self, settings, stats=None):
        if not settings.getbool("PROXY_MONSTER_ENABLED", True):
            raise NotConfigured("PROXY_MONSTER_ENABLED is False")
        self.username = settings.get("PROXY_MONSTER_USERNAME") or os.environ.get("PROXY_MONSTER_USERNAME")
        self.password = settings.get("PROXY_MONSTER_PASSWORD") or os.environ.get("PROXY_MONSTER_PASSWORD")
        if not self.username or not self.password:
            raise NotConfigured(
                "Set PROXY_MONSTER_USERNAME and PROXY_MONSTER_PASSWORD "
                "(in settings or in the environment) to use proxy.monster"
            )
        self.host = settings.get("PROXY_MONSTER_HOST") or os.environ.get("PROXY_MONSTER_HOST") or DEFAULT_HOST
        self.port = settings.getint("PROXY_MONSTER_PORT", 0) or int(os.environ.get("PROXY_MONSTER_PORT") or DEFAULT_PORT)
        self.country = settings.get("PROXY_MONSTER_COUNTRY")
        self.mode = settings.get("PROXY_MONSTER_MODE", "residential")
        self.session = settings.get("PROXY_MONSTER_SESSION", "rotating")
        self.session_minutes = settings.getint("PROXY_MONSTER_SESSION_MINUTES", 10)
        self.ban_codes = set(settings.getlist("PROXY_MONSTER_BAN_CODES", [403, 429]))
        self.ban_codes = {int(c) for c in self.ban_codes}
        self.max_ban_retries = settings.getint("PROXY_MONSTER_MAX_BAN_RETRIES", 3)
        if self.session not in SESSIONS:
            raise NotConfigured(f"PROXY_MONSTER_SESSION must be one of {SESSIONS}")
        if self.mode not in MODES:
            raise NotConfigured(f"PROXY_MONSTER_MODE must be one of {MODES}")
        self.stats = stats
        # One spider-wide session id in sticky mode; replaced when it gets banned.
        self.sticky_id = new_session_id() if self.session == "sticky" else None
        # Validate the settings once, early, with the same rules as every request.
        self._url(self.country, self.sticky_id)

    @classmethod
    def from_crawler(cls, crawler):
        mw = cls(crawler.settings, getattr(crawler, "stats", None))
        crawler.signals.connect(mw.spider_opened, signal=signals.spider_opened)
        return mw

    def spider_opened(self, spider):
        logger.info(
            "proxy.monster: %s:%s, country=%s, session=%s",
            self.host, self.port, self.country or "any", self.session,
        )

    def _url(self, country, session_id):
        return build_proxy_url(
            self.username, self.password, self.host, self.port,
            country=country, session_id=session_id,
            session_minutes=self.session_minutes, mode=self.mode,
        )

    def _inc(self, key):
        if self.stats is not None:
            self.stats.inc_value(f"proxy_monster/{key}")

    def process_request(self, request, spider=None):
        if request.meta.get("dont_proxy"):
            return None
        if "proxy" in request.meta and not request.meta.get("_proxy_monster"):
            return None  # the spider chose its own proxy for this request
        country = request.meta.get(META_COUNTRY, self.country)
        session_id = request.meta.get(META_SESSION, self.sticky_id)
        request.meta["proxy"] = self._url(country, session_id)
        request.meta["_proxy_monster"] = True
        self._inc("requests")
        return None

    def process_response(self, request, response, spider=None):
        if not request.meta.get("_proxy_monster") or response.status not in self.ban_codes:
            return response
        if response.status == 407:
            logger.error("proxy.monster: 407 from the gateway, check the username, password and suffixes")
            return response
        tries = request.meta.get(META_BAN_RETRIES, 0) + 1
        if tries > self.max_ban_retries:
            self._inc("ban_gave_up")
            logger.warning("proxy.monster: gave up on %s after %d banned attempts", request.url, tries - 1)
            return response
        self._inc(f"ban/{response.status}")
        meta = dict(request.meta)
        meta[META_BAN_RETRIES] = tries
        meta.pop("proxy", None)
        meta.pop("_proxy_monster", None)
        # A sticky IP that got banned is dropped: the retry gets a new one.
        if META_SESSION in meta:
            meta[META_SESSION] = new_session_id()
        elif self.sticky_id is not None:
            self.sticky_id = new_session_id()
        headers = request.headers.copy()
        headers.pop(b"Proxy-Authorization", None)
        logger.debug("proxy.monster: %s on %s, retry %d with a new IP", response.status, request.url, tries)
        return request.replace(meta=meta, headers=headers, dont_filter=True)
