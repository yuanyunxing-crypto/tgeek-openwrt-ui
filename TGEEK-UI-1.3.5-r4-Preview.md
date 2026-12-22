# TGEEK UI V1.3.5-r4 Preview 1

本预览版修复 V1.3.5 软件仓库在 OpenWrt 25 上将已安装清单误当作软件源、导致未安装软件检查失败的问题，并修复 Login 同一系统系列的构建版本匹配。新安装和更新检查使用同一发布资产与 SHA256 校验。未安装的 Nikki 和原版 MosDNS 显示现有安装方式；OAF 和 Firewall Fix 仍保留内核与系统约束。

[完整安装手册](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.5-r4-preview.1/TGEEK-UI-1.3.5-r4-Preview-Install.md) 提供在线直连、代理加速、离线安装、主题应用和无线引擎启用。软件包修订为 IPK 1.3.5-4 和 APK 1.3.5-r4，可以从正式版 r3 升级。

测试使用官方 OpenWrt 24.10.8 与 25.12.7 用户态环境；25.12.7 验证了仓库对 TTYD 的检查和安装及对 Login 1.3.1 的选择和安装，GitHub Release 元数据使用经过核对的测试数据。未在真实路由器和浏览器登录流程中验证。

本版是预览版，不替换最新正式 Release。升级会重启流量计量服务，当前累计值可能清零。建议先在测试设备验证，并在安装前备份。
