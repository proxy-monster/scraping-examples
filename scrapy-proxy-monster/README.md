# scrapy-proxy-monster

[![PyPI](https://img.shields.io/pypi/v/scrapy-proxy-monster)](https://pypi.org/project/scrapy-proxy-monster/)
[![tests](https://github.com/proxy-monster/scraping-examples/actions/workflows/tests.yml/badge.svg)](https://github.com/proxy-monster/scraping-examples/actions/workflows/tests.yml)

A [Scrapy](https://scrapy.org) downloader middleware that sends your requests through [proxy.monster](https://proxy.monster) proxies:

- **rotation**: a new exit IP on every request (default), or **sticky sessions** that keep one IP for up to 24 hours;
- **country targeting**, spider-wide or per request (`US`, `DE`, `GB`...);
- **a new IP when a site bans the current one**: on `403` or `429` the request is retried with a fresh IP, up to a limit you set;
- stats in the Scrapy dump (`proxy_monster/requests`, `proxy_monster/ban/403`...).

It has no dependency besides Scrapy, and works with residential, rotating datacenter and rotating IPv6 gateways.

## Install

```bash
pip install scrapy-proxy-monster
```

## Configure

```python
# settings.py
DOWNLOADER_MIDDLEWARES = {
    "scrapy_proxy_monster.ProxyMonsterMiddleware": 740,  # before Scrapy's HttpProxyMiddleware (750)
}

# Your service's username and password: dashboard.proxy.monster, or GET /services/{id} in the API.
# Leave them out of settings.py and export PROXY_MONSTER_USERNAME / PROXY_MONSTER_PASSWORD instead.
PROXY_MONSTER_COUNTRY = "US"         # optional, ISO 3166-1 alpha-2
PROXY_MONSTER_SESSION = "rotating"   # or "sticky"
```

```bash
export PROXY_MONSTER_USERNAME="your-username"
export PROXY_MONSTER_PASSWORD="your-password"
scrapy crawl myspider
```

| Setting | Default | Meaning |
|---|---|---|
| `PROXY_MONSTER_USERNAME` / `PROXY_MONSTER_PASSWORD` | env vars of the same name | Your service's credentials. Without them the middleware turns itself off. |
| `PROXY_MONSTER_HOST` | `gw.proxy.monster` | Gateway host (take yours from the dashboard if it differs). |
| `PROXY_MONSTER_PORT` | `1080` | Gateway HTTP port: `1080` residential, `7777` rotating IPv6. |
| `PROXY_MONSTER_MODE` | `residential` | `residential` puts country and session after the password; `username` puts the session in the username (rotating datacenter, IPv6). |
| `PROXY_MONSTER_COUNTRY` | none | Exit country for every request (residential). |
| `PROXY_MONSTER_SESSION` | `rotating` | `rotating`: new IP per request. `sticky`: one IP for the whole spider until it gets banned. |
| `PROXY_MONSTER_SESSION_MINUTES` | `10` | How long a sticky IP is kept (1 to 1440). |
| `PROXY_MONSTER_BAN_CODES` | `[403, 429]` | Statuses that mean "this IP is banned". |
| `PROXY_MONSTER_MAX_BAN_RETRIES` | `3` | Retries with a new IP before giving the response back to the spider. |
| `PROXY_MONSTER_ENABLED` | `True` | Turn the middleware off without removing it. |

## Per request

```python
yield scrapy.Request(url, meta={
    "proxy_monster_country": "DE",      # this request leaves from Germany
    "proxy_monster_session": "cart42",  # every request with this id keeps the same IP
})
yield scrapy.Request(url, meta={"dont_proxy": True})  # straight, no proxy
```

A request that already has `meta["proxy"]` set by your spider is left alone.

## Good manners

Bans are a signal: slow down. Keep `AUTOTHROTTLE_ENABLED = True`, `ROBOTSTXT_OBEY = True` and a sensible `CONCURRENT_REQUESTS_PER_DOMAIN`, and follow the [Acceptable Use Policy](https://proxy.monster/acceptable-use/). Scrapy speaks HTTP proxies only; for SOCKS5, see the other examples in this repository.

## Example project

[`example/`](https://github.com/proxy-monster/scraping-examples/tree/main/scrapy-proxy-monster/example) is a runnable spider against `quotes.toscrape.com`:

```bash
cd example
PROXY_MONSTER_USERNAME=... PROXY_MONSTER_PASSWORD=... scrapy crawl quotes -O quotes.json
```

## Tests

They run without a proxy.monster account (fake credentials, no network):

```bash
pip install -e ".[test]"
pytest
```

## Links

- [proxy.monster](https://proxy.monster): residential, ISP, datacenter and IPv6 proxies
- [Proxy formats, rotation and country targeting](https://github.com/proxy-monster/docs/blob/main/docs/proxies/connection.md)
- [More examples](https://github.com/proxy-monster/scraping-examples): Playwright, Puppeteer, Selenium, Crawlee, requests, httpx, curl

MIT licence.
