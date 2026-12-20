# TGEEK UI V1.3.4-r5 正式版

[安装与升级指南](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.4-r5/TGEEK-UI-1.3.4-Install.md)

- 修复 OpenWrt 25.12 的 apk list 参数冲突。OpenWrt 24.10 使用 opkg。
- 进入软件下载页面自动检查，支持单项检查、版本对比、失败提示和更新后刷新。更新仍需确认。
- 独立检查 TGEEK MosDNS Rules 最新正式版。部分软件源刷新失败时标记可能过期的索引。固定包显示内置清单版本。
- 安装默认使用 GitHub Release 直连，保留可选代理和离线安装。25.12 请使用本次发布的公钥。
