# TGEEK UI V1.3.6 · PVE 宿主对接与硬件监控
复用已验证的 Exporter 1.4.2，不改变宿主网络、虚拟机或原始采集接口。适用于 PVE 中运行的 OpenWrt 24.10 / 25.12；物理机无需部署。先完成 [TGEEK UI 正式版安装](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.6/TGEEK-UI-1.3.6-Install.md)。
## 已安装 Exporter
PVE root SSH 执行：
```sh
bash -c 'f=/etc/default/tgeek-pve-exporter; systemctl is-active --quiet tgeek-pve-exporter.service || exit 1; printf "TGEEK-PVE1|%s|%s|%s\n" "$(sed -n "s/^BIND=//p" "$f")" "$(sed -n "s/^PORT=//p" "$f")" "$(sed -n "s/^TOKEN=//p" "$f")"'
```
复制完整配对码，不要发送给别人。已配对正常则无需重新操作。
## 首次安装
在 PVE root SSH 执行以下命令（不要在 OpenWrt 虚拟机中执行）：

```sh
curl -fL --retry 2 -o /tmp/tgeek-pve-setup-pair.sh https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.6/pve/setup-pair.sh
bash /tmp/tgeek-pve-setup-pair.sh
```

也可以先在电脑下载 [setup-pair.sh](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.6/pve/setup-pair.sh)，上传到 PVE /tmp 后执行；首次部署脚本仍需要访问 GitHub 下载并校验 Exporter。输入 OpenWrt 实际来源 IPv4，确认自动检测的 PVE 地址，自动生成 Token、安装固定摘要校验过的 Exporter、输出配对码。已有服务不覆盖。
## UI 配对
系统 → TGEEK UI 设置 → PVE 宿主配对，粘贴配对码，点击验证并配对。只有宿主返回正确数据才保存原 UCI 配置。解除配对只禁用 OpenWrt 采集。
仅在可信内网和 HTTPS 管理界面操作；Exporter 本身沿用 HTTP Bearer Token，不公开 WAN。原始脚本备份和恢复能力保留。物理机无需配对。原版状态页和采集规则保留。若安装过独立 Panel 需先按 UI 迁移文档备份配置。

## 手动配对（已有采集器）
系统 → TGEEK UI 设置 → PVE 宿主配对，填写宿主内网 IPv4、端口（默认 18765）、原 Token，验证并配对。也可粘贴完整配对码。保存后 Token 不回传、不预填，地址不变时留空沿用旧值。修正原 Exporter host 字符串字段的验证；网络 → 物理端口新增宿主物理网卡实时更新区。CPU 温度、使用率、NVMe 温度沿用原采集器字段，未返回的测点不推断。无需重新安装原 Exporter。

首次加载读取 PVE 采集数据，显示连接状态及最后采集时间。已有宿主地址和 Token 无需因 UI 升级而变更。

## 安装后检查与故障排查

PVE root SSH（只读）：

```sh
systemctl is-active tgeek-pve-exporter.service
systemctl status tgeek-pve-exporter.service --no-pager
ss -lntp | grep ':18765'
journalctl -u tgeek-pve-exporter.service -n 30 --no-pager
```

OpenWrt 通过 LuCI「系统 → TGEEK UI 设置 → PVE 宿主配对」验证连接，再进入「状态 → 系统总览」查看硬件信息、「网络 → 网络接口与流量」与「网络 → 网络拓扑」查看宿主网卡及虚拟网桥。确认虚拟机实际网卡与 PVE 网桥对应，不依据网卡名称猜测 WAN/LAN。

- 401：检查原 Token 是否正确、是否使用 Exporter 的认证方式；不要公开 Token 或配对码。
- 超时或拒绝连接：检查 Exporter 服务、监听地址、实际 OpenWrt 源 IP、内网路由及访问控制；不建议关闭防火墙或开放公网端口。
- 无温度或物理网卡数据：检查宿主是否提供相应测点；无数据不代表宿主故障。
- 已配对正常：升级 TGEEK UI 时无需重装 Exporter，也无需重新生成 Token。

PVE 端脚本只在首次部署时需要联网；复制脚本不等于完全离线安装 Exporter。完全离线宿主应另行准备经过原固定摘要校验的安装套件及系统依赖，不能用未经验证的替代包。

