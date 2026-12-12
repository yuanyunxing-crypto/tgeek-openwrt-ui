# TGEEK UI V1.1.3 Preview

当前测试版：V1.1.3。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.1.3-Install.md)
- [V1.1.3 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.1.3-preview)
- [OpenWrt 25 APK](release/v1.1.3/apk/)
- [OpenWrt 24 IPK](release/v1.1.3/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48964185382)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.1.3 更新

- TGEEK 主题原服务导航显示为「应用程序」，新增应用中心卡片入口；保留原生服务子菜单、路由和权限。
- 根据当前用户已授权的 LuCI 菜单识别服务、VPN、NAS、Docker/容器入口，按名称和菜单标识自动分类，未知类别归其他应用；支持应用搜索，不展示空分类。
- 原系统下「应用中心」改名为「软件下载」，原路径、内置应用、自定义应用、软件源和安装操作保留。
- 没有 LuCI 管理菜单的纯后台程序不会生成启动卡片；分类不代表运行状态，不新增软件包扫描或后台采集。
- 继承 V1.1.2 磁盘卡片、硬件监控、逻辑接口、拓扑及其他功能。自动测试、IPK/APK 构建及签名验证通过，实际导航和应用识别待实机验证。

[功能说明](native-ui/UI-FEATURE-1.1.3.md) · [上一版 V1.1.2](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.1.2)
