"""Checks the proxy settings handed to Playwright, without a browser or an account."""

import pytest

import example


@pytest.fixture(autouse=True)
def creds(monkeypatch):
    monkeypatch.setenv("PROXY_MONSTER_USERNAME", "demo-user")
    monkeypatch.setenv("PROXY_MONSTER_PASSWORD", "demo-pass")


def test_rotating():
    assert example.playwright_proxy() == {
        "server": "http://gw.proxy.monster:1080", "username": "demo-user", "password": "demo-pass"}


def test_sticky_country():
    assert example.playwright_proxy("us", session="ab12", minutes=30)["password"] == \
        "demo-pass_country-US_lifetime-30_session-ab12"
