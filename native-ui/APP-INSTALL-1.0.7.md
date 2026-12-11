# V1.0.7 应用中心

直接下载安装：Nikki 1.26.2、Nikki 设备分流 0.1.8、OAF（严格固件/目标/内核匹配）、TGEEK DDNS、Login、WAN Guard、DiskMan 0.2.11-r3（25.12 x86_64）、MosDNS 基础版。原版软件源不变。第三方 APK 单次 --allow-untrusted，固定 SHA256、HTTPS、原生依赖模拟仍保留；不改变全局验签。归档仅提取固定包名，不执行归档脚本。TGEEK MosDNS 配置补丁及 Firewall Fix 脚本仍暂存，不自动运行。已安装及部分安装包默认不强制覆盖。安装可能启动服务，需管理员确认。列宽统一。原始安装教程：

- [nikkinikki-org/OpenWrt-nikki](https://github.com/nikkinikki-org/OpenWrt-nikki)
- [destan19/OpenAppFilter](https://github.com/destan19/OpenAppFilter)
- [yuanyunxing-crypto/tgeek-ddns-openwrt](https://github.com/yuanyunxing-crypto/tgeek-ddns-openwrt)
- [yuanyunxing-crypto/luci-app-diskman](https://github.com/yuanyunxing-crypto/luci-app-diskman)
- [yuanyunxing-crypto/luci-app-tgeek-login](https://github.com/yuanyunxing-crypto/luci-app-tgeek-login)
- [yuanyunxing-crypto/TGEEK-WAN-Guard-V1.2.1](https://github.com/yuanyunxing-crypto/TGEEK-WAN-Guard-V1.2.1)
- [yuanyunxing-crypto/tgeek-nikki-device-routing](https://github.com/yuanyunxing-crypto/tgeek-nikki-device-routing)

实际下载地址及固定摘要见 [assets.tsv](packages/luci-app-tgeek-ui/root/usr/share/tgeek-ui/assets.tsv)。未实机验证；不保证不同 ABI 的 OAF 可安装。

## 固定版本下载与安装方法

| 应用 | 对应下载 | 原版教程 / 安装行为 |
|---|---|---|
| Nikki 1.26.2 | [Release](https://github.com/nikkinikki-org/OpenWrt-nikki/releases/tag/v1.26.2) | [原版教程](https://github.com/nikkinikki-org/OpenWrt-nikki#install--update)；自动提取 mihomo-meta、nikki、luci-app-nikki，中文语言包按需 |
| OAF | [25.12 v7.0.2](https://github.com/destan19/OpenAppFilter/releases/tag/v7.0.2) / [24.10 v6.1.7](https://github.com/destan19/OpenAppFilter/releases/tag/v6.1.7) | kmod-oaf、appfilter、luci-app-oaf；检查已安装 kernel 的完整 ABI |
| TGEEK DDNS | [v0.3.2-1](https://github.com/yuanyunxing-crypto/tgeek-ddns-openwrt/releases/tag/v0.3.2-1) | [安装说明](https://github.com/yuanyunxing-crypto/tgeek-ddns-openwrt/blob/main/TGEEK-DDNS-0.3.2-r4-Install.md)；保留依赖 |
| DiskMan | [v0.2.11-r3](https://github.com/yuanyunxing-crypto/luci-app-diskman/releases/tag/v0.2.11-r3) | [教程](https://github.com/yuanyunxing-crypto/luci-app-diskman#公钥是否必需)；目前只提供 25.12 x86_64 APK，24 不显示可安装 |
| TGEEK Login | [V1.2.9](https://github.com/yuanyunxing-crypto/luci-app-tgeek-login/releases/tag/V1.2.9) | [原仓库](https://github.com/yuanyunxing-crypto/luci-app-tgeek-login)；不重置已有配置 |
| WAN Guard | [v1.3.0](https://github.com/yuanyunxing-crypto/TGEEK-WAN-Guard-V1.2.1/releases/tag/v1.3.0) | [原仓库](https://github.com/yuanyunxing-crypto/TGEEK-WAN-Guard-V1.2.1)；按系统选 IPK/APK |
| Nikki 设备分流 | [release 目录](https://github.com/yuanyunxing-crypto/tgeek-nikki-device-routing/tree/main/release) | [安装教程](https://github.com/yuanyunxing-crypto/tgeek-nikki-device-routing#安装)；Nikki 未安装时加入依赖，25 使用无签名 APK |

在应用中心选中应用后确认安装，不再需要手工解包或导入各应用公钥。官方软件源单独通过原生软件包管理器安装；第三方 APK 的本次事务使用 --allow-untrusted（其依赖解析也在该事务中），仍要求所有本地发布文件的固定 SHA256 一致。不能将签名例外视为等价的发布者认证。不会改写系统软件源、网络配置或禁用全局签名检查。OAF ABI 不一致则拒绝安装。安装脚本可能启动服务，测试机先行。

## sbwml 原版 MosDNS

- [原版安装教程](https://github.com/sbwml/luci-app-mosdns#how-to-install-prebuilt-packages)
- [固定版本 v5.3.4-r15](https://github.com/sbwml/luci-app-mosdns/releases/tag/v5.3.4-r15)
- [24.10 x86_64 下载](https://github.com/sbwml/luci-app-mosdns/releases/download/v5.3.4-r15/x86_64-openwrt-24.10.tar.gz)
- [25.12 x86_64 下载](https://github.com/sbwml/luci-app-mosdns/releases/download/v5.3.4-r15/x86_64-openwrt-25.12.tar.gz)

应用中心采用原版发布包，不执行远程安装脚本，不关闭 HTTPS 证书校验。按系统及架构选包，下载到 /tmp 并核对固定摘要，再提取 mosdns、geo2txt、v2ray-geoip、v2ray-geosite、luci-app-mosdns（默认中文语言包）后调用原生管理器。25.12 第三方 APK 单次免签名，24.10 本地 IPK 正常安装。TGEEK MosDNS 配置补丁独立保留，不替代原版 MosDNS。

## V1.0.8 MosDNS 中文安装修复

已核对 sbwml 上游 v5/install.sh 和 latest Release，目前为 v5.3.4-r15。默认优先使用 https://gh-proxy.com/ 转发固定版本下载，失败回退直连；不使用 -k，保留 SHA256。MosDNS 中文包必须存在于归档，默认安装；完整基础组件已安装但缺中文包时仅补装中文包，不停止 DNS 服务或强制降级。其他应用不改变下载来源。上游发布版本变化后需同步固定摘要清单。

## V1.0.8 Nikki 官方订阅

上游参考：`wget -O - https://gh-proxy.com/https://github.com/nikkinikki-org/OpenWrt-nikki/raw/refs/heads/main/feed.sh | ash`。此命令只添加源，并不会安装软件。UI 内采用已审查的等效操作，不执行动态远程脚本，添加 Nikki 专用官方源及公钥后，24 使用 `opkg install nikki luci-app-nikki luci-i18n-nikki-zh-cn`，25 使用 `apk add nikki luci-app-nikki luci-i18n-nikki-zh-cn`。官方订阅保持签名验证，第三方固定本地包继续单次免签名。已有完整 Nikki 仅补中文包，不主动升级核心；若依赖不兼容则拒绝。订阅会保留以供后续原生软件包升级。
