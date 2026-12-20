# TGEEK UI · OpenWrt 原生管理界面

**当前正式版：V1.3.3（1.3.3-r9）** ｜ [最新正式 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/latest) ｜ [版本固定下载](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.3)

面向 OpenWrt 24.10.x（IPK）及 25.12.x（APK），提供系统总览、网络接口与流量、物理/逻辑拓扑、终端管理、应用中心与可选 PVE 宿主监控。不替换原版 OpenWrt 网络、防火墙、DHCP、路由或 VLAN 功能。

## 安装与下载

| 场景 | 入口 |
|---|---|
| 在线安装、升级 | [一键安装命令](TGEEK-UI-1.3.3-Install.md#1-在线安装--升级24--25-自动识别) |
| 离线安装 | [完整本地安装命令](TGEEK-UI-1.3.3-Install.md#2-离线安装) |
| OpenWrt 24.10.x | [IPK 下载目录（含 SHA256SUMS）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.3/release/v1.3.3/ipk) |
| OpenWrt 25.12.x | [APK 下载目录（含签名公钥及 SHA256SUMS）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.3/release/v1.3.3/apk) |
| PVE 虚拟机 | [宿主 Exporter 安装、配对与排查](TGEEK-UI-PVE-Install.md) |
| 完整安装与回退 | [V1.3.3 安装手册](TGEEK-UI-1.3.3-Install.md) |

### 安装前

确认系统版本、原版 LuCI、依赖及可用存储。原独立 TGEEK Panel 与 UI 包冲突，先按迁移方案备份，不能强制共存。已有 UI 用户可直接按照正式版手册升级，保留 AP、交换机、PVE 配置及无线引擎状态。

```sh
cat /etc/openwrt_release
df -h /tmp /overlay
```

### 在线安装 / 升级

打开 [V1.3.3 完整一键安装文档](TGEEK-UI-1.3.3-Install.md)，复制第1节完整命令到 OpenWrt root SSH。脚本自动识别 24/25、下载到 /tmp、校验 SHA256、备份配置并安装；APK 同时校验签名。首次安装需提前满足原版软件依赖。不会重启网络或整机。

### 离线安装

从对应目录下载应用包、主题包及 SHA256SUMS；APK 另需同批公钥。通过 SCP/SFTP 上传至 `/tmp/tgeek-ui-offline`，在 root SSH 执行 [第2节独立离线安装命令](TGEEK-UI-1.3.3-Install.md#2-离线安装)。依赖必须预先准备；不跳过校验或强制忽略依赖。

| 文件类型 | 应用 | 主题 |
|---|---|---|
| APK | [luci-app-tgeek-ui-1.3.3-r9.apk](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.3/luci-app-tgeek-ui-1.3.3-r9.apk) | [luci-theme-tgeek-1.3.3-r9.apk](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.3/luci-theme-tgeek-1.3.3-r9.apk) |
| IPK | [luci-app-tgeek-ui_1.3.3-9_all.ipk](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.3/luci-app-tgeek-ui_1.3.3-9_all.ipk) | [luci-theme-tgeek_1.3.3-9_all.ipk](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.3/luci-theme-tgeek_1.3.3-9_all.ipk) |

[APK 公钥](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.3/tgeek-ui-v1.3.3.pem) · [APK SHA256SUMS](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.3/SHA256SUMS-APK) · [IPK SHA256SUMS](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.3/SHA256SUMS-IPK)。从 Release 下载校验文件时保存为手册所用的 SHA256SUMS 文件名。

### PVE 宿主对接

物理机无需 Exporter。PVE 虚拟机首次部署在 **PVE 宿主 root SSH** 执行：

```sh
curl -fL --retry 2 -o /tmp/tgeek-pve-setup-pair.sh https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.3/pve/setup-pair.sh
bash /tmp/tgeek-pve-setup-pair.sh
```

输入 OpenWrt 实际来源 IPv4，确认宿主地址，复制配对码。在 OpenWrt LuCI「系统 → TGEEK UI 设置 → PVE 宿主配对」验证并保存。默认端口 18765。已有正常 Exporter 及配对无需重装；不公开 Token、不向 WAN 开放端口。详情见 [完整 PVE 配对手册](TGEEK-UI-PVE-Install.md)。

## V1.3.3 更新

- PVE 和物理机的逻辑接入图统一显示 WAN 接口及其互联网节点。保留虚拟网卡映射，公网 IP 和运营商只显示一次，各 WAN 独立折叠。
- 多个 AP 下的无线终端优先利用两侧空位，空间不足时换行。保留交换机端口和无线归属。
- H3C Magic NX54 支持只读 Web 探测，暂未验证 Mesh 和终端识别。

## 使用、排查与回退

- 安装后选择 TGEEK 主题，进入系统总览、网络拓扑、终端设备和网络接口与流量。
- [安装验收、无线引擎开关与故障回退](TGEEK-UI-1.3.3-Install.md#3-现场验收只读采集)。
- [V1.3.2 正式版回退基线](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.2)；[V1.3.0 → V1.2.28 回退脚本](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)。
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)。

## 版本与源码

正式发布分支：[release/v1.3.3](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.3)；开发分支：[develop/v1.3.3-stable](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/develop/v1.3.3-stable)。历史正式版本仍保留，优先使用最新正式版而非 Preview。




应用ui
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
