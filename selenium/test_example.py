"""Checks the proxy settings for each Selenium flavour, without a browser or an account."""

import pytest

import example


@pytest.fixture(autouse=True)
def creds(monkeypatch):
    monkeypatch.setenv("PROXY_MONSTER_USERNAME", "demo-user")
    monkeypatch.setenv("PROXY_MONSTER_PASSWORD", "demo-pass")


def test_seleniumbase():
    assert example.seleniumbase_proxy("fr", "s1") == \
        "demo-user:demo-pass_country-FR_lifetime-10_session-s1@gw.proxy.monster:1080"


def test_seleniumwire():
    proxy = example.seleniumwire_options("US")["proxy"]
    assert proxy["http"] == proxy["https"] == "http://demo-user:demo-pass_country-US@gw.proxy.monster:1080"


def test_allowlist_has_no_password():
    assert example.allowlist_argument() == "--proxy-server=http://gw.proxy.monster:1080"
