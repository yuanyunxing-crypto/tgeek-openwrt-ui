#!/bin/bash
set -euo pipefail
umask 077
[[ $(id -u) == 0 ]] || { echo '请在 PVE root SSH 执行';exit 1; }
CFG=/etc/default/tgeek-pve-exporter
show_code(){
 local host port token allow
 host=$(sed -n 's/^BIND=//p' "$CFG")
 port=$(sed -n 's/^PORT=//p' "$CFG")
 token=$(sed -n 's/^TOKEN=//p' "$CFG")
 allow=$(sed -n 's/^ALLOW=//p' "$CFG")
 [[ -n $host && -n $port && $token =~ ^[A-Za-z0-9_=-]{32,128}$ ]] || { echo '已有配置无效';return 1; }
 printf '\n允许的 OpenWrt 源 IP: %s\n配对码（仅在可信管理界面粘贴，不要分享）：\nTGEEK-PVE1|%s|%s|%s\n' "$allow" "$host" "$port" "$token"
}
if [[ -r $CFG ]]; then
 systemctl is-active --quiet tgeek-pve-exporter.service || { echo '已有 Exporter 未运行，请检查服务，不自动覆盖';exit 1; }
 show_code;exit
fi
read -rp 'OpenWrt 访问 PVE 的源 IPv4: ' OWRT
PVE=$(ip -4 route get "$OWRT" | awk '{for(i=1;i<NF;i++)if($i=="src"){print $(i+1);exit}}')
[[ -n $PVE ]] || { echo '无法判断 PVE 地址';exit 1; }
read -rp "PVE 管理 IPv4 [$PVE]: " HOST
HOST="${HOST:-$PVE}"
TOKEN=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
WORK=$(mktemp -d /tmp/tgeek-pve.XXXXXX)
trap 'rm -rf "$WORK"; unset TOKEN' EXIT
cd "$WORK"
curl -fL --retry 2 --connect-timeout 10 --max-time 120 -o exporter.tar.gz 'https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-panel/eda95b13c3cd4178dd305ee6753da17a3373c25a/TGEEK-PVE-Exporter-1.4.2-InstallKit.tar.gz'
echo '8fd70f85cde4ca49f663f68fdf406eea9d5edb4b27175f5cd8838dcdeed9842b  exporter.tar.gz' | sha256sum -c -
tar -xzf exporter.tar.gz
cd tgeek-pve-exporter-1.4.2
bash setup.sh "$HOST" "$OWRT" 18765 "$TOKEN"
show_code
