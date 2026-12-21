# TGEEK UI · OpenWrt 原生管理界面

**当前正式版：V1.3.5（Stable）** ｜ [最新正式 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/latest) ｜ [版本固定下载](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.5)

面向 OpenWrt 24.10.x（IPK/opkg）及 25.12.x（APK/apk），本次正式包面向 x86_64，提供系统总览、网络接口与流量、物理/逻辑拓扑、终端管理、应用中心与可选 PVE 宿主监控。不替换原版 OpenWrt 网络、防火墙、DHCP、路由或 VLAN 功能。

## 安装与下载

| 场景 | 入口 |
|---|---|
| 在线安装、升级 | [一键安装命令](TGEEK-UI-1.3.5-Install.md#online) |
| GitHub 代理加速安装 | [加速安装命令](TGEEK-UI-1.3.5-Install.md#proxy) |
| 离线安装 | [完整本地安装命令](TGEEK-UI-1.3.5-Install.md#offline) |
| OpenWrt 24.10.x | [IPK 正式包及 SHA256SUMS](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.5) |
| OpenWrt 25.12.x | [APK 正式包、公钥及 SHA256SUMS](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.5) |
| 自动应用主题 | [安装完成后自动应用说明](TGEEK-UI-1.3.5-Install.md#theme) |
| 无线终端及 AiMesh | [启用独立无线引擎、验证与停用](TGEEK-UI-1.3.5-Install.md#wireless) |
| PVE 虚拟机 | [宿主 Exporter 安装、配对与排查](TGEEK-UI-PVE-Install.md) |
| 流量统计 | [统计范围、周期设置及排查](TGEEK-UI-1.3.5-Install.md#meter) |
| 完整安装与回退 | [V1.3.5 安装手册](TGEEK-UI-1.3.5-Install.md) |

### 安装前

确认系统版本、x86_64 架构、原版 LuCI、依赖及可用存储。原独立 TGEEK Panel 与 UI 包冲突，先按迁移方案备份，不能强制共存。已有 UI 用户可直接按照正式版手册升级，保留 AP、交换机、PVE 配置及无线引擎状态。

```sh
cat /etc/openwrt_release
ubus call system board
df -h /tmp /overlay /root
uci -q changes luci
```

### 在线安装 / 升级

打开 [V1.3.5 一键安装命令](TGEEK-UI-1.3.5-Install.md#online)，复制第 3 节完整命令到 OpenWrt root SSH。脚本自动识别 24.10 / 25.12、下载到 /tmp、校验 SHA256、备份配置并安装；APK 同时校验签名。首次安装需提前满足原版软件依赖。安装成功后自动应用 TGEEK 主题，不要求重启网络或整机。

### GitHub 代理加速安装

GitHub 直连下载失败或超时时，使用 [第 4 节代理加速安装命令](TGEEK-UI-1.3.5-Install.md#proxy)（gh-proxy.com 示例）。与直连安装使用同一版本的包、备份和主题自动应用流程；仅使用可信 HTTPS 代理，并通过可信渠道核对下载文件的 SHA256，不能仅信任代理提供的校验文件或公钥。代理不可用则使用离线安装。

### 离线安装

从正式 Release 下载应用包、主题包及 SHA256SUMS；APK 另需同批公钥。通过 SCP/SFTP 上传至 `/tmp/tgeek-ui-offline`，在 root SSH 执行 [第 5 节独立离线安装命令](TGEEK-UI-1.3.5-Install.md#offline)。依赖必须预先准备；不跳过校验或强制忽略依赖。

| 文件类型 | 应用 | 主题 |
|---|---|---|
| APK | [luci-app-tgeek-ui-1.3.5-r3.apk](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5/luci-app-tgeek-ui-1.3.5-r3.apk) | [luci-theme-tgeek-1.3.5-r3.apk](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5/luci-theme-tgeek-1.3.5-r3.apk) |
| IPK | [luci-app-tgeek-ui_1.3.5-3_all.ipk](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5/luci-app-tgeek-ui_1.3.5-3_all.ipk) | [luci-theme-tgeek_1.3.5-3_all.ipk](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5/luci-theme-tgeek_1.3.5-3_all.ipk) |

[APK 公钥](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5/tgeek-ui-v1.3.5.pem) · [APK SHA256SUMS](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5/SHA256SUMS-APK) · [IPK SHA256SUMS](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5/SHA256SUMS-IPK)。从 Release 下载校验文件时保存为手册所用的 SHA256SUMS 文件名。

### 安装后自动应用与启动无线引擎

在线、加速和离线安装均会自动应用 TGEEK 主题，保留现有 AP、交换机、PVE 配置及无线引擎启用状态。若无线引擎原本已启用，升级后会重启采集服务；首次安装或原本关闭则保持关闭。

安装后强制刷新浏览器（Windows：Ctrl+F5；macOS：Command+Shift+R），确认主题：

```sh
uci -q get luci.main.mediaurlbase
```

应显示 `/luci-static/tgeek`。

首次启用独立无线引擎前，先在 LuCI「网络拓扑 → 无线终端识别 → 添加连接」保存 AP 的管理地址、品牌、协议及认证信息，然后在 OpenWrt root SSH 执行：

```sh
/usr/libexec/tgeek-wireless-engine-mode enable
/usr/libexec/tgeek-wireless-engine-mode status
/etc/init.d/tgeek-wireless-engine status
```

正常应为 `mode=v1.3.0`（引擎模式标识，并非 UI 版本）和运行状态。启用后开机自启。等待一至两轮采集，在网络拓扑检查 AP、Mesh 子节点、终端归属及更新时间。详见 [无线引擎启用、诊断及恢复旧版模式](TGEEK-UI-1.3.5-Install.md#wireless)。

### PVE 宿主对接

物理机无需 Exporter。PVE 虚拟机首次部署在 **PVE 宿主 root SSH** 执行：

```sh
curl -fL --retry 2 -o /tmp/tgeek-pve-setup-pair.sh https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/v1.3.5/pve/setup-pair.sh && \
  bash /tmp/tgeek-pve-setup-pair.sh
```

输入 OpenWrt 实际来源 IPv4，确认宿主地址，复制配对码。在 OpenWrt LuCI「系统 → TGEEK UI 设置 → PVE 宿主配对」验证并保存。默认端口 18765。已有正常 Exporter 及配对无需重装；不公开 Token、不向 WAN 开放端口。详情见 [完整 PVE 配对手册](TGEEK-UI-PVE-Install.md)。

## V1.3.5 更新

- 新增持续运行的终端累计流量统计，IPv4 和 IPv6 按终端 MAC 合并。默认每月 1 日 00:00 和系统重启时清零，周期可在配置中调整。
- 累计数据保存在内存，路由器重启和服务重新启动后重新计算。升级可能使当前累计值清零。
- 统计覆盖与转发路径、流量卸载和内核支持有关，实际性能开销及覆盖率需要在目标设备验证。
- 修复部分 OpenWrt Python 缺少 `time.tzset()` 时统计服务启动失败的问题。

- 统一六个自研插件的 GitHub Release 动态更新检查，支持 Stable、Preview、Beta、RC，排除 Draft。
- 单个插件检查、下载或资产匹配失败时独立显示状态，不影响其他插件；按 OpenWrt 版本、架构、包格式匹配安装资产，并执行 SHA256 校验。
- TGEEK Login 等应用按实际 GitHub Release 检查版本，不再仅依赖旧静态清单。
- [TGEEK MosDNS Rules](https://github.com/yuanyunxing-crypto/tgeek-mosdns-rules) 与 [Nikki Device Routing](https://github.com/yuanyunxing-crypto/tgeek-nikki-device-routing) 纳入独立更新管理；没有 Release 的仓库显示「尚无 Release」。
- TGEEK DNS Engine 已移出统一动态更新列表，不自动安装、升级、卸载或更改其现有状态。
- Firewall Fix 仅允许下载、校验及暂存，执行需管理员另行确认。
- 在线、代理加速、离线安装均自动应用 TGEEK 主题；首次启用无线引擎需先配置 AP，升级保留引擎开关。
- H3C NX54 EasyMesh 只读采集仍须设备侧授权；未通过认证时需先解决登录问题，不绕过认证。

## 使用、排查与回退

- 安装成功后已自动应用 TGEEK 主题，刷新 LuCI 后进入系统总览、网络拓扑、终端设备和网络接口与流量。
- [安装验收](TGEEK-UI-1.3.5-Install.md) · [无线引擎开关](TGEEK-UI-1.3.5-Install.md#wireless) · [切回原主题与版本回退](TGEEK-UI-1.3.5-Install.md#rollback)。
- [V1.3.3 正式版回退基线](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.3)；[V1.3.0 → V1.2.28 回退脚本](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)。
- [历史应用中心及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)（历史版本清单仅供参考，以当前版本的 Release 检查为准）。

## 版本与源码

正式发布分支：[release/v1.3.5](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.5)；正式发布标签：[v1.3.5](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.5)；主分支：[main](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/main)。历史正式版本仍保留，优先使用最新正式版而非 Preview。
