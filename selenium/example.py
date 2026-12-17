"""proxy.monster with Selenium, SeleniumBase and Selenium Wire.

    python example.py seleniumbase   # pip install seleniumbase   (recommended: handles the password)
    python example.py seleniumwire   # pip install selenium-wire blinker==1.7.0
    python example.py allowlist      # pip install selenium       (IP allowlist, no password)

Chrome's --proxy-server flag cannot carry a username and password. Either
let SeleniumBase or Selenium Wire handle authentication, or add your
machine's IP to the service's allowlist in the dashboard and connect without one.
"""

import os
import secrets
import sys
from urllib.parse import quote

HOST = os.environ.get("PROXY_MONSTER_HOST", "gw.proxy.monster")
PORT = int(os.environ.get("PROXY_MONSTER_PORT", "1080"))
IP_PAGE = "https://api64.ipify.org"


def credentials(country=None, session=None, minutes=10):
    password = os.environ["PROXY_MONSTER_PASSWORD"]
    if country:
        password += f"_country-{country.upper()}"
    if session:
        password += f"_lifetime-{minutes}_session-{session}"
    return os.environ["PROXY_MONSTER_USERNAME"], password


def seleniumbase_proxy(country=None, session=None):
    """SeleniumBase takes "user:pass@host:port"."""
    user, password = credentials(country, session)
    return f"{user}:{password}@{HOST}:{PORT}"


def seleniumwire_options(country=None, session=None):
    user, password = credentials(country, session)
    url = f"http://{quote(user, safe='')}:{quote(password, safe='')}@{HOST}:{PORT}"
    return {"proxy": {"http": url, "https": url, "no_proxy": "localhost,127.0.0.1"}}


def allowlist_argument():
    return f"--proxy-server=http://{HOST}:{PORT}"


def run_seleniumbase():
    from seleniumbase import SB

    with SB(uc=True, proxy=seleniumbase_proxy("US", secrets.token_hex(4))) as sb:
        sb.open(IP_PAGE)
        print("SeleniumBase:", sb.get_text("body"))


def run_seleniumwire():
    # Selenium Wire is no longer maintained; it still works for simple cases.
    from seleniumwire import webdriver

    driver = webdriver.Chrome(seleniumwire_options=seleniumwire_options("DE", secrets.token_hex(4)))
    try:
        driver.get(IP_PAGE)
        print("Selenium Wire:", driver.find_element("tag name", "body").text)
    finally:
        driver.quit()


def run_allowlist():
    from selenium import webdriver

    options = webdriver.ChromeOptions()
    options.add_argument(allowlist_argument())
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(IP_PAGE)
        print("Selenium (allowlist):", driver.find_element("tag name", "body").text)
    finally:
        driver.quit()


if __name__ == "__main__":
    {"seleniumbase": run_seleniumbase, "seleniumwire": run_seleniumwire, "allowlist": run_allowlist}[
        sys.argv[1] if len(sys.argv) > 1 else "seleniumbase"
    ]()
