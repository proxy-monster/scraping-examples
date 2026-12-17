# proxy.monster with Selenium, SeleniumBase and Selenium Wire

Chrome's `--proxy-server` flag has no room for a username and password, so there are three ways to use an authenticated proxy with Selenium. [`example.py`](example.py) shows all three.

| Way | Install | When |
|---|---|---|
| **SeleniumBase** (recommended) | `pip install seleniumbase` | `SB(proxy="user:pass@host:port")` handles the authentication, and `uc=True` adds its undetected mode |
| **Selenium Wire** | `pip install selenium-wire blinker==1.7.0` | Existing Selenium Wire code. The project is no longer maintained |
| **Plain Selenium + IP allowlist** | `pip install selenium` | Add your machine's IP to the service's allowlist in the dashboard, then `--proxy-server=http://gw.proxy.monster:1080` with no password |

```bash
export PROXY_MONSTER_USERNAME="your-username" PROXY_MONSTER_PASSWORD="your-password"
python example.py seleniumbase
```

```python
from seleniumbase import SB

with SB(uc=True, proxy="user:pass_country-US_lifetime-10_session-a1b2c3d4@gw.proxy.monster:1080") as sb:
    sb.open("https://api64.ipify.org")
```

Use a sticky session (`_lifetime-N_session-ID` after the password) so the whole browsing session keeps one IP.

Test (no browser, no account): `pip install pytest && pytest`.
