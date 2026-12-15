# TGEEK UI PVE 简化配对
复用原 Exporter 1.4.2，不改变宿主网络、虚拟机或原始采集接口。
## 已安装 Exporter
PVE root SSH 执行：
```sh
bash -c 'f=/etc/default/tgeek-pve-exporter; systemctl is-active --quiet tgeek-pve-exporter.service || exit 1; printf "TGEEK-PVE1|%s|%s|%s\n" "$(sed -n "s/^BIND=//p" "$f")" "$(sed -n "s/^PORT=//p" "$f")" "$(sed -n "s/^TOKEN=//p" "$f")"'
```
复制完整配对码，不要发送给别人。已配对正常则无需重新操作。
## 首次安装
在 GitHub 登录后下载 [setup-pair.sh](pve/setup-pair.sh)，上传到 PVE /tmp，在 root SSH 执行 `bash /tmp/setup-pair.sh`。输入 OpenWrt 实际来源 IPv4，确认自动检测的 PVE 地址，自动生成 Token、安装固定摘要校验过的 Exporter、输出配对码。已有服务不覆盖。
## UI 配对

OpenWrt VM 的 CPU 类型选择 `host` 时，CPU 型号会显示宿主真实型号，不影响 PVE 配对。新版会将通用 hypervisor 标志作为候选信号；真正保存配对前，必须由带 Token 的 PVE Exporter 返回拓扑，并通过本机 DMI UUID 或网卡 MAC 唯一匹配该 OpenWrt VM。无法唯一匹配时拒绝保存，不会把其他 VM 当成本机。
系统 → TGEEK UI 设置 → PVE 宿主配对，粘贴配对码，点击验证并配对。只有宿主返回正确数据才保存原 UCI 配置。解除配对只禁用 OpenWrt 采集。
仅在可信内网和 HTTPS 管理界面操作；Exporter 本身沿用 HTTP Bearer Token，不公开 WAN。原始脚本备份和恢复能力保留。物理机无需配对。原版状态页和采集规则保留。若安装过独立 Panel 需先按 UI 迁移文档备份配置。

## 手动配对（已有采集器）
系统 → TGEEK UI 设置 → PVE 宿主配对，填写宿主内网 IPv4、端口（默认 18765）、原 Token，验证并配对。也可粘贴完整配对码。保存后 Token 不回传、不预填，地址不变时留空沿用旧值。修正原 Exporter host 字符串字段的验证；网络 → 物理端口新增宿主物理网卡实时更新区。CPU 温度、使用率、NVMe 温度沿用原采集器字段，未返回的测点不推断。无需重新安装原 Exporter。

V1.0.9：首次加载并行读取原 PVE 采集脚本，经专用只读 RPC 返回；显示已连接、失败及最后采集时间。原宿主和 Token 不变。
