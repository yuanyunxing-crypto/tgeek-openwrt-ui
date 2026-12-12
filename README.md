# TGEEK UI V1.1.4 Preview

当前测试版：V1.1.4。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.1.4-Install.md)
- [V1.1.4 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.1.4-preview)
- [OpenWrt 25 APK](release/v1.1.4/apk/)
- [OpenWrt 24 IPK](release/v1.1.4/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48965222049)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.1.4 更新

- 新增一级菜单「软件下载」，独立下载图标，直接进入原软件下载页面。
- 系统下原应用中心子菜单统一显示「软件下载」，主题按明确路由显示名称，避免旧翻译或菜单缓存造成标题不一致。
- 两个下载入口使用相同的页面和 ACL，保留内置应用、自定义应用、软件源管理及原安装任务机制。
- 原「应用程序 → 应用中心」卡片分类、搜索和第三方应用原生路由不变；其他监控、拓扑和硬件功能不变。
- 菜单路由一致性测试、IPK/APK 构建及签名验证通过，实际设备菜单显示仍待验证。

[修复说明](native-ui/UI-FIX-1.1.4.md) · [上一版 V1.1.3](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.1.3)
