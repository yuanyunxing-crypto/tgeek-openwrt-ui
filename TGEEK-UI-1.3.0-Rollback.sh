#!/bin/sh
# TGEEK UI V1.3.0 rollback to the exact V1.2.28 stable baseline.
set -eu
umask 077
. /etc/openwrt_release
REPO='yuanyunxing-crypto/tgeek-openwrt-ui'
REF='release/v1.2.28'
WORK="$(mktemp -d /tmp/tgeek-ui-rollback-1.2.28.XXXXXX)"
cd "$WORK"
download() {
    name="$1"
    url="https://raw.githubusercontent.com/$REPO/$REF/release/v1.2.28/$FORMAT/$name"
    if command -v curl >/dev/null 2>&1; then
        if curl --fail --silent --show-error --location --connect-timeout 15 --max-time 180 -o "$name" "$url"; then return 0; fi
        rm -f "$name"
    fi
    command -v wget >/dev/null 2>&1 || { echo '需要 curl 或 wget 才能下载回滚包'; exit 1; }
    wget -T 180 -O "$name" "$url"
}
case "$DISTRIB_RELEASE" in
  24.10.*)
    PM=opkg; FORMAT=ipk
    THEME='luci-theme-tgeek_1.2.28-1_all.ipk'
    APP='luci-app-tgeek-ui_1.2.28-1_all.ipk'
    THEME_SHA='dc057570a2af0f346ff06acedcdbd3516d67845100a40bce36b11fb963714519'
    APP_SHA='fb40072b2786dbe07b9f1cd886cd105baa855d87f87368d5a8fd51928a175f8e'
    ;;
  25.12.*)
    PM=apk; FORMAT=apk
    THEME='luci-theme-tgeek-1.2.28-r1.apk'
    APP='luci-app-tgeek-ui-1.2.28-r1.apk'
    THEME_SHA='2debbeddac22f76e29dad2dc65ac571e44512cb84bd2e5ee0a99371350160301'
    APP_SHA='63f97de4b69c9e1a93d48954dd16a1620cf23112fbe41c29ea235e49a8f6f182'
    KEY='tgeek-ui-preview.pem'
    KEY_SHA='13511db9c6534f5b201b5c51f48f717f220d898106c3b06d2225bf0e3545961d'
    ;;
  *) echo "不支持此系统版本: $DISTRIB_RELEASE" >&2; exit 1 ;;
esac
command -v "$PM" >/dev/null 2>&1
download "$THEME"; download "$APP"
printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" | sha256sum -c -
if [ -x /etc/init.d/tgeek-wireless-engine ]; then
    /etc/init.d/tgeek-wireless-engine stop >/dev/null 2>&1 || :
    /etc/init.d/tgeek-wireless-engine disable >/dev/null 2>&1 || :
fi
rm -f /etc/tgeek-panel/wireless-engine-enabled
if [ "$PM" = apk ]; then
    download "$KEY"
    printf '%s  %s\n' "$KEY_SHA" "$KEY" | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp "$KEY" /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem
    apk verify "./$THEME" "./$APP"
    apk del luci-app-tgeek-ui luci-theme-tgeek
    apk add --no-network "./$THEME" "./$APP"
else
    opkg install --force-downgrade "./$THEME" "./$APP"
fi
rm -f /etc/init.d/tgeek-wireless-engine /usr/libexec/tgeek-wireless-engine-mode /usr/libexec/tgeek-wireless-engine-daemon.lua
rm -f /usr/share/tgeek-panel/topology-wireless-engine-bridge.lua /usr/share/tgeek-panel/wireless-engine-protected.sha256
rm -rf /usr/share/tgeek-wireless-engine /var/run/tgeek-wireless
BACKUP=''
if [ -r /root/tgeek-ui-v1.3.0-backup-path ]; then
    BACKUP="$(cat /root/tgeek-ui-v1.3.0-backup-path 2>/dev/null || :)"
    case "$BACKUP" in /root/tgeek-ui-v1.3.0-preupgrade-*) ;; *) BACKUP='' ;; esac
fi
if [ -n "$BACKUP" ] && [ -d "$BACKUP" ]; then
    if [ -d "$BACKUP/etc/tgeek-panel" ]; then
        mkdir -p /etc/tgeek-panel
        cp -a "$BACKUP/etc/tgeek-panel/." /etc/tgeek-panel/
    fi
    for f in tgeek-panel tgeek-pve; do
        [ ! -f "$BACKUP/etc/config/$f" ] || cp -p "$BACKUP/etc/config/$f" "/etc/config/$f"
    done
    echo "已恢复 TGEEK 配置备份：$BACKUP"
else
    echo "未找到 V1.3.0 安装前配置备份；保留当前配置，请人工核对。"
fi
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
rm -f /tmp/luci-indexcache.*
rm -rf /tmp/luci-modulecache/
/etc/init.d/rpcd reload 2>/dev/null || :
echo 'TGEEK UI 已回退到 V1.2.28；网络、防火墙、交换机和 PVE 配置未修改。'
echo "回滚下载文件保留在：$WORK"
