# TGEEK UI V1.3.0 正式版

TGEEK UI V1.3.0 基于正式版 V1.2.28，增加独立无线引擎、统一设备标准化与品牌 Provider。正式版本面向 OpenWrt 24.10.x（IPK）与 25.12.x（APK）。

## 下载与安装

- **最新正式版**：[TGEEK UI V1.3.0 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.0)
- **完整安装、升级、离线部署与回退说明**：[TGEEK-UI-1.3.0-Install.md](TGEEK-UI-1.3.0-Install.md)
- OpenWrt 24.10.x：[IPK 安装包、SHA256 校验文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0/ipk)
- OpenWrt 25.12.x：[APK 安装包、签名公钥、SHA256 校验文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0/apk)
- [V1.3.0 → V1.2.28 回退脚本](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)
- [V1.2.28 回退包（保存在 V1.3.0 分支）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.2.28)
- [PVE 配对说明](TGEEK-UI-PVE-Install.md)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)

## V1.3.0 验证范围

- Tgeek 与 JaminHome 两台 OpenWrt 设备已实际启用独立无线引擎，状态为 `mode=v1.3.0`。
- GitHub Actions 已完成 IPK/APK 构建、校验与正式发布。
- H3C NX54 暂无可用实机数据；其他品牌 AP、交换机与固件仍按具体型号记录验证状态，不作未经测试的兼容性承诺。
- 新安装默认关闭独立无线引擎；升级不会擅自改变设备已有的引擎开关状态。
- 不修改原版 OpenWrt 网络、防火墙、DHCP、路由、VLAN、交换机 FDB/物理端口或 PVE 配置。

## 分支与文档管理

- 正式发布分支：[release/v1.3.0](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0)
- 当前主开发分支：[develop/v1.3.0-wireless-engine-v1.2.28](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/develop/v1.3.0-wireless-engine-v1.2.28)
- 历史安装文档保留 V1.2.20 及之后的正式版本；V1.2.20 之前的旧安装文档已从主分支、正式发布分支及当前主开发分支清理。
