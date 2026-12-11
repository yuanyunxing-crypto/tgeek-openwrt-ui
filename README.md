# TGEEK UI V1.0.11 Preview

当前测试版：V1.0.11。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.11-Install.md)
- [V1.0.11 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.11-preview)
- [OpenWrt 25 APK](release/v1.0.11/apk/)
- [OpenWrt 24 IPK](release/v1.0.11/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48745193819)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.11 更新

- 系统子菜单新增独立 UI 品牌设置，顶部与浏览器 favicon 共用上传图片。
- 拓扑全宽适配，移除重复边框，超高时内部滚动。
- 精确匹配 OpenWrt 25.12.6 x86_64 / 6.12.112 / Docker 29.6.1 的 Firewall Fix V1.1.3 单选直接安装；24 仍暂存。
- 保留原有 PVE 采集、首页模块及原生功能。IPK/APK 构建通过，实机待验证。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.11.md)
