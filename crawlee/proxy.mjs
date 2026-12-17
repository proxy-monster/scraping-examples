// Builds proxy.monster proxy settings. Residential: country and session go after the password.
const HOST = process.env.PROXY_MONSTER_HOST ?? "gw.proxy.monster";
const PORT = Number(process.env.PROXY_MONSTER_PORT ?? 1080);

export function credentials({ country, session, minutes = 10 } = {}) {
  const username = process.env.PROXY_MONSTER_USERNAME;
  let password = process.env.PROXY_MONSTER_PASSWORD;
  if (!username || !password) throw new Error("Set PROXY_MONSTER_USERNAME and PROXY_MONSTER_PASSWORD");
  if (country) password += `_country-${country.toUpperCase()}`;
  if (session) password += `_lifetime-${minutes}_session-${session}`;
  return { username, password };
}

export function proxyServer() {
  return `http://${HOST}:${PORT}`;
}

export function proxyUrl(options = {}) {
  const { username, password } = credentials(options);
  return `http://${encodeURIComponent(username)}:${encodeURIComponent(password)}@${HOST}:${PORT}`;
}

export function newSessionId() {
  return Math.random().toString(36).slice(2, 10);
}

// Crawlee session ids look like "session_AbC123"; the gateway wants letters and digits.
export function sessionToProxyUrl(sessionId, country = "US") {
  const session = String(sessionId ?? "").replace(/[^A-Za-z0-9]/g, "").slice(-32) || undefined;
  return proxyUrl({ country, session });
}
