"""proxy.monster with httpx, sync and async.

    export PROXY_MONSTER_USERNAME=... PROXY_MONSTER_PASSWORD=...
    python example.py
"""

import asyncio
import os
import secrets
from urllib.parse import quote

import httpx

HOST = os.environ.get("PROXY_MONSTER_HOST", "gw.proxy.monster")
PORT = int(os.environ.get("PROXY_MONSTER_PORT", "1080"))


def proxy_url(country=None, session=None, minutes=10, host=HOST, port=PORT, scheme="http"):
    user = os.environ["PROXY_MONSTER_USERNAME"]
    password = os.environ["PROXY_MONSTER_PASSWORD"]
    if country:
        password += f"_country-{country.upper()}"
    if session:
        password += f"_lifetime-{minutes}_session-{session}"
    return f"{scheme}://{quote(user, safe='')}:{quote(password, safe='')}@{host}:{port}"


def client(**kwargs):
    # httpx >= 0.26 takes proxy=; SOCKS5 needs `pip install "httpx[socks]"` and scheme="socks5".
    return httpx.Client(proxy=proxy_url(**kwargs), timeout=30)


async def fetch_many(urls, country="US", **proxy_options):
    """Concurrent requests, each from a new residential IP (rotating gateway)."""
    async with httpx.AsyncClient(proxy=proxy_url(country=country, **proxy_options), timeout=30) as c:
        return await asyncio.gather(*(c.get(u) for u in urls))


if __name__ == "__main__":
    with client(country="US") as c:
        print("rotating:", c.get("https://api64.ipify.org").text)
    with client(country="DE", session=secrets.token_hex(4)) as c:
        print("sticky:", c.get("https://api64.ipify.org").text, c.get("https://api64.ipify.org").text)
    for r in asyncio.run(fetch_many(["https://api64.ipify.org"] * 3)):
        print("async:", r.text)
