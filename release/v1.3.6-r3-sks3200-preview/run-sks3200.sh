(
set -eu
TGE_URL='https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/cfe324ac747cdc88f51d3a9e4a341ba3d0045ff8/release/v1.3.6-r3-sks3200-preview/install-sks3200.sh'
TGE_SCRIPT="$(mktemp /tmp/tgeek-install.XXXXXX)"
trap 'rm -f "$TGE_SCRIPT"' EXIT
if command -v curl >/dev/null 2>&1; then
  curl -fLsS --retry 2 --connect-timeout 12 --max-time 120 -o "$TGE_SCRIPT" "${TGEEK_GITHUB_PROXY:-}$TGE_URL"
elif command -v uclient-fetch >/dev/null 2>&1; then
  uclient-fetch -q -O "$TGE_SCRIPT" "${TGEEK_GITHUB_PROXY:-}$TGE_URL"
else
  echo '未找到 curl 或 uclient-fetch'; exit 1
fi
printf '%s  %s\n' '7da0be60d2edccc794f8d6bd16e61bb4732ec31ae240578b0581eafa18cb8a83' "$TGE_SCRIPT" | sha256sum -c -
sh "$TGE_SCRIPT"
)
