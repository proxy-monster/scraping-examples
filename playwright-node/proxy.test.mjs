// Runs without Playwright installed and without an account: checks the settings only.
import assert from "node:assert/strict";
import { test } from "node:test";

process.env.PROXY_MONSTER_USERNAME = "demo-user";
process.env.PROXY_MONSTER_PASSWORD = "demo-pass";
const { credentials, proxyServer, proxyUrl } = await import("./proxy.mjs");

test("Playwright proxy option", () => {
  assert.deepEqual({ server: proxyServer(), ...credentials({ country: "us", session: "ab12" }) }, {
    server: "http://gw.proxy.monster:1080",
    username: "demo-user",
    password: "demo-pass_country-US_lifetime-10_session-ab12",
  });
});

test("proxy URL escapes special characters", () => {
  process.env.PROXY_MONSTER_PASSWORD = "p@ss";
  assert.equal(proxyUrl(), "http://demo-user:p%40ss@gw.proxy.monster:1080");
  process.env.PROXY_MONSTER_PASSWORD = "demo-pass";
});
