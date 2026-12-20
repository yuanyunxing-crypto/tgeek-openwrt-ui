# TGEEK UI V1.3.4-r4 正式版

[在线和离线安装](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.4-r4/TGEEK-UI-1.3.4-Install.md) · [启用无线引擎](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.4-r4/TGEEK-UI-1.3.4-Install.md#3-启用独立无线引擎)

打开「软件下载 → 内置应用 → 网络与安全」，单独勾选 TGEEK MosDNS Rules 并确认安装。原版 MosDNS 继续独立安装。新安装不会自动应用规则，安装后打开「服务 → TGEEK MosDNS Rules」配置。

后续点击「检查更新」，有更新时核对当前版本及目标版本，点击该行「更新」。程序只跟踪 [官方仓库](https://github.com/yuanyunxing-crypto/tgeek-mosdns-rules) 的最新正式发行，需直连 GitHub API 及发布文件。仅支持 x86/64 的 24.10.x 和 25.12.x。安装时从现有源补齐依赖。下载包按同一发行的 SHA256SUMS 核验，第三方 APK 使用单次本地免签，仅在信任发布者时确认。操作前备份规则和配置。旧 TGEEK MosDNS 不会自动卸载或迁移，不要同时接管 DNS。

OpenWrt 24.10 使用 1.3.4-4 IPK，25.12 使用 1.3.4-r4 APK。请使用同批次公钥及校验文件。r4 测试包与本版的包版本相同，已安装测试包的设备无需重复安装。H3C NX54 仍需 OpenWrt 已有访问权限。