# TGEEK UI V1.3.0 正式发布

TGEEK UI V1.3.0 基于正式版 V1.2.28，增加独立无线引擎、统一设备标准化和品牌 Provider。正式版本面向 OpenWrt 24.10.x（IPK）与 25.12.x（APK）。

## 发布与分支

- 正式发布：[V1.3.0 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.0)
- 正式安装包与校验：[release/v1.3.0](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0)
- 安装、升级、离线部署与回退：[TGEEK-UI-1.3.0-Install.md](TGEEK-UI-1.3.0-Install.md)
- 完整回退目标：[V1.2.28 正式版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28)
- 唯一后续开发分支：[develop/v1.3.0-wireless-engine-v1.2.28](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/develop/v1.3.0-wireless-engine-v1.2.28)

## 实机验证状态

- Tgeek 与 JaminHome 两台 OpenWrt 设备均已实际启用独立无线引擎，命令返回 `mode=v1.3.0`。
- CI 自动化回归覆盖无线引擎模块、拓扑桥接、Provider 解析、终端关联与原有 UI 行为。
- H3C NX54 目前没有可用实机数据；其他品牌 AP、交换机和固件仍按具体型号记录验证状态，不作未经测试的兼容性承诺。

## 安全与回退边界

- 新安装默认关闭独立无线引擎；升级不会擅自改变已有的引擎启用状态。
- 无线单独回退：`/usr/libexec/tgeek-wireless-engine-mode disable`。
- 完整 UI 回退：使用安装文档内固定的 V1.2.28 回退脚本。
- 不修改原版 OpenWrt 网络、防火墙、DHCP、路由、VLAN、交换机 FDB/物理端口或 PVE 配置。

## 构建与发布

正式构建由 GitHub Actions 生成 OpenWrt 24 IPK 与 OpenWrt 25 APK，自动计算 SHA256，校验 APK 签名，并更新版本发布分支和 GitHub Release。