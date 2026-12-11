# TGEEK UI V1.0.9 Preview

当前测试版：V1.0.9。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.9-Install.md)
- [V1.0.9 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.9-preview)
- [OpenWrt 25 APK](release/v1.0.9/apk/)
- [OpenWrt 24 IPK](release/v1.0.9/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48740692731)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.9 更新

- 状态 → 系统总览：硬件、MosDNS、访问与应用监控。
- PVE 首次采集与周期刷新共用专用 RPC，保留原配置、宿主采集器与 Token 隐藏。
- 网络 → 物理端口与流量：合并物理网卡、实时与累计流量；取消重复菜单。
- IPK/APK 构建通过，浏览器实机待验证；MosDNS/Nikki/OAF 数据接口暂不可用问题尚未验证。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.9.md)
