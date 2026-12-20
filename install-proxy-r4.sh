(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.4-4_all.ipk; APP=luci-app-tgeek-ui_1.3.4-4_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.4-r4.apk; APP=luci-app-tgeek-ui-1.3.4-r4.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
BASE="https://gh-proxy.com/https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.4-r4"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.4.XXXXXX)"
cd "$WORK"
fetch() {
 if command -v curl >/dev/null 2>&1; then
  curl -fLsS --retry 2 --proto "=https" --proto-redir "=https" --connect-timeout 15 --max-time 180 -o "$1" "$BASE/$1"
 else
  wget -T 180 -O "$1" "$BASE/$1"
 fi
}
fetch "$THEME"
fetch "$APP"
if [ "$PM" = apk ]; then
 fetch tgeek-ui-v1.3.4.pem
 cat > SHA256SUMS <<'APK_SUMS'
5479edc77681e5ddef22ce3ad46fdc6863800ceef413d2572f46ea96ac62ebb2  luci-app-tgeek-ui-1.3.4-r4.apk
58ab36ca89c7ecb99e7c08229d6c8c8cc4e4e07881960a7f87aea6a89d6a061f  luci-theme-tgeek-1.3.4-r4.apk
97aaddb27f5ebc7b7a9e7444589a569174245a4c6c12a45473871cc86cc0f363  tgeek-ui-v1.3.4.pem
APK_SUMS
else
 cat > SHA256SUMS <<'IPK_SUMS'
b16d653303e346feadde6288c3b82ae1158673ee3ba207562b6426c3a79f627b  luci-app-tgeek-ui_1.3.4-4_all.ipk
840f033b16a2e9f48e73672ea7c3ed5cac0d65dcb5a57ae8a3cf5162cdfab205  luci-theme-tgeek_1.3.4-4_all.ipk
IPK_SUMS
fi
sha256sum -c SHA256SUMS
if [ -f /etc/apk/keys/tgeek-ui-v1.3.4.pem ] && [ "$PM" = apk ]; then
 cp -p /etc/apk/keys/tgeek-ui-v1.3.4.pem "$WORK/previous-key.pem"
fi
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.4-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -f "$WORK/previous-key.pem" ] || cp -p "$WORK/previous-key.pem" "$BACKUP/"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
 [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "备份：$BACKUP"
if [ "$PM" = apk ]; then
 mkdir -p /etc/apk/keys
 cp tgeek-ui-v1.3.4.pem /etc/apk/keys/
 chmod 644 /etc/apk/keys/tgeek-ui-v1.3.4.pem
 apk verify "./$THEME" "./$APP"
 apk add --no-network "./$THEME" "./$APP"
else
 opkg install "./$THEME" "./$APP"
fi
[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ] || {
 echo "TGEEK 主题未正确安装，保持原主题"; exit 1
}
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci
echo "当前主题：$(uci get luci.main.mediaurlbase)"
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then
 /etc/init.d/tgeek-wireless-engine restart
fi
/usr/libexec/tgeek-wireless-engine-mode status
echo "安装完成，文件保留：$WORK"
)
