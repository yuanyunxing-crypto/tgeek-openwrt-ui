#!/bin/sh
# TGEEK UI 1.2.28 rollback to the preserved 1.2.27 package set.
# This script does not touch OpenWrt network configuration or services.
set -eu
umask 077
. /etc/openwrt_release
REPO='yuanyunxing-crypto/tgeek-openwrt-ui'
REF='release/v1.2.27'
WORK="$(mktemp -d /tmp/tgeek-ui-rollback-1.2.27.XXXXXX)"
cd "$WORK"

download() {
    name="$1"
    url="https://raw.githubusercontent.com/$REPO/$REF/release/v1.2.27/$FORMAT/$name"
    if command -v curl >/dev/null 2>&1; then
        if curl --fail --silent --show-error --location --connect-timeout 15 --max-time 180 -o "$name" "$url"; then
            return 0
        fi
        rm -f "$name"
    fi
    command -v wget >/dev/null 2>&1 || { echo '需要 curl 或 wget 才能下载回滚包'; exit 1; }
    wget -T 180 -O "$name" "$url"
}

case "$DISTRIB_RELEASE" in
  24.10.*)
    PM=opkg
    FORMAT=ipk
    THEME='luci-theme-tgeek_1.2.27-1_all.ipk'
    APP='luci-app-tgeek-ui_1.2.27-1_all.ipk'
    THEME_SHA='14ffe6371516fc896bbcfe69d670439ce16374eb78343003c11b9db17df1c465'
    APP_SHA='b17d5d95758ca6946306b7f582e5d0c2d3a28780972dbdbeb2684f9c5993a2b7'
    ;;
  25.12.*)
    PM=apk
    FORMAT=apk
    THEME='luci-theme-tgeek-1.2.27-r1.apk'
    APP='luci-app-tgeek-ui-1.2.27-r1.apk'
    THEME_SHA='de1b20e114b9d6b0bf4791e0ffa7d085d5736ccd62f36d0c02cb4b6b2e97b0a0'
    APP_SHA='0a0539db1f4d693caf41f9e181ab0ec70510f651b68bbb2e9ecb77e978f12377'
    KEY='tgeek-ui-preview.pem'
    KEY_SHA='c0d1c5e8a0606f9b8a2696dd016f5a09a034c456f60e6bad8ec7894a2f61d019'
    ;;
  *) echo "不支持此系统版本: $DISTRIB_RELEASE"; exit 1 ;;
esac

command -v "$PM" >/dev/null 2>&1
download "$THEME"
download "$APP"
printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" | sha256sum -c -

if [ "$PM" = apk ]; then
    download "$KEY"
    printf '%s  %s\n' "$KEY_SHA" "$KEY" | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp "$KEY" /etc/apk/keys/tgeek-ui-v1.2.27-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.2.27-preview.pem
    apk verify "./$THEME" "./$APP"
    # apk-tools does not provide a general --force-downgrade option.
    # Remove only the two TGEEK UI packages, then install the verified old packages.
    apk del luci-app-tgeek-ui luci-theme-tgeek
    apk add "./$THEME" "./$APP"
else
    opkg install --force-downgrade "./$THEME" "./$APP"
fi

# Restore the pre-upgrade TGEEK-owned configuration if the installer created it.
BACKUP=''
if [ -r /root/tgeek-ui-1.2.28-backup-path ]; then
    BACKUP="$(cat /root/tgeek-ui-1.2.28-backup-path 2>/dev/null || :)"
    case "$BACKUP" in /root/tgeek-ui-1.2.28-preupgrade-*) ;; *) BACKUP='' ;; esac
fi
if [ -n "$BACKUP" ] && [ -d "$BACKUP" ]; then
    if [ -d "$BACKUP/etc/tgeek-panel" ]; then
        mkdir -p /etc/tgeek-panel
        cp -a "$BACKUP/etc/tgeek-panel/." /etc/tgeek-panel/
    fi
    for f in tgeek-panel tgeek-pve; do
        [ ! -f "$BACKUP/etc/config/$f" ] || cp -p "$BACKUP/etc/config/$f" "/etc/config/$f"
    done
fi

# Restore only the TGEEK theme selection; no network settings are changed.
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
/etc/init.d/rpcd reload 2>/dev/null || :
echo 'TGEEK UI 已回退到 V1.2.27。'
echo "原配置备份（若安装前创建）仍保留在 /root/tgeek-ui-1.2.28-preupgrade-*。"
echo "回滚下载文件保留在 $WORK。请强制刷新浏览器。"
