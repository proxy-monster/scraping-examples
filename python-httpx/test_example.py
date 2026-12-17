"""Runs without a proxy.monster account: a local fake proxy stands in for the gateway."""

import asyncio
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


def test_sync_client_through_proxy():
    with FakeProxy() as proxy, example.client(country="JP", host="127.0.0.1", port=proxy.port) as c:
        echo = c.get("http://example.test/x").json()
    assert echo["password"] == "demo-pass_country-JP"
    assert echo["url"] == "http://example.test/x"


def test_async_client_through_proxy():
    urls = ["http://example.test/1", "http://example.test/2"]
    with FakeProxy() as proxy:
        responses = asyncio.run(example.fetch_many(urls, host="127.0.0.1", port=proxy.port))
    assert [r.json()["url"] for r in responses] == ["http://example.test/1", "http://example.test/2"]
    assert all(r.json()["password"] == "demo-pass_country-US" for r in responses)
