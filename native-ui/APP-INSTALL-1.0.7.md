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
