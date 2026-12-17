"""proxy.monster with requests: rotating, sticky session, country, SOCKS5, retries.

    export PROXY_MONSTER_USERNAME=... PROXY_MONSTER_PASSWORD=...
    python example.py
"""

import os
import random
import secrets
import time
from urllib.parse import quote

import requests

HOST = os.environ.get("PROXY_MONSTER_HOST", "gw.proxy.monster")
HTTP_PORT = int(os.environ.get("PROXY_MONSTER_PORT", "1080"))
SOCKS_PORT = int(os.environ.get("PROXY_MONSTER_SOCKS_PORT", "1081"))


def proxy_url(country=None, session=None, minutes=10, scheme="http", host=HOST, port=None):
    """Residential: country and session go after the password."""
    user = os.environ["PROXY_MONSTER_USERNAME"]
    password = os.environ["PROXY_MONSTER_PASSWORD"]
    if country:
        password += f"_country-{country.upper()}"
    if session:
        password += f"_lifetime-{minutes}_session-{session}"
    if port is None:
        port = SOCKS_PORT if scheme.startswith("socks") else HTTP_PORT
    return f"{scheme}://{quote(user, safe='')}:{quote(password, safe='')}@{host}:{port}"


def proxies(url):
    return {"http": url, "https": url}


RETRY = {429, 500, 502, 503, 504}


def fetch(url, proxy, tries=4, session=None):
    """GET with back-off. A 407 means wrong credentials: no point retrying."""
    http = session or requests
    for attempt in range(tries):
        try:
            r = http.get(url, proxies=proxies(proxy), timeout=(10, 30))
        except requests.exceptions.ProxyError:
            raise
        except (requests.ConnectionError, requests.Timeout):
            r = None
        if r is not None and r.status_code not in RETRY:
            return r
        retry_after = r.headers.get("Retry-After", "") if r is not None else ""
        time.sleep(min(int(retry_after) if retry_after.isdigit() else 2 ** attempt + random.random(), 60))
    raise RuntimeError(f"gave up on {url} after {tries} tries")


if __name__ == "__main__":
    ip = "https://api64.ipify.org"
    print("rotating, US:")
    for _ in range(3):
        print(" ", fetch(ip, proxy_url(country="US")).text)

    print("sticky 10 min, DE:")
    sticky = proxy_url(country="DE", session=secrets.token_hex(4))
    with requests.Session() as s:
        for _ in range(3):
            print(" ", fetch(ip, sticky, session=s).text)

    print("SOCKS5 (pip install 'requests[socks]'):")
    print(" ", fetch(ip, proxy_url(country="GB", scheme="socks5h")).text)
