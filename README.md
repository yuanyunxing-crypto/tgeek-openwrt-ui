# TGEEK UI V1.1.7 Preview

当前测试版：V1.1.7。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.1.7-Install.md)
- [V1.1.7 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.1.7-preview)
- [OpenWrt 25 APK](release/v1.1.7/apk/)
- [OpenWrt 24 IPK](release/v1.1.7/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48987888996)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.1.7 更新

- 选择 GitHub Release 或 HTTPS 下载来源时自动切换 IPK/APK 安装；GitHub 源码仓库切换仅暂存；原生软件源自动匹配分支与架构并提示启用状态。
- 安装前检查已关联的依赖源、下载来源与安装方式是否匹配、当前本地软件包索引是否包含所需原生包名；发现问题直接提示，不启动无效安装任务。
- 新增「快速添加 PassWall」，配套原生源未登记时引导配置，未启用时提示启用并更新，已启用后填写应用及依赖源。
- 保留原生包管理器模拟安装、签名校验、共享任务锁、原有记录及其他功能，不自动安装软件或启用来源。
- IPK/APK 构建及回归测试通过，第三方源实际可用性和 PassWall 安装待实机验证。

[修复说明](native-ui/UI-FIX-1.1.7.md) · [上一版 V1.1.6](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.1.6)
