# proxy.monster with Playwright (Node.js)

[`example.mjs`](example.mjs) launches one Chromium and opens a context per country, each with its own sticky residential IP.

```bash
npm install && npx playwright install chromium
export PROXY_MONSTER_USERNAME="your-username" PROXY_MONSTER_PASSWORD="your-password"
node example.mjs
```

```javascript
const browser = await chromium.launch({
  proxy: {
    server: "http://gw.proxy.monster:1080",
    username: "user",
    password: "pass_country-US_lifetime-10_session-a1b2c3d4",
  },
});
```

Sticky sessions keep a page and its resources on one IP; Chromium does not support SOCKS5 with a password, so use the HTTP port. [`proxy.mjs`](proxy.mjs) builds the options from the environment.

Test (no browser, no account): `npm test`.
