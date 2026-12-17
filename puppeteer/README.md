# proxy.monster with Puppeteer

[`example.mjs`](example.mjs): Chrome through a sticky residential IP, then a second browser context with its own IP and country.

```bash
npm install
export PROXY_MONSTER_USERNAME="your-username" PROXY_MONSTER_PASSWORD="your-password"
node example.mjs
```

```javascript
const browser = await puppeteer.launch({ args: ["--proxy-server=http://gw.proxy.monster:1080"] });
const page = await browser.newPage();
await page.authenticate({ username: "user", password: "pass_country-US_lifetime-10_session-a1b2c3d4" });
```

`--proxy-server` cannot carry a username and password; `page.authenticate()` answers the proxy's `407` challenge. Call it on every new page.

Test (no browser, no account): `npm test`.
