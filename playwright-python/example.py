"""proxy.monster with Playwright for Python.

One browser, several contexts: each context gets its own sticky residential
IP and country, so a page and all its resources load from the same address.

    pip install playwright && playwright install chromium
    export PROXY_MONSTER_USERNAME=... PROXY_MONSTER_PASSWORD=...
    python example.py
"""

import os
import secrets

HOST = os.environ.get("PROXY_MONSTER_HOST", "gw.proxy.monster")
PORT = int(os.environ.get("PROXY_MONSTER_PORT", "1080"))


def playwright_proxy(country=None, session=None, minutes=10):
    """The `proxy` dict Playwright expects. Chromium does not do SOCKS5 with a
    password, so this uses the HTTP port."""
    password = os.environ["PROXY_MONSTER_PASSWORD"]
    if country:
        password += f"_country-{country.upper()}"
    if session:
        password += f"_lifetime-{minutes}_session-{session}"
    return {
        "server": f"http://{HOST}:{PORT}",
        "username": os.environ["PROXY_MONSTER_USERNAME"],
        "password": password,
    }


def main():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        # A browser-level proxy is required on some platforms before contexts can set their own.
        browser = p.chromium.launch(proxy=playwright_proxy())
        for country in ("US", "DE", "JP"):
            context = browser.new_context(proxy=playwright_proxy(country, session=secrets.token_hex(4)))
            page = context.new_page()
            page.goto("https://api64.ipify.org?format=json", timeout=60_000)
            print(country, page.inner_text("body"))
            context.close()
        browser.close()


if __name__ == "__main__":
    main()
