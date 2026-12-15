# TGEEK UI V1.2.28

原生 LuCI 极简主题，内嵌 TGEEK Panel r50 监控与应用中心。

## 下载与安装
- [在线安装／离线升级文档](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.2.28/TGEEK-UI-1.2.28-Install.md)
- [V1.2.28 发布分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28)
- [OpenWrt 25 APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28/release/v1.2.28/apk)
- [OpenWrt 24 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28/release/v1.2.28/ipk)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/workflows/tgeek-native-ui.yml?query=branch%3Adevelop%2Fv1.2.28-wireless-recovery)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.2.28 更新
- 仅保存最近有效无线关联历史；失败不刷新历史证据时间，历史数据不代表当前在线。
- 仅保存最近有效无线关联历史；失败不刷新历史证据时间，历史数据不代表当前在线。
- 不修改 OpenWrt 网络功能、交换机物理端口识别和 PVE 拓扑；保留 V1.2.27 原包及回滚脚本。
- 继承 V1.2.27 的物理机/PVE 环境识别；真实 AP 型号与固件行为仍需实机验证。

[功能说明](native-ui/UI-FIX-1.2.28.md) · [上一版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.26)


## V1.3.0 独立无线引擎开发（非正式发布）

- [V1.3.0-on-V1.2.28 开发分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/develop/v1.3.0-on-v1.2.28)
- [V1.3.0 安装与回退说明](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/develop/v1.3.0-on-v1.2.28/TGEEK-UI-1.3.0-DEV-Install.md)
- 开发分支以 V1.2.28 为唯一稳定底座；V1.3.0 无线引擎默认关闭，完整回退目标为 V1.2.28。
- 仅 Actions 构建产物用于测试，不自动发布到正式 release 分支。
