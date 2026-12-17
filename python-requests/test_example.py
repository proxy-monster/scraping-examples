"""Runs without a proxy.monster account: a local fake proxy stands in for the gateway."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "testing"))
from fake_proxy import FakeProxy  # noqa: E402

import example  # noqa: E402


@pytest.fixture(autouse=True)
def creds(monkeypatch):
    monkeypatch.setenv("PROXY_MONSTER_USERNAME", "demo-user")
    monkeypatch.setenv("PROXY_MONSTER_PASSWORD", "demo-pass")


def test_url_formats():
    assert example.proxy_url(country="us") == "http://demo-user:demo-pass_country-US@gw.proxy.monster:1080"
    assert example.proxy_url(scheme="socks5h").endswith("@gw.proxy.monster:1081")
    assert "_lifetime-10_session-ab12" in example.proxy_url(session="ab12")


def test_request_goes_through_the_proxy():
    with FakeProxy() as proxy:
        url = example.proxy_url(country="FR", session="s1", host="127.0.0.1", port=proxy.port)
        echo = example.fetch("http://example.test/page", url).json()
    assert echo == {"url": "http://example.test/page", "user": "demo-user",
                    "password": "demo-pass_country-FR_lifetime-10_session-s1"}


def test_wrong_password_is_not_retried(monkeypatch):
    monkeypatch.setenv("PROXY_MONSTER_PASSWORD", "wrong")
    with FakeProxy() as proxy:
        url = example.proxy_url(host="127.0.0.1", port=proxy.port)
        r = example.fetch("http://example.test/", url, tries=1)
    assert r.status_code == 407
