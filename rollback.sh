#!/bin/sh
set -eu
ptr=/root/tgeek-ui-backups/latest-full
[ -f "$ptr" ] || { echo 'ERROR: 没有找到完整版安装备份'; exit 1; }
backup=$(cat "$ptr")
case "$backup" in /root/tgeek-ui-backups/full-*) : ;; *) echo 'ERROR: 备份路径异常'; exit 1;; esac
[ -r "$backup/manifest" ] || { echo 'ERROR: 备份清单不存在'; exit 1; }
allowed='usr/libexec/tgeek-ui-temperature usr/libexec/tgeek-ui-read usr/libexec/tgeek-ui-switch usr/libexec/tgeek-ui-device usr/libexec/tgeek-ui-pve-ports usr/libexec/tgeek-ui-lan usr/share/luci/menu.d/luci-app-tgeek-ui.json usr/share/rpcd/acl.d/luci-app-tgeek-ui.json www/luci-static/resources/view/tgeek/dashboard.js www/luci-static/resources/tgeek-ui.css www/luci-static/resources/tgeek-global.css www/luci-static/resources/tgeek-login-lineart.jpg'
for f in $(cat "$backup/manifest"); do case " $allowed " in *" $f "*) : ;; *) echo "ERROR: 清单中存在未知路径 $f";exit 1;; esac; done
for f in $(cat "$backup/manifest"); do
 if [ -f "$backup/old/$f" ]; then
   mkdir -p "/$(dirname "$f")"; cp -p "$backup/old/$f" "/$f"
 else rm -f "/$f"; fi
done
css=/www/luci-static/bootstrap/cascade.css
if [ -f "$backup/old/www/luci-static/bootstrap/cascade.css" ]; then
 cp -p "$backup/old/www/luci-static/bootstrap/cascade.css" "$css"
fi
if [ -f "$backup/previous-marker" ]; then cp -p "$backup/previous-marker" /etc/tgeek-ui-installed
else rm -f /etc/tgeek-ui-installed; fi
rm -f /tmp/luci-indexcache* /tmp/luci-modulecache* 2>/dev/null || true
/etc/init.d/rpcd reload >/dev/null 2>&1 || true
if [ ! -x /usr/libexec/tgeek-ui-lan ]; then
 nft delete table inet tgeek_ui_lan >/dev/null 2>&1 || true
fi
rm -f "$ptr"
echo "PASS: 已恢复安装前状态；备份仍保留于 $backup"
