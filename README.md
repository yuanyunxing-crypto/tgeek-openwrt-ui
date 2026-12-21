# TGEEK UI V1.3.5 Preview 2

[完整安装与升级手册](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-preview.2/TGEEK-UI-1.3.5-Install.md) · [预发布下载](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.5-preview.2) · [r6 正式版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.4-r6)

本版修复 OpenWrt Python 缺少 time.tzset 时流量服务启动失败的问题，并沿用 V1.3.4-r6 的界面与实时速率逻辑，新增终端累计收发后台计量。按 LAN 终端 MAC 汇总 IPv4 和 IPv6，重启清零，默认每月首日零时清零，可通过 UCI 修改。仅保留本期 RAM 数据。需要 nftables netdev 支持。实机转发开销和卸载覆盖率仍需验证。

| 系统 | 安装包 | 校验 |
| --- | --- | --- |
| OpenWrt 24.10 | [应用](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5-preview.2/luci-app-tgeek-ui_1.3.5-2_all.ipk) · [主题](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5-preview.2/luci-theme-tgeek_1.3.5-2_all.ipk) | [IPK 摘要](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5-preview.2/SHA256SUMS-IPK) |
| OpenWrt 25.12 | [应用](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5-preview.2/luci-app-tgeek-ui-1.3.5-r2.apk) · [主题](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5-preview.2/luci-theme-tgeek-1.3.5-r2.apk) | [APK 摘要](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5-preview.2/SHA256SUMS-APK) · [公钥](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.5-preview.2/tgeek-ui-v1.3.5-preview.2.pem) |

优先在可信 LAN 内通过 SSH 执行安装手册的直连脚本。不要混用旧版公钥或安装包。安装脚本校验并备份后自动应用主题。首次启用独立无线引擎需先保存 AP 连接。

[在线安装](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-preview.2/TGEEK-UI-1.3.5-Install.md#online) · [代理加速](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-preview.2/TGEEK-UI-1.3.5-Install.md#proxy) · [离线安装](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-preview.2/TGEEK-UI-1.3.5-Install.md#offline) · [应用主题](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-preview.2/TGEEK-UI-1.3.5-Install.md#theme) · [无线引擎](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-preview.2/TGEEK-UI-1.3.5-Install.md#wireless) · [后台统计及清零](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-preview.2/TGEEK-UI-1.3.5-Install.md#meter) · [版本回退](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-preview.2/TGEEK-UI-1.3.5-Install.md#rollback)
