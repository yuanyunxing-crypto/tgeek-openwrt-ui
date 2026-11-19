#!/bin/sh
set -eu
marker=/etc/tgeek-ui-installed
[ -f "$marker" ] || { echo 'TGEEK UI 未安装或安装标记缺失，拒绝盲目删除'; exit 1; }
if [ -f /root/tgeek-ui-backups/latest-full ]; then
 echo '正在按最近安装前快照恢复（保留 Nikki / MosDNS 配置）'
 cd "$(dirname "$0")"
 sh ./rollback.sh
else
 echo 'ERROR: 安装备份指针缺失。请先人工确认现有主题文件，拒绝删除。'
 exit 1
fi
