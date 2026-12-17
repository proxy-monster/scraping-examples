# proxy.monster with curl

```bash
# rotating residential, US exit
curl -x http://gw.proxy.monster:1080 -U "user:pass_country-US" https://api64.ipify.org

# sticky: same IP for 10 minutes
curl -x http://gw.proxy.monster:1080 -U "user:pass_country-US_lifetime-10_session-a1b2c3d4" https://api64.ipify.org

# SOCKS5, DNS resolved by the proxy
curl -x socks5h://gw.proxy.monster:1081 -U "user:pass_country-DE" https://api64.ipify.org

# rotating IPv6: three requests, three addresses
for i in 1 2 3; do curl -s -x http://gw.proxy.monster:7777 -U "user:pass" https://api64.ipify.org; echo; done
```

[`proxy.sh`](proxy.sh) wraps this with environment variables (`COUNTRY`, `SESSION`, `MINUTES`, `PROTOCOL`) and keeps the credentials out of the URL. `DRY_RUN=1` prints the command with the password masked.

Test (no account): `./test.sh`.
