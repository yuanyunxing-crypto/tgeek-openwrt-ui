#!/bin/sh
# TGEEK UI V1.3.0 development rollback -> stable V1.2.28
# Downloads only fixed V1.2.28 packages; verifies SHA256 and APK signature.
# Does not alter network, firewall, DHCP, routing, VLAN, switch or PVE settings.
set -eu

REPO="yuanyunxing-crypto/tgeek-openwrt-ui"
REF="release/v1.2.28"
BASE="https://raw.githubusercontent.com/$REPO/$REF/release/v1.2.28"
WORK="$(mktemp -d /tmp/tgeek-ui-rollback-1.2.28.XXXXXX)"
KEEP_WORK=1

fail() { echo "回滚中止：$*" >&2; exit 1; }
need() { command -v "$1" >/dev/null 2>&1 || fail "缺少命令 $1"; }

. /etc/openwrt_release

case "$DISTRIB_RELEASE" in
  24.10.*)
    PM="opkg"
    THEME="luci-theme-tgeek_1.2.28-1_all.ipk"
    APP="luci-app-tgeek-ui_1.2.28-1_all.ipk"
    THEME_SHA="dc057570a2af0f346ff06acedcdbd3516d67845100a40bce36b11fb963714519"
    APP_SHA="fb40072b2786dbe07b9f1cd886cd105baa855d87f87368d5a8fd51928a175f8e"
    DIR="ipk"
    ;;
  25.12.*)
    PM="apk"
    THEME="luci-theme-tgeek-1.2.28-r1.apk"
    APP="luci-app-tgeek-ui-1.2.28-r1.apk"
    THEME_SHA="2debbeddac22f76e29dad2dc65ac571e44512cb84bd2e5ee0a99371350160301"
    APP_SHA="63f97de4b69c9e1a93d48954dd16a1620cf23112fbe41c29ea235e49a8f6f182"
    DIR="apk"
    ;;
  *)
    fail "仅支持 OpenWrt 24.10.x（IPK）和 25.12.x（APK），当前为 $DISTRIB_RELEASE"
    ;;
esac

need sha256sum
if command -v curl >/dev/null 2>&1; then
  fetch() { curl --fail --silent --show-error --location --connect-timeout 15 --max-time 180 -o "$2" "$1"; }
elif command -v wget >/dev/null 2>&1; then
  fetch() { wget -T 180 -O "$2" "$1"; }
else
  fail "需要 curl 或 wget 下载 V1.2.28 回退包"
fi

echo "系统：$DISTRIB_RELEASE"
echo "目标：TGEEK UI V1.2.28"
echo "下载目录：$WORK"

fetch "$BASE/$DIR/$THEME" "$WORK/$THEME"
fetch "$BASE/$DIR/$APP" "$WORK/$APP"
printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$WORK/$THEME" "$APP_SHA" "$WORK/$APP" | sha256sum -c - || fail "V1.2.28 包摘要不匹配"

if [ "$PM" = "apk" ]; then
  need apk
  KEY="$WORK/tgeek-ui-preview.pem"
  fetch "$BASE/apk/tgeek-ui-preview.pem" "$KEY"
  printf '%s  %s\n' "13511db9c6534f5b201b5c51f48f717f220d898106c3b06d2225bf0e3545961d" "$KEY" | sha256sum -c - || fail "V1.2.28 APK 公钥摘要不匹配"
  mkdir -p /etc/apk/keys
  cp "$KEY" /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem
  chmod 644 /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem
  apk verify "$WORK/$THEME" "$WORK/$APP" || fail "V1.2.28 APK 签名验证失败"
else
  need opkg
fi

# Stop the optional V1.3.0 collector before package changes.
if [ -x /usr/libexec/tgeek-wireless-engine-mode ]; then
  /usr/libexec/tgeek-wireless-engine-mode disable || fail "无法关闭 V1.3.0 无线引擎"
fi
if [ -x /etc/init.d/tgeek-wireless-engine ]; then
  /etc/init.d/tgeek-wireless-engine stop >/dev/null 2>&1 || :
  /etc/init.d/tgeek-wireless-engine disable >/dev/null 2>&1 || :
fi
if [ -d /etc/tgeek-panel ]; then
  rm -f /etc/tgeek-panel/wireless-engine-enabled
fi

# Snapshot current settings before downgrading. Credentials remain on-device.
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="/root/tgeek-ui-rollback-current-$STAMP"
mkdir -p "$BACKUP/etc/config"
chmod 700 "$BACKUP" "$BACKUP/etc" "$BACKUP/etc/config"
if [ -d /etc/tgeek-panel ]; then cp -a /etc/tgeek-panel "$BACKUP/etc/"; fi
for f in /etc/config/tgeek-panel /etc/config/tgeek-pve /etc/config/luci; do
  if [ -f "$f" ]; then cp -p "$f" "$BACKUP/etc/config/"; chmod 600 "$BACKUP/etc/config/$(basename "$f")"; fi
done
echo "$BACKUP" > /root/tgeek-ui-rollback-backup-path
chmod 600 /root/tgeek-ui-rollback-backup-path
echo "当前配置备份：$BACKUP"

if [ "$PM" = "apk" ]; then
  # apk-tools does not provide a general --force-downgrade option.
  # Remove only the two TGEEK UI packages, then install the verified local V1.2.28 packages.
  if apk info -e luci-app-tgeek-ui >/dev/null 2>&1; then apk del luci-app-tgeek-ui; fi
  if apk info -e luci-theme-tgeek >/dev/null 2>&1; then apk del luci-theme-tgeek; fi
  apk add --no-network "$WORK/$THEME" "$WORK/$APP"
else
  opkg install --force-downgrade "$WORK/$THEME" "$WORK/$APP"
fi

# Restore the just-saved TGEEK/PVE/LuCI settings after package scripts have run.
if [ -d "$BACKUP/etc/tgeek-panel" ]; then
  [ ! -d /etc/tgeek-panel ] || mv /etc/tgeek-panel "/etc/tgeek-panel.rollback-$STAMP"
  cp -a "$BACKUP/etc/tgeek-panel" /etc/
fi
for name in tgeek-panel tgeek-pve luci; do
  if [ -f "$BACKUP/etc/config/$name" ]; then
    cp -p "$BACKUP/etc/config/$name" "/etc/config/$name"
  fi
done

uci -q set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
rm -f /tmp/luci-indexcache.*
rm -rf /tmp/luci-modulecache/
/etc/init.d/rpcd reload >/dev/null 2>&1 || :

echo "回滚完成：TGEEK UI V1.2.28"
echo "无线引擎已关闭；原 AP 采集路径恢复。"
echo "配置备份保留：$BACKUP"
echo "回滚包保留：$WORK"
echo "请强制刷新浏览器；无需重启 network 或整机。"
