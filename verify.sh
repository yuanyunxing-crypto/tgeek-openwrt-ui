#!/bin/sh
set -eu
[ -f /etc/tgeek-ui-installed ] || { echo 'FAIL: 安装标记缺失'; exit 1; }
ubus list >/dev/null 2>&1 || { echo 'FAIL: ubus 无法连接'; exit 1; }
for f in \
 /usr/libexec/tgeek-ui-temperature /usr/libexec/tgeek-ui-read /usr/libexec/tgeek-ui-switch /usr/libexec/tgeek-ui-device /usr/libexec/tgeek-ui-pve-ports /usr/libexec/tgeek-ui-lan \
 /usr/share/luci/menu.d/luci-app-tgeek-ui.json /usr/share/rpcd/acl.d/luci-app-tgeek-ui.json \
 /www/luci-static/resources/view/tgeek/dashboard.js /www/luci-static/resources/tgeek-ui.css /www/luci-static/resources/tgeek-global.css /www/luci-static/resources/tgeek-login-lineart.jpg; do
 [ -s "$f" ] || { echo "FAIL: $f 不存在"; exit 1; }
done
for f in /usr/libexec/tgeek-ui-?*; do [ -f "$f" ] && sh -n "$f" || { echo "FAIL: Shell 语法 $f"; exit 1; }; done
grep -q '"总览"' /usr/share/luci/menu.d/luci-app-tgeek-ui.json || { echo 'FAIL: 总览菜单标题缺失'; exit 1; }
# Read-only status collection (no changes to Nikki/MosDNS).
status=$(/usr/libexec/tgeek-ui-read status 2>/dev/null) || { echo 'FAIL: 系统采集退出异常'; exit 1; }
printf '%s' "$status" | jsonfilter -e '@.hostname' >/dev/null 2>&1 || { echo 'FAIL: 系统采集输出非有效 JSON'; exit 1; }
js_file=/www/luci-static/resources/view/tgeek/dashboard.js
if command -v stat >/dev/null 2>&1; then
 js_mode=$(stat -c %a "$js_file" 2>/dev/null || true)
 [ "$js_mode" = '644' ] || echo 'WARN: 首页 JS 权限并非 644'
else
 js_mode=$(ls -ld "$js_file" 2>/dev/null | awk 'NR==1 {print $1}')
 case "$js_mode" in
  -rw-r--r--) : ;;
  '') echo 'WARN: 无法检查首页 JS 权限（stat/ls 不可用）' ;;
  *) echo 'WARN: 首页 JS 权限并非 644' ;;
 esac
fi
if ! printf '%s' "$status" | jsonfilter -e '@.lan.ready' | grep -qx true; then
 echo 'WARN: LAN 流量计数暂不可用，请确认 LAN 接口与 nftables'
fi
echo 'PASS: ubus / 采集接口 / LuCI 文件 / 菜单结构检查通过'
echo '注意：浏览器实际登录与 Nikki 写入仍需在设备上测试。'
