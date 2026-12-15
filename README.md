# TGEEK UI V1.3.0 独立无线引擎开发分支

本分支以已发布的 **TGEEK UI V1.2.28** 为开发基线，增加独立无线引擎。它是开发预览分支，不是正式稳定发布，不覆盖现有生产发布分支。

## 分支与回退边界

- V1.3.0 预览包分支：[release/v1.3.0](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0)（通过 CI 后自动写入 IPK/APK 与校验文件）
- 正式基线 / 完整 UI 回退目标：[release/v1.2.28](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28)
- 唯一后续开发分支：[develop/v1.3.0-wireless-engine-v1.2.28](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/develop/v1.3.0-wireless-engine-v1.2.28)
- 原开发分支 `develop/v1.3.0-wireless-engine` 仅保留作迁移来源，不再作为后续开发入口。
- V1.2.28 发布分支及其 IPK/APK、公钥、SHA256 不在本次修改范围内。

## 安装与回退

- [V1.3.0 开发预览安装说明](TGEEK-UI-1.3.0-DEV-Install.md)
- [完整回退到 V1.2.28 脚本](TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)
- [V1.2.28 正式安装包与校验信息](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28/release/v1.2.28)
- [独立无线引擎测试矩阵](native-ui/wireless-engine/TEST-MATRIX.md)
- [真实设备验证手册](native-ui/wireless-engine/HARDWARE-VALIDATION.md)

## V1.3.0 安全默认值

- 新无线引擎随开发预览包安装，但默认关闭；旧版 AP 采集仍为默认路径。
- 无线单独回退：`/usr/libexec/tgeek-wireless-engine-mode disable`。
- 完整 UI 回退：执行 V1.2.28 回退脚本。脚本先校验 V1.2.28 包 SHA256；OpenWrt 25 额外校验 APK 公钥摘要及签名。
- 不修改 OpenWrt 网络、防火墙、DHCP、路由、VLAN、交换机 FDB/物理端口或 PVE 采集。
- 自动化 fixture / CI 通过不等于硬件认证。H3C NX54、Linksys MX5300、ASUS、Xiaomi、Omada、Ruijie 及交换机端口定位仍需逐型号实机验证。

## 开发与构建

所有后续 V1.3.0 代码、CI 和预览构建均以 V1.2.28 基线开发分支为准。构建产物仅用于测试，不会自动发布到 `release/v1.2.28` 或覆盖正式安装包。
