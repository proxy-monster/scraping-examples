# proxy.monster with Crawlee

[`example.mjs`](example.mjs) runs a `CheerioCrawler` through proxy.monster residential proxies. Crawlee's session pool and the gateway's sticky sessions line up: every Crawlee session gets its own IP, and when Crawlee retires a blocked session, the next one leaves from a new IP.

```bash
npm install
export PROXY_MONSTER_USERNAME="your-username" PROXY_MONSTER_PASSWORD="your-password"
node example.mjs
```

```javascript
const proxyConfiguration = new ProxyConfiguration({
  newUrlFunction: (sessionId) =>
    `http://user:pass_country-US_lifetime-10_session-${sessionId.replace(/[^A-Za-z0-9]/g, "")}@gw.proxy.monster:1080`,
});
```

The same `proxyConfiguration` works with `PlaywrightCrawler` and `PuppeteerCrawler`. For a plain rotating pool, `new ProxyConfiguration({ proxyUrls: ["http://user:pass_country-US@gw.proxy.monster:1080"] })` is enough.

Test (no Crawlee install, no account): `npm test`.
