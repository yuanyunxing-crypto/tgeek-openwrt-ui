#!/bin/sh
# TGEEK OpenWrt UI V1.0.3 consolidated fresh install
set -eu
cd "$(dirname "$0")"
[ "$(id -u)" = 0 ] || { echo 'ERROR: 请使用 root 运行'; exit 1; }
[ -r /etc/openwrt_release ] || { echo 'ERROR: 非 OpenWrt 系统'; exit 1; }
. /etc/openwrt_release
case "${DISTRIB_RELEASE:-}" in 24.10.*) : ;; *) echo 'ERROR: 当前安装包仅支持 OpenWrt 24.10.x'; exit 1;; esac
ubus list >/dev/null 2>&1 || { echo 'ERROR: ubus 不可用；请先修复系统'; exit 1; }
for c in uci jsonfilter curl tar nft; do command -v "$c" >/dev/null 2>&1 || { echo "ERROR: 缺少 $c"; exit 1; }; done
[ -d /www/luci-static/resources/view ] || { echo 'ERROR: LuCI 文件目录不存在'; exit 1; }
[ -d /usr/share/luci/menu.d ] && [ -d /usr/share/rpcd/acl.d ] || { echo 'ERROR: LuCI/rpcd 文件目录不存在'; exit 1; }
manifest='usr/libexec/tgeek-ui-temperature
usr/libexec/tgeek-ui-read
usr/libexec/tgeek-ui-switch
usr/libexec/tgeek-ui-device
usr/libexec/tgeek-ui-pve-ports
usr/libexec/tgeek-ui-lan
usr/share/luci/menu.d/luci-app-tgeek-ui.json
usr/share/rpcd/acl.d/luci-app-tgeek-ui.json
www/luci-static/resources/view/tgeek/dashboard.js
www/luci-static/resources/tgeek-ui.css
www/luci-static/resources/tgeek-global.css
www/luci-static/resources/tgeek-login-lineart.jpg'
for f in $manifest; do [ -s "payload/$f" ] || { echo "ERROR: 文件缺失 $f"; exit 1; }; done
# Refuse to overwrite arbitrary untracked files on a fresh installation.
marker=/etc/tgeek-ui-installed
if [ ! -e "$marker" ]; then
  for f in $manifest; do
    if [ -e "/$f" ]; then
      echo "ERROR: 找到未登记的旧文件 /$f。请先检查旧版残留，不自动覆盖。"
      exit 1
    fi
  done
fi
css=/www/luci-static/bootstrap/cascade.css
mkdir -p /root/tgeek-ui-backups
backup="/root/tgeek-ui-backups/full-$(date +%Y%m%d-%H%M%S)-$$"
mkdir -p "$backup/old"
printf '%s\n' "$manifest" > "$backup/manifest"
[ ! -e "$marker" ] || cp -p "$marker" "$backup/previous-marker"
for f in $manifest; do
  if [ -f "/$f" ]; then mkdir -p "$backup/old/$(dirname "$f")"; cp -p "/$f" "$backup/old/$f"; fi
done
if [ -f "$css" ]; then
  mkdir -p "$backup/old/www/luci-static/bootstrap"
  cp -p "$css" "$backup/old/www/luci-static/bootstrap/cascade.css"
fi
printf '%s\n' "$backup" > /root/tgeek-ui-backups/latest-full
install_failed() {
  echo 'ERROR: 安装未通过验证，尝试自动回滚。'
  sh ./rollback.sh || echo 'ERROR: 自动回滚也失败，请保留 SSH 会话和备份目录。'
}
trap 'install_failed' EXIT
for f in $manifest; do
  mkdir -p "/$(dirname "$f")"
  cp -p "payload/$f" "/$f"
done
chmod 755 /usr/libexec/tgeek-ui-temperature /usr/libexec/tgeek-ui-read /usr/libexec/tgeek-ui-switch /usr/libexec/tgeek-ui-device /usr/libexec/tgeek-ui-pve-ports /usr/libexec/tgeek-ui-lan
chmod 644 /usr/share/luci/menu.d/luci-app-tgeek-ui.json /usr/share/rpcd/acl.d/luci-app-tgeek-ui.json /www/luci-static/resources/view/tgeek/dashboard.js /www/luci-static/resources/tgeek-ui.css /www/luci-static/resources/tgeek-global.css
# Apply a single reversible import to the original Bootstrap cascade; never replace authentication or menu template.
if [ -f "$css" ]; then
  sed -i '/@import url("\/luci-static\/resources\/tgeek-global.css.*TGEEK UI v1\.0\.[0-9]* \*\//d' "$css"
  tmp="$(mktemp /tmp/tgeek-css.XXXXXX)"
  { printf '%s\n' '@import url("/luci-static/resources/tgeek-global.css?v=1.0.3-r20"); /* TGEEK UI v1.0.3 */'; cat "$css"; } > "$tmp"
  cat "$tmp" > "$css"
  rm -f "$tmp"
fi
printf '%s\n' 'TGEEK UI 1.0.3 COMPLETE' > "$marker"
rm -f /tmp/luci-indexcache* /tmp/luci-modulecache* 2>/dev/null || true
/etc/init.d/rpcd reload >/dev/null 2>&1 || true
sh ./verify.sh
trap - EXIT
echo 'PASS: 完整版安装完成；在原版 LuCI 顶部点击「总览」。'
echo "备份位置：$backup"
