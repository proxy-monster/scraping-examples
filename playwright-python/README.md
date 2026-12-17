# proxy.monster with Playwright (Python)

[`example.py`](example.py) opens one Chromium and three contexts, each with its own sticky residential IP in a different country.

```bash
pip install -r requirements.txt && playwright install chromium
export PROXY_MONSTER_USERNAME="your-username" PROXY_MONSTER_PASSWORD="your-password"
python example.py
```

```python
browser = p.chromium.launch(proxy={
    "server": "http://gw.proxy.monster:1080",
    "username": "user",
    "password": "pass_country-US_lifetime-10_session-a1b2c3d4",
})
```

- Use a **sticky session** in a browser: a page loads dozens of resources, and a site that sees them come from several IPs gets suspicious.
- Chromium does not support SOCKS5 with a password: use the HTTP port (1080).
- One context per identity: `browser.new_context(proxy=...)` gives each context its own IP and country.

Test (no browser, no account): `pip install pytest && pytest`.
