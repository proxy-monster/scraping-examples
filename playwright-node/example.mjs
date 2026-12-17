// proxy.monster with Playwright for Node.js: one browser, one context per country,
// each with its own sticky residential IP.
//   npm install && npx playwright install chromium
//   PROXY_MONSTER_USERNAME=... PROXY_MONSTER_PASSWORD=... node example.mjs
import { chromium } from "playwright";
import { credentials, newSessionId, proxyServer } from "./proxy.mjs";

export function playwrightProxy(options) {
  return { server: proxyServer(), ...credentials(options) };
}

const browser = await chromium.launch({ proxy: playwrightProxy() });
for (const country of ["US", "DE", "JP"]) {
  const context = await browser.newContext({ proxy: playwrightProxy({ country, session: newSessionId() }) });
  const page = await context.newPage();
  await page.goto("https://api64.ipify.org?format=json", { timeout: 60_000 });
  console.log(country, await page.innerText("body"));
  await context.close();
}
await browser.close();
