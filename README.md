# proxy.monster scraping examples

Working examples for using [proxy.monster](https://proxy.monster) proxies (rotating residential, static ISP, datacenter, rotating IPv6) with the main scraping tools, plus a Scrapy middleware on PyPI. Every example reads its credentials from the environment and has a test that runs **without** a proxy.monster account.

| Tool | Folder | What it shows |
|---|---|---|
| **Scrapy** | [`scrapy-proxy-monster/`](scrapy-proxy-monster/) | `pip install scrapy-proxy-monster`: downloader middleware with rotation, sticky sessions, country targeting and a new IP on `403`/`429` |
| Python **requests** | [`python-requests/`](python-requests/) | Rotating, sticky, country, SOCKS5, retries with back-off |
| Python **httpx** | [`python-httpx/`](python-httpx/) | Sync and async clients |
| **Playwright** (Python) | [`playwright-python/`](playwright-python/) | One browser, one context per country, sticky IPs |
| **Playwright** (Node.js) | [`playwright-node/`](playwright-node/) | Same, in JavaScript |
| **Puppeteer** | [`puppeteer/`](puppeteer/) | `--proxy-server` + `page.authenticate()`, per-context proxies |
| **Selenium**, **SeleniumBase**, **Selenium Wire** | [`selenium/`](selenium/) | Three ways around Chrome's no-password proxy flag |
| **Crawlee** | [`crawlee/`](crawlee/) | Crawlee sessions mapped to sticky proxy sessions |
| **curl** | [`curl/`](curl/) | One-liners and a small wrapper script |

## Credentials

Take the host, port, username and password of your service from [dashboard.proxy.monster](https://dashboard.proxy.monster), the REST API (`GET /services/{id}`) or the [MCP server](https://github.com/proxy-monster/mcp), then:

```bash
export PROXY_MONSTER_USERNAME="your-username"
export PROXY_MONSTER_PASSWORD="your-password"
# optional, when your service uses another gateway:
export PROXY_MONSTER_HOST="gw.proxy.monster" PROXY_MONSTER_PORT="1080"
```

Never commit them: every example reads them from the environment.

## Proxy format in one table

| You want | Residential proxy URL |
|---|---|
| A new IP on every request | `http://user:pass@gw.proxy.monster:1080` |
| A country | `http://user:pass_country-US@gw.proxy.monster:1080` |
| The same IP for 10 minutes | `http://user:pass_country-US_lifetime-10_session-a1b2c3d4@gw.proxy.monster:1080` |
| SOCKS5 | `socks5h://user:pass_country-US@gw.proxy.monster:1081` |
| Rotating IPv6, sticky | `http://user-session-a1b2c3d4:pass@gw.proxy.monster:7777` |

Full reference: [Connecting to the proxies](https://github.com/proxy-monster/docs/blob/main/docs/proxies/connection.md).

## Run the tests

```bash
# Python (3.10+)
pip install pytest "requests[socks]" "httpx[socks]" -e "scrapy-proxy-monster[test]"
(cd scrapy-proxy-monster && pytest)
for d in python-requests python-httpx playwright-python selenium; do (cd $d && pytest -q); done

# Node.js (20+): no npm install needed for the tests
for d in playwright-node puppeteer crawlee; do (cd $d && node --test); done

# curl
curl/test.sh
```

The Python HTTP tests go through a small local fake proxy ([`testing/fake_proxy.py`](testing/fake_proxy.py)) that checks the credentials and their country and session suffixes the way the gateway reads them. Browser tests check the proxy settings handed to the browser, without launching one.

## Scrape politely

Respect `robots.txt` and rate limits, back off on `429`, and follow the [Acceptable Use Policy](https://proxy.monster/acceptable-use/).

## See also

- [proxy-monster/docs](https://github.com/proxy-monster/docs): REST API, MCP server, proxy formats
- [proxy-monster/mcp](https://github.com/proxy-monster/mcp): buy and manage proxies from Claude, ChatGPT or Cursor
- [proxy-monster/proxy-data](https://github.com/proxy-monster/proxy-data): open data on proxy providers

MIT licence © Stellar Group SAS (proxy.monster).
