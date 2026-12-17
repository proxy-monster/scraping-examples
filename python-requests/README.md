# proxy.monster with Python requests

[`example.py`](example.py) shows rotating proxies, a sticky session, country targeting, SOCKS5 and retries with back-off using [requests](https://requests.readthedocs.io).

```bash
pip install -r requirements.txt
export PROXY_MONSTER_USERNAME="your-username" PROXY_MONSTER_PASSWORD="your-password"
python example.py
```

| You want | Proxy URL |
|---|---|
| New IP per request, US | `http://user:pass_country-US@gw.proxy.monster:1080` |
| Same IP for 10 minutes | `http://user:pass_country-US_lifetime-10_session-a1b2c3d4@gw.proxy.monster:1080` |
| SOCKS5, DNS resolved by the proxy | `socks5h://user:pass_country-US@gw.proxy.monster:1081` |

A `407` means the username, password or suffixes are wrong: fix them, do not retry. `403` and `429` come from the target site: slow down or change IP.

Test (no account needed, a local fake proxy plays the gateway): `pip install pytest && pytest`.

Formats: [proxy.monster docs](https://github.com/proxy-monster/docs/blob/main/docs/proxies/connection.md).
