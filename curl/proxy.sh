#!/usr/bin/env bash
# proxy.monster with curl.
#   export PROXY_MONSTER_USERNAME=... PROXY_MONSTER_PASSWORD=...
#   ./proxy.sh                        # rotating, any country
#   COUNTRY=US ./proxy.sh             # rotating, US
#   COUNTRY=DE SESSION=a1b2 ./proxy.sh  # sticky 10 minutes
#   PROTOCOL=socks5h ./proxy.sh       # SOCKS5, DNS resolved by the proxy
#   DRY_RUN=1 ./proxy.sh              # print the command, password masked
set -euo pipefail

: "${PROXY_MONSTER_USERNAME:?set PROXY_MONSTER_USERNAME}"
: "${PROXY_MONSTER_PASSWORD:?set PROXY_MONSTER_PASSWORD}"
HOST="${PROXY_MONSTER_HOST:-gw.proxy.monster}"
PROTOCOL="${PROTOCOL:-http}"
if [[ "$PROTOCOL" == socks5* ]]; then PORT="${PROXY_MONSTER_PORT:-1081}"; else PORT="${PROXY_MONSTER_PORT:-1080}"; fi
URL="${1:-https://api64.ipify.org}"

password="$PROXY_MONSTER_PASSWORD"
[[ -n "${COUNTRY:-}" ]] && password+="_country-$(tr '[:lower:]' '[:upper:]' <<<"$COUNTRY")"
[[ -n "${SESSION:-}" ]] && password+="_lifetime-${MINUTES:-10}_session-$SESSION"

if [[ -n "${DRY_RUN:-}" ]]; then
  echo "curl -x $PROTOCOL://$HOST:$PORT -U $PROXY_MONSTER_USERNAME:${password/#$PROXY_MONSTER_PASSWORD/***} $URL"
  exit 0
fi
# -U keeps the credentials out of the URL; --fail stops on 407 (wrong credentials).
exec curl --silent --show-error --fail --max-time 30 -x "$PROTOCOL://$HOST:$PORT" -U "$PROXY_MONSTER_USERNAME:$password" "$URL"
