# proxy.monster with httpx

[`example.py`](example.py): a sync client, a sticky session and concurrent async requests through [proxy.monster](https://proxy.monster) with [httpx](https://www.python-httpx.org).

```bash
pip install -r requirements.txt
export PROXY_MONSTER_USERNAME="your-username" PROXY_MONSTER_PASSWORD="your-password"
python example.py
```

```python
import httpx
with httpx.Client(proxy="http://user:pass_country-US@gw.proxy.monster:1080") as c:
    print(c.get("https://api64.ipify.org").text)
```

On the rotating gateway every request of an `AsyncClient` leaves from a different IP; add `_lifetime-10_session-<id>` after the password to keep one. SOCKS5: `pip install "httpx[socks]"` and `socks5://user:pass@gw.proxy.monster:1081`.

Test (no account needed): `pip install pytest && pytest`.
