# TGEEK UI V1.0.6 Preview

当前开发测试版：V1.0.6。原生 LuCI 极简主题与一体化监控、应用中心；内嵌 TGEEK Panel r50，不再需要单独安装监控面板。

## 安装与下载

- **[V1.0.6 在线安装及迁移说明](TGEEK-UI-1.0.6-Install.md)**
- [V1.0.6 Preview 发布页](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.6-preview)
- [OpenWrt 25 APK 固定下载目录](release/v1.0.6/apk/)
- [OpenWrt 24 IPK 固定下载目录](release/v1.0.6/ipk/)
- [成功构建日志](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48727489216)

## V1.0.6 更新

修复终端设备零高度、补齐三个自研 APK 的发布者公钥验证安装。

拓扑画布随内容窗口宽高变化，侧栏收起/展开时自动适配；修复终端列表高度压缩。保留原生功能和 r50 采集规则。

## 功能
- 系统 → 硬件监控：CPU、内存、温度、磁盘及 PVE。
- 网络 → 网络拓扑、终端设备、物理端口、网络流量。
- 系统 → 应用中心：保留原生软件包管理和配套应用。部分第三方应用仅暂存，直接安装尚待完善。
- 原生 LuCI 配置功能保留，不覆盖原生系统文件。

已安装独立 Panel 的设备须先按文档备份和迁移，不能强制覆盖。构建已通过，实机兼容性仍待验证。

[源码](native-ui/) · [设计规范](design/TGEEK-UI-V1.0-SPEC.md) · [整合说明](native-ui/INTEGRATION.md)

## PVE 宿主采集

[原版 PVE Exporter 1.4.2 配对与安装](TGEEK-UI-PVE-Install.md)，复用原 Panel 的配对配置和采集接口。
