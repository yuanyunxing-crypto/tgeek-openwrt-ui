# TGEEK UI V1.0.5 — PVE 配对及采集
沿用 Panel r50 原始 configure-pve.sh、tgeek-panel-pve 和 PVE Exporter 1.4.2。无需额外安装 Panel，不修改 PVE 网络、虚拟机配置或防火墙。已有 Exporter 无需重装。

## PVE 宿主首次安装（已有则跳过）
在 PVE root SSH 执行：
```sh
(
 set -e
 cd /tmp
 curl -fL --connect-timeout 10 --max-time 120 -o TGEEK-PVE-Exporter-1.4.2-InstallKit.tar.gz 'https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-panel/eda95b13c3cd4178dd305ee6753da17a3373c25a/TGEEK-PVE-Exporter-1.4.2-InstallKit.tar.gz'
 echo '8fd70f85cde4ca49f663f68fdf406eea9d5edb4b27175f5cd8838dcdeed9842b  TGEEK-PVE-Exporter-1.4.2-InstallKit.tar.gz' | sha256sum -c -
 tar -xzf TGEEK-PVE-Exporter-1.4.2-InstallKit.tar.gz
 cd tgeek-pve-exporter-1.4.2
 bash setup.sh
)
```
输入 PVE 实际内网管理 IPv4、OpenWrt 到 PVE 的实际源 IPv4、端口（18765）。向导生成独立 TGEEK Token。不是 PVE API 8006 的令牌。仅可信内网使用 HTTP，不暴露 WAN。
已有宿主查看服务及不含凭据的配置：
```sh
systemctl is-active tgeek-pve-exporter.service
sed -n '/^BIND=/p; /^ALLOW=/p; /^PORT=/p' /etc/default/tgeek-pve-exporter
```
如果忘记 Token，在 PVE 本机私下查看 /etc/default/tgeek-pve-exporter 的 TOKEN 字段，不要发给他人或贴到聊天。

## OpenWrt 配对
在已安装 TGEEK UI 的 OpenWrt SSH 执行：
```sh
sh /usr/share/tgeek-panel/configure-pve.sh status
```
已有正确配对无需重新设置。如果未配置，执行：
```sh
(
 set -e
 printf 'PVE 内网 IPv4: '; read -r PVE_IP
 ip -4 route get "$PVE_IP"
 printf 'Exporter 端口 [18765]: '; read -r PORT
 PORT=${PORT:-18765}
 printf 'TGEEK 监控 Token: '; read -r -s TOKEN; printf '\n'
 trap 'unset TOKEN' EXIT
 sh /usr/share/tgeek-panel/configure-pve.sh enable "$PVE_IP" "$PORT" "$TOKEN"
 unset TOKEN
 sh /usr/share/tgeek-panel/configure-pve.sh status
)
```
route get 的 src 必须等于 PVE ALLOW。原脚本将配置保存至 /etc/config/tgeek-panel（0600）。不要共享该文件。

## 验证
```sh
timeout 6 /usr/libexec/tgeek-panel-pve 2>/dev/null | awk -F '\t' '
$1=="TGEEK_PVE" {found=1; if($2=="ERROR") print "PVE 请求失败"; else if($2~/^\{.*"host"/) print "PVE 配对成功，宿主数据已返回"; else print "返回格式异常"}
END {if(!found) print "未收到宿主数据，检查启用状态和 Token"}'
```
进入 系统 → 硬件监控，网络 → 网络拓扑 / 物理端口。宿主 CPU 温度和 NVMe 直连采集，来宾内存单独读取。拓扑依赖真实桥成员和 VM 身份匹配。无宿主数据不伪造。
PVE 网络异常时，在宿主执行 bash /usr/local/share/tgeek-pve-exporter/diagnose-network.sh。禁用只需在 OpenWrt 执行 sh /usr/share/tgeek-panel/configure-pve.sh disable。
原版完整说明：[Exporter 1.4.2](https://github.com/yuanyunxing-crypto/tgeek-openwrt-panel/blob/eda95b13c3cd4178dd305ee6753da17a3373c25a/TGEEK-PVE-1.4.2-Install.md)。目前只核对源码兼容，未在用户宿主实测。
