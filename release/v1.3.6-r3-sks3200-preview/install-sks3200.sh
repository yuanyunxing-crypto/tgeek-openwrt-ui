#!/bin/sh
# Install the existing SKS3200 preview into TGEEK UI, without a new directory.
set -eu
umask 077

[ -r /etc/openwrt_release ] || { echo '无法读取 OpenWrt 系统版本'; exit 1; }
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
  24.10.*)
    TGE_MODE=ipk
    TGE_NAME=luci-app-tgeek-ui_1.3.6-3_all.ipk
    TGE_HASH=a128efce0ee4b77d423b0a0384ecc22fb5e07b970a7b43c1d68328723b4c5d07
    ;;
  25.12.*)
    TGE_MODE=apk
    TGE_NAME=luci-app-tgeek-ui-1.3.6-r3.apk
    TGE_HASH=91ed2a82ef71ddcbe1dcf3bb3c8e07771b4f1b4e3ea443a4c0acef4ac81ad330
    ;;
  *) echo "不支持的系统版本：$DISTRIB_RELEASE（支持 24.10.x 和 25.12.x）"; exit 1 ;;
esac

TGE_PROXY="${TGEEK_GITHUB_PROXY:-}"
case "$TGE_PROXY" in ''|https://*/) ;; *) echo '代理前缀必须以 https:// 开头并以 / 结尾'; exit 1 ;; esac
TGE_BASE="${TGE_PROXY}https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/67e1b8678b2c1f98d4a5edfad8e23216594c2ed8/release/v1.3.6-r3-sks3200-preview"
TGE_APP="/tmp/$TGE_NAME"
TGE_APP_CREATED=0
TGE_KEY_TMP=''
TGE_KEY_DST='/etc/apk/keys/tgeek-ui-sks3200-r3.pem'
TGE_KEY_CREATED=0
cleanup() {
  [ "$TGE_APP_CREATED" -eq 0 ] || rm -f "$TGE_APP"
  [ -z "$TGE_KEY_TMP" ] || rm -f "$TGE_KEY_TMP"
  [ "$TGE_KEY_CREATED" -eq 0 ] || rm -f "$TGE_KEY_DST"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
fetch() {
  if command -v curl >/dev/null 2>&1; then
    curl -fLsS --retry 2 --connect-timeout 12 --max-time 120 -o "$2" "$1"
  elif command -v uclient-fetch >/dev/null 2>&1; then
    uclient-fetch -q -O "$2" "$1"
  elif command -v wget >/dev/null 2>&1; then
    wget -q -O "$2" "$1"
  else
    echo '没有可用的下载工具（curl、uclient-fetch 或 wget）' >&2
    return 1
  fi
}
verify() { printf '%s  %s\n' "$2" "$1" | sha256sum -c -; }

echo '===== 下载并验证 TGEEK UI 应用 ====='
if [ -L "$TGE_APP" ]; then
  echo "临时路径是符号链接，请检查：$TGE_APP"; exit 1
elif [ -e "$TGE_APP" ]; then
  [ -f "$TGE_APP" ] || { echo "临时路径不是普通文件：$TGE_APP"; exit 1; }
  verify "$TGE_APP" "$TGE_HASH" || { echo '已有同名文件校验失败，请检查后重试'; exit 1; }
  echo '复用已校验的现有临时包'
else
  TGE_APP_CREATED=1
  fetch "$TGE_BASE/$TGE_NAME" "$TGE_APP"
  verify "$TGE_APP" "$TGE_HASH"
fi

if [ "$TGE_MODE" = apk ]; then
  [ -d /etc/apk/keys ] || { echo '未找到系统 APK 密钥目录'; exit 1; }
  TGE_KEY_CACHE='/tmp/tgeek-ui-sks3200-preview.pem'
  if [ -L "$TGE_KEY_CACHE" ]; then
    echo "临时密钥路径是符号链接，请检查：$TGE_KEY_CACHE"; exit 1
  elif [ -e "$TGE_KEY_CACHE" ]; then
    [ -f "$TGE_KEY_CACHE" ] || { echo '已有临时密钥路径不是普通文件'; exit 1; }
    TGE_KEY_SOURCE="$TGE_KEY_CACHE"
  else
    TGE_KEY_TMP="$(mktemp /tmp/tgeek-ui-key.XXXXXX)"
    fetch "$TGE_BASE/tgeek-ui-sks3200-preview.pem" "$TGE_KEY_TMP"
    TGE_KEY_SOURCE="$TGE_KEY_TMP"
  fi
  verify "$TGE_KEY_SOURCE" 911ce307ef563709da1b1a3b4f06b1aa2b193fbd7ccc239e6331a164742faa0c
  if [ -L "$TGE_KEY_DST" ]; then
    echo "密钥路径是符号链接，请检查：$TGE_KEY_DST"; exit 1
  elif [ -e "$TGE_KEY_DST" ]; then
    [ -f "$TGE_KEY_DST" ] || { echo '已有密钥路径不是普通文件'; exit 1; }
    verify "$TGE_KEY_DST" 911ce307ef563709da1b1a3b4f06b1aa2b193fbd7ccc239e6331a164742faa0c || { echo '已有同名密钥不匹配，请检查'; exit 1; }
  else
    TGE_KEY_CREATED=1
    cp "$TGE_KEY_SOURCE" "$TGE_KEY_DST"
    chmod 644 "$TGE_KEY_DST"
  fi
  apk verify "$TGE_APP"
fi

echo '===== 备份现有配置 ====='
set --
[ ! -f /etc/config/luci ] || set -- "$@" etc/config/luci
[ ! -f /etc/config/tgeek_meter ] || set -- "$@" etc/config/tgeek_meter
[ ! -d /etc/tgeek-panel ] || set -- "$@" etc/tgeek-panel
if [ "$#" -gt 0 ]; then
  TGE_BACKUP="$(mktemp /root/tgeek-ui-backup.XXXXXX)"
  if ! tar -czf "$TGE_BACKUP" -C / "$@"; then
    rm -f "$TGE_BACKUP"
    echo '备份失败，未继续安装'
    exit 1
  fi
  echo "配置备份文件（gzip 压缩包）：$TGE_BACKUP"
else
  echo '未发现需要备份的现有 TGEEK 配置'
fi

echo '===== 更新 UI 应用 ====='
TGE_METER_KNOWN=0
TGE_METER_ENABLED=0
TGE_METER_RUNNING=0
if [ -x /etc/init.d/tgeek-lan-meter ]; then
  TGE_METER_KNOWN=1
  if /etc/init.d/tgeek-lan-meter enabled >/dev/null 2>&1; then TGE_METER_ENABLED=1; fi
  if /etc/init.d/tgeek-lan-meter running >/dev/null 2>&1; then TGE_METER_RUNNING=1; fi
fi
TGE_INSTALL_STATUS=0
if [ "$TGE_MODE" = apk ]; then
  if ! apk info -e luci-app-tgeek-ui >/dev/null 2>&1; then apk update; fi
  apk add "$TGE_APP" || TGE_INSTALL_STATUS=$?
else
  if ! opkg status luci-app-tgeek-ui 2>/dev/null | grep -q '^Status: .* installed$'; then opkg update; fi
  opkg install "$TGE_APP" || TGE_INSTALL_STATUS=$?
fi
if [ "$TGE_METER_KNOWN" -eq 1 ] && [ -x /etc/init.d/tgeek-lan-meter ]; then
  # The existing package hook enables and starts this service. Restore a
  # previously disabled/stopped service without altering its configuration.
  if [ "$TGE_METER_ENABLED" -eq 0 ]; then
    /etc/init.d/tgeek-lan-meter disable >/dev/null 2>&1 || echo '无法恢复流量服务的原自启状态'
  fi
  if [ "$TGE_METER_RUNNING" -eq 0 ]; then
    /etc/init.d/tgeek-lan-meter stop >/dev/null 2>&1 || :
  elif ! /etc/init.d/tgeek-lan-meter running >/dev/null 2>&1; then
    /etc/init.d/tgeek-lan-meter start >/dev/null 2>&1 || echo '无法恢复原先运行中的流量服务'
  fi
fi
[ "$TGE_INSTALL_STATUS" -eq 0 ] || { echo '安装失败；如果提示缺少依赖，请更新软件源后重试'; exit "$TGE_INSTALL_STATUS"; }
echo '安装完成。请刷新 LuCI；现有主题设置保持不变。'
