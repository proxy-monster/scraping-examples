#!/usr/bin/env bash
# Runs without an account: checks the command the script would run.
set -euo pipefail
cd "$(dirname "$0")"
export PROXY_MONSTER_USERNAME=demo-user PROXY_MONSTER_PASSWORD=demo-pass DRY_RUN=1
check() { [[ "$1" == "$2" ]] || { echo "FAIL: got '$1', want '$2'"; exit 1; }; }
check "$(./proxy.sh)" "curl -x http://gw.proxy.monster:1080 -U demo-user:*** https://api64.ipify.org"
check "$(COUNTRY=us ./proxy.sh)" "curl -x http://gw.proxy.monster:1080 -U demo-user:***_country-US https://api64.ipify.org"
check "$(COUNTRY=DE SESSION=a1b2 MINUTES=30 PROTOCOL=socks5h ./proxy.sh https://example.com)" \
  "curl -x socks5h://gw.proxy.monster:1081 -U demo-user:***_country-DE_lifetime-30_session-a1b2 https://example.com"
echo "curl tests passed"
