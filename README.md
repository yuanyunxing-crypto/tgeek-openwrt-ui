# TGEEK UI V1.2.28

原生 LuCI 极简主题，内嵌 TGEEK Panel r51 监控与应用中心。

## 下载与安装
- [在线安装／离线升级文档](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.2.28/TGEEK-UI-1.2.28-Install.md)
- [V1.2.28 发布分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.27)
- [OpenWrt 25 APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.27/release/v1.2.27/apk)
- [OpenWrt 24 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.27/release/v1.2.27/ipk)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/workflows/tgeek-native-ui.yml?query=branch%3Adevelop%2Fv1.2.28-wireless-recovery)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.2.27 更新
- 修复 OpenWrt 裸机与 PVE/KVM 虚拟机候选的环境识别。
- 物理机不再出现 PVE 宿主配对入口，保留本机硬件、SATA/NVMe/USB 磁盘采集。
- PVE CPU=host 仍按 QEMU/KVM 证据识别，配对身份校验保持启用。
- 构建与自动测试通过后发布；实体机硬盘温度及 USB SMART 透传仍需实机验证。

[功能说明](native-ui/UI-FIX-1.2.27.md) · [上一版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.26)
