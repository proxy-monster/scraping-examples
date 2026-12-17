// Runs without Crawlee installed and without an account.
import assert from "node:assert/strict";
import { test } from "node:test";

process.env.PROXY_MONSTER_USERNAME = "demo-user";
process.env.PROXY_MONSTER_PASSWORD = "demo-pass";
const { sessionToProxyUrl: toUrl } = await import("./proxy.mjs");

test("a Crawlee session id becomes a sticky proxy session", () => {
  assert.equal(toUrl("session_AbC123"), "http://demo-user:demo-pass_country-US_lifetime-10_session-sessionAbC123@gw.proxy.monster:1080");
});

test("no session: rotating", () => {
  assert.equal(toUrl(undefined, "GB"), "http://demo-user:demo-pass_country-GB@gw.proxy.monster:1080");
});
