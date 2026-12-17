// Runs without Puppeteer installed and without an account: checks the settings only.
import assert from "node:assert/strict";
import { test } from "node:test";

process.env.PROXY_MONSTER_USERNAME = "demo-user";
process.env.PROXY_MONSTER_PASSWORD = "demo-pass";
const { credentials, proxyServer } = await import("./proxy.mjs");

test("launch flag has no credentials", () => {
  assert.equal(`--proxy-server=${proxyServer()}`, "--proxy-server=http://gw.proxy.monster:1080");
});

test("page.authenticate gets the suffixed password", () => {
  assert.deepEqual(credentials({ country: "DE", session: "s1", minutes: 5 }), {
    username: "demo-user",
    password: "demo-pass_country-DE_lifetime-5_session-s1",
  });
});
