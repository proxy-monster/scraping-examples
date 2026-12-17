"""Tests that run without a proxy.monster account: no network, fake credentials."""

import pytest
from scrapy import Request, Spider
from scrapy.exceptions import NotConfigured
from scrapy.http import HtmlResponse
from scrapy.settings import Settings
from scrapy.utils.test import get_crawler

from scrapy_proxy_monster import ProxyMonsterMiddleware, build_proxy_url

FAKE = {"PROXY_MONSTER_USERNAME": "demo-user", "PROXY_MONSTER_PASSWORD": "demo-pass"}


class DemoSpider(Spider):
    name = "demo"


def make(**extra):
    crawler = get_crawler(DemoSpider, settings_dict={**FAKE, **extra})
    return ProxyMonsterMiddleware.from_crawler(crawler), crawler


def test_url_formats():
    assert build_proxy_url("u", "p") == "http://u:p@gw.proxy.monster:1080"
    assert build_proxy_url("u", "p", country="gb", session_id="abc", session_minutes=30) == (
        "http://u:p_country-GB_lifetime-30_session-abc@gw.proxy.monster:1080"
    )
    assert build_proxy_url("u", "p", host="h", port=7777, session_id="s1", mode="username") == "http://u-session-s1:p@h:7777"


def test_special_characters_are_escaped():
    assert build_proxy_url("u@x", "p:w/d") == "http://u%40x:p%3Aw%2Fd@gw.proxy.monster:1080"


@pytest.mark.parametrize("kwargs", [{"country": "USA"}, {"session_id": "bad id"}, {"session_minutes": 0}, {"mode": "x"}])
def test_bad_values_are_refused(kwargs):
    with pytest.raises(ValueError):
        build_proxy_url("u", "p", **kwargs)


def test_not_configured_without_credentials(monkeypatch):
    monkeypatch.delenv("PROXY_MONSTER_USERNAME", raising=False)
    monkeypatch.delenv("PROXY_MONSTER_PASSWORD", raising=False)
    with pytest.raises(NotConfigured):
        ProxyMonsterMiddleware(Settings())


def test_credentials_from_environment(monkeypatch):
    monkeypatch.setenv("PROXY_MONSTER_USERNAME", "env-user")
    monkeypatch.setenv("PROXY_MONSTER_PASSWORD", "env-pass")
    mw = ProxyMonsterMiddleware(Settings())
    req = Request("https://example.com")
    mw.process_request(req)
    assert req.meta["proxy"] == "http://env-user:env-pass@gw.proxy.monster:1080"


def test_rotating_with_country():
    mw, crawler = make(PROXY_MONSTER_COUNTRY="US")
    req = Request("https://example.com")
    assert mw.process_request(req) is None
    assert req.meta["proxy"] == "http://demo-user:demo-pass_country-US@gw.proxy.monster:1080"
    assert crawler.stats.get_value("proxy_monster/requests") == 1


def test_per_request_country_and_session():
    mw, _ = make(PROXY_MONSTER_COUNTRY="US")
    req = Request("https://example.com", meta={"proxy_monster_country": "FR", "proxy_monster_session": "cart42"})
    mw.process_request(req)
    assert req.meta["proxy"].endswith(":demo-pass_country-FR_lifetime-10_session-cart42@gw.proxy.monster:1080")


def test_sticky_mode_shares_one_session():
    mw, _ = make(PROXY_MONSTER_SESSION="sticky", PROXY_MONSTER_SESSION_MINUTES=5)
    a, b = Request("https://example.com/a"), Request("https://example.com/b")
    mw.process_request(a)
    mw.process_request(b)
    assert a.meta["proxy"] == b.meta["proxy"]
    assert "_lifetime-5_session-" in a.meta["proxy"]


def test_dont_proxy_and_own_proxy_are_left_alone():
    mw, _ = make()
    skip = Request("https://example.com", meta={"dont_proxy": True})
    own = Request("https://example.com", meta={"proxy": "http://other:3128"})
    mw.process_request(skip)
    mw.process_request(own)
    assert "proxy" not in skip.meta
    assert own.meta["proxy"] == "http://other:3128"


def test_ban_gets_a_new_ip_then_gives_up():
    mw, crawler = make(PROXY_MONSTER_SESSION="sticky", PROXY_MONSTER_MAX_BAN_RETRIES=2)
    req = Request("https://example.com/item")
    mw.process_request(req)
    first_proxy = req.meta["proxy"]

    for attempt in (1, 2):
        banned = HtmlResponse(req.url, status=403, request=req)
        retry = mw.process_response(req, banned)
        assert isinstance(retry, Request)
        assert retry.dont_filter
        assert retry.meta["proxy_monster_ban_retries"] == attempt
        mw.process_request(retry)
        assert retry.meta["proxy"] != first_proxy  # a new sticky session, so a new IP
        req = retry

    final = HtmlResponse(req.url, status=429, request=req)
    assert mw.process_response(req, final) is final
    assert crawler.stats.get_value("proxy_monster/ban/403") == 2
    assert crawler.stats.get_value("proxy_monster/ban_gave_up") == 1


def test_ok_response_passes_through():
    mw, _ = make()
    req = Request("https://example.com")
    mw.process_request(req)
    ok = HtmlResponse(req.url, status=200, request=req)
    assert mw.process_response(req, ok) is ok


def test_disabled():
    with pytest.raises(NotConfigured):
        make(PROXY_MONSTER_ENABLED=False)
