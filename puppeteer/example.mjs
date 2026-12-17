// proxy.monster with Puppeteer: a sticky residential IP for the whole page.
//   npm install
//   PROXY_MONSTER_USERNAME=... PROXY_MONSTER_PASSWORD=... node example.mjs
import puppeteer from "puppeteer";
import { credentials, newSessionId, proxyServer } from "./proxy.mjs";

const browser = await puppeteer.launch({ args: [`--proxy-server=${proxyServer()}`] });
try {
  const page = await browser.newPage();
  // Chrome's flag cannot carry credentials: Puppeteer answers the proxy's 407 with these.
  await page.authenticate(credentials({ country: "US", session: newSessionId() }));
  await page.goto("https://api64.ipify.org?format=json", { timeout: 60_000 });
  console.log(await page.$eval("body", (b) => b.innerText));

  // Another identity in the same browser: an incognito context with its own proxy session.
  const context = await browser.createBrowserContext({ proxyServer: proxyServer() });
  const page2 = await context.newPage();
  await page2.authenticate(credentials({ country: "DE", session: newSessionId() }));
  await page2.goto("https://api64.ipify.org?format=json", { timeout: 60_000 });
  console.log(await page2.$eval("body", (b) => b.innerText));
} finally {
  await browser.close();
}
