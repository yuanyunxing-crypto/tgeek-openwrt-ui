# TGEEK UI V1.0.8 Preview

当前测试版：V1.0.8。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.8-Install.md)
- [V1.0.8 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.8-preview)
- [OpenWrt 25 APK](release/v1.0.8/apk/)
- [OpenWrt 24 IPK](release/v1.0.8/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48738019848)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.8 综合修复

- PVE 手动配对及配对码，保存后不返回 Token；修正原 Exporter host 字段及宿主物理网卡更新。
- 硬件首页、字体统一、重复分类按钮隐藏；保留原版 LuCI 功能。
- Nikki 官方订阅与中文包、MosDNS 中文包修复及代理下载。
- 保留第三方本地 APK 单次免签名、官方软件源验签、OAF ABI 检查。
- 已构建 IPK/APK，实际路由器与 PVE 数据采集仍待测试。TGEEK MosDNS 配置补丁、Firewall Fix 仍暂存。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.8.md)
