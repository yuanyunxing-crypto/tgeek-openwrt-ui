# TGEEK UI V1.3.0 开发预览安装与回退

> **开发预览，不是稳定版。** 本分支以正式发布的 V1.2.28 为唯一开发基线。完成目标型号实机验证前，不建议在生产路由器启用新无线引擎。预览包单独存放在 `release/v1.3.0`，不会覆盖 `release/v1.2.28`。

## 1. 构建内容

- OpenWrt 24.10：IPK（主题 + UI）。
- OpenWrt 25.12：APK（主题 + UI，使用本次构建配套的预览公钥签名）。
- 内嵌 TGEEK Panel r50。
- 独立无线引擎、daemon、协议 Provider、拓扑桥接与模式切换工具。
- 新引擎安装后默认关闭，旧版 AP 采集仍为默认路径。

## 2. 下载位置

- [V1.3.0 预览发布分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0)
- [OpenWrt 24 IPK 与 SHA256](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0/ipk)
- [OpenWrt 25 APK、公钥与 SHA256](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0/apk)
- [V1.2.28 正式版及完整回退目标](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28)

## 3. 校验信息

构建完成后，本说明会由 CI 写入本次构建的实际 SHA256 和 APK 公钥 SHA256。下载同一预览发布分支中的文件，并先完成校验，再安装。不要混用不同构建批次的 APK、公钥或校验文件。

| 平台 | 文件 | SHA256 |
|---|---|---|
| OpenWrt 24 | luci-theme-tgeek_1.3.0-1_all.ipk | `33f28a24d86e28462f2d6f183173b44ec42ae69e98e2761088c7b63fce6f1f10` |
| OpenWrt 24 | luci-app-tgeek-ui_1.3.0-1_all.ipk | `a252ef8d02236dcd993deb2262cf66db486e93c2c88ee38cbaceea2e34e621f3` |
| OpenWrt 25 | luci-theme-tgeek-1.3.0-r1.apk | `63d508f784a76f9321457bbd3ef318894c21ef9c4795fefa538786768fa84712` |
| OpenWrt 25 | luci-app-tgeek-ui-1.3.0-r1.apk | `61555d198c3bcbdf4a21c1fb4f0e9738283bdc5d12e029e763fbd2b043abd64d` |
| OpenWrt 25 | tgeek-ui-preview.pem（预览签名公钥） | `e891a8dca1232caa5aade54aed5692779eab6ea78ce13c4f25d0d9747bed15f2` |

## 4. 安装前备份

在 OpenWrt 上通过 LAN SSH 执行：

```sh
umask 077
BACKUP="/root/tgeek-ui-pre-v1.3.0-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in /etc/config/tgeek-panel /etc/config/tgeek-pve /etc/config/luci; do
  [ ! -f "$f" ] || cp -p "$f" "$BACKUP/etc/config/"
done
echo "$BACKUP"
```

配置文件可能包含 AP 凭据和 PVE Token；备份仅保留在路由器本机，不要上传或粘贴到聊天。

## 5. OpenWrt 24.10 安装

下载本分支 `release/v1.3.0/ipk/` 中的两个 IPK 和 `SHA256SUMS`，在文件所在目录执行：

```sh
sha256sum -c SHA256SUMS
opkg install ./luci-theme-tgeek_1.3.0-1_all.ipk ./luci-app-tgeek-ui_1.3.0-1_all.ipk
```

## 6. OpenWrt 25.12 安装

下载本分支 `release/v1.3.0/apk/` 中的两个 APK、`tgeek-ui-preview.pem` 和 `SHA256SUMS`。必须使用与这批 APK 配套的公钥：

```sh
sha256sum -c SHA256SUMS
mkdir -p /etc/apk/keys
cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.3.0-preview.pem
chmod 644 /etc/apk/keys/tgeek-ui-v1.3.0-preview.pem
apk verify ./luci-theme-tgeek-1.3.0-r1.apk ./luci-app-tgeek-ui-1.3.0-r1.apk
apk add --no-network ./luci-theme-tgeek-1.3.0-r1.apk ./luci-app-tgeek-ui-1.3.0-r1.apk
```

## 7. 无线引擎默认状态

安装后先确认仍处于旧采集模式：

```sh
/usr/libexec/tgeek-wireless-engine-mode status
```

只有在测试设备、维护窗口和回退路径都准备好后，才考虑启用：

```sh
/usr/libexec/tgeek-wireless-engine-mode enable
```

立即恢复旧版 AP 采集：

```sh
/usr/libexec/tgeek-wireless-engine-mode disable
/usr/libexec/tgeek-wireless-engine-mode status
```

## 8. 完整回退到 V1.2.28

预览分支提供 [TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)。脚本固定下载 V1.2.28 正式 IPK/APK，校验 SHA256；OpenWrt 25 还校验 V1.2.28 公钥摘要与 APK 签名。它先关闭新引擎、备份当前配置，再降级 UI，不修改网络、防火墙、DHCP、路由、VLAN、交换机或 PVE 配置。

## 9. 验证限制

- CI/解析器 fixture 通过不等于硬件兼容认证。
- H3C NX54 尚无实机数据；Linksys MX5300、ASUS、Xiaomi、Omada、Ruijie 及交换机端口定位需逐型号/固件验证。
- TP-Link 当前仅覆盖 Omada API，不承诺独立家用 AP API。
- 未完成 AP-only reboot、OpenWrt-only reboot、跨 AP 漫游、交换机物理端口定位和 PVE 隔离验证前，不发布稳定版。
