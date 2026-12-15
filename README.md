# TGEEK UI V1.2.28

原生 LuCI 极简主题，内嵌 TGEEK Panel r51 监控与应用中心。

## 下载与安装
- [在线安装／离线升级文档](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.2.28/TGEEK-UI-1.2.28-Install.md)
- [V1.2.28 发布分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28)
- [OpenWrt 25 APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28/release/v1.2.28/apk)
- [OpenWrt 24 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28/release/v1.2.28/ipk)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/workflows/tgeek-native-ui.yml?query=branch%3Adevelop%2Fv1.2.28-wireless-recovery)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.2.28 更新
- 统一 AP/AC 采集层增加独立有界重试，避免 OpenWrt 重启后 AP 管理接口短暂不可达造成负缓存。
- 只有结构有效的成功响应才更新 last-good 缓存；失败不会覆盖上次成功数据。
- 不修改 OpenWrt 网络功能、交换机物理端口识别和 PVE 拓扑；保留 V1.2.27 原包及回滚脚本。
- 继承 V1.2.27 的物理机/PVE 环境识别；真实 AP 型号与固件行为仍需实机验证。

[功能说明](native-ui/UI-FIX-1.2.28.md) · [上一版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.26)
