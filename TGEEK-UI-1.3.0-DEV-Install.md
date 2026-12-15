# TGEEK UI V1.3.0 开发版安装与回退（基于 V1.2.28）

> 本版本是开发验证包，不是正式稳定发布。它从 `release/v1.2.28` 建立，保留 V1.2.28 的 UI、Panel r50、无线恢复、交换机、PVE 和既有配置；新增的独立无线引擎默认关闭。未经实机验收，不建议在唯一生产路由器上启用新引擎。

## 版本边界

- 稳定基线：TGEEK UI V1.2.28。
- 开发版本：TGEEK UI V1.3.0。
- OpenWrt 24.10：IPK；OpenWrt 25.12：带签名的 APK。
- 新无线引擎仅替换远端 AP 无线采集路径；安装后默认保留旧采集路径。
- 不修改 OpenWrt 网络接口、防火墙、DNS、路由、桥接、VLAN、DHCP、流量卸载；不修改交换机 FDB/物理端口采集及 PVE 拓扑采集。
- H3C NX54 等型号仍须按具体硬件、固件和管理接口实测；解析器/模拟测试不等于全型号兼容认证。

## 1. 下载构建产物

打开 [V1.3.0 基线分支 Actions](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/workflows/tgeek-native-ui.yml?query=branch%3Adevelop%2Fv1.3.0-on-v1.2.28)，选择最新成功的 `TGEEK-UI-1.3.0-OpenWrt-24-IPK` 或 `TGEEK-UI-1.3.0-OpenWrt-25-APK` Artifact，下载并解压。对应产物包含主题包、应用包、`SHA256SUMS`、本安装文档、回滚脚本；APK 产物另含本次构建公钥 `tgeek-ui-preview.pem`。

不要使用旧分支 `develop/v1.3.0-wireless-engine` 的历史 Artifact。应使用新分支 `develop/v1.3.0-on-v1.2.28` 的同一次成功构建产物。

## 2. 安装前备份（必须）

通过可信 LAN SSH 登录 OpenWrt。备份目录含 AP、交换机和 PVE 连接配置，可能包含凭据，不要上传或公开：

```sh
umask 077
BACKUP="/root/tgeek-ui-v1.3.0-preupgrade-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in /etc/config/tgeek-panel /etc/config/tgeek-pve; do
  [ ! -f "$f" ] || cp -p "$f" "$BACKUP/etc/config/"
done
printf '%s\n' "$BACKUP" > /root/tgeek-ui-v1.3.0-backup-path
chmod 600 /root/tgeek-ui-v1.3.0-backup-path
echo "备份完成：$BACKUP"
```

确认备份目录存在、配置文件数量合理，再继续。不要先卸载 V1.2.28，也不要使用强制覆盖参数。

## 3. 上传并校验

创建目录：

```sh
mkdir -p /tmp/tgeek-ui-v1.3.0
chmod 700 /tmp/tgeek-ui-v1.3.0
```

将同一次 Actions Artifact 解压后的全部文件上传到该目录，然后执行：

```sh
cd /tmp/tgeek-ui-v1.3.0
sha256sum -c SHA256SUMS
```

校验必须全部显示 `OK`。校验失败立即停止，不安装。

## 4. 安装 OpenWrt 24.10（IPK）

```sh
cd /tmp/tgeek-ui-v1.3.0
opkg install ./luci-theme-tgeek_1.3.0-1_all.ipk ./luci-app-tgeek-ui_1.3.0-1_all.ipk
```

如提示依赖缺失，停止并先检查系统依赖；不要使用 `--force-depends` 或 `--force-overwrite`。

## 5. 安装 OpenWrt 25.12（APK）

确认公钥来自同一次可信 Actions Artifact，先导入该构建的公钥，再验证 APK 签名：

```sh
cd /tmp/tgeek-ui-v1.3.0
mkdir -p /etc/apk/keys
cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.3.0-preview.pem
chmod 644 /etc/apk/keys/tgeek-ui-v1.3.0-preview.pem
apk verify ./luci-theme-tgeek-1.3.0-r1.apk ./luci-app-tgeek-ui-1.3.0-r1.apk
apk add --no-network ./luci-theme-tgeek-1.3.0-r1.apk ./luci-app-tgeek-ui-1.3.0-r1.apk
```

如果签名验证或依赖求解失败，停止，不要使用 `--allow-untrusted`、`--force-broken-world` 等方式绕过。

## 6. 安装后检查

```sh
/usr/libexec/tgeek-wireless-engine-mode status
test ! -e /etc/tgeek-panel/wireless-engine-enabled && echo "新引擎默认关闭：正常"
```

预期模式为 `mode=legacy`。先确认首页、终端、无线 AP、交换机端口、PVE 硬件信息与拓扑均和 V1.2.28 一致。不要在首次升级后立即启用新无线引擎。

## 7. 可选：单独测试 V1.3.0 无线引擎

仅在完成备份、确认 AP/AC 地址和凭据正确，并安排维护窗口后执行：

```sh
/usr/libexec/tgeek-wireless-engine-mode enable
/usr/libexec/tgeek-wireless-engine-mode status
cat /var/run/tgeek-wireless/engine.json
```

若新引擎不可用、采集异常或拓扑表现异常，立即恢复旧采集：

```sh
/usr/libexec/tgeek-wireless-engine-mode disable
/usr/libexec/tgeek-wireless-engine-mode status
```

确认输出 `mode=legacy`。该操作不卸载 UI、不修改交换机或 PVE 配置。

## 8. 完整回退到 V1.2.28

把同一构建 Artifact 中的 `TGEEK-UI-1.3.0-Rollback.sh` 放在路由器可访问的位置（例如 `/tmp/tgeek-ui-v1.3.0/`），通过 LAN SSH 执行：

```sh
sh /tmp/tgeek-ui-v1.3.0/TGEEK-UI-1.3.0-Rollback.sh
```

脚本会：
1. 停止并禁用 V1.3.0 无线引擎，删除启用标记。
2. 从固定的 `release/v1.2.28` 下载 V1.2.28 IPK/APK 和 APK 公钥。
3. 校验固定 SHA256；OpenWrt 25 还会执行 APK 签名验证。
4. OpenWrt 24 使用 `opkg --force-downgrade`；OpenWrt 25 仅卸载两个 TGEEK UI 包，再安装校验通过的 V1.2.28 包。
5. 清理 V1.3.0 专属引擎文件，并恢复安装前备份的 TGEEK Panel、AP、交换机及 PVE 配置。
6. 保持 TGEEK 主题入口，不重启路由器、不修改网络、防火墙、VLAN、DHCP、交换机或 PVE 设置。

回退脚本不会删除备份和下载文件。如果脚本下载失败，可从 V1.2.28 固定发布目录手动下载对应系统包，仍须校验 SHA256 和 APK 签名后再回退。

## 9. 已知实机验证限制

- Linksys、ASUS、Xiaomi、Omada、H3C、Ruijie 目前有适配器/模拟数据测试；并不代表所有型号和固件均已验证。
- H3C NX54 尚无本地实机测试数据，不能承诺其无线客户端 API 已适配。
- TP-Link 当前明确覆盖 Omada Open API，不宣称覆盖所有独立 TP-Link AP。
- OpenWrt 单独重启、AP 单独重启、跨 AP 漫游、长时间运行和混合品牌拓扑仍需实机验证。
- 交换机物理端口与 PVE 拓扑保持 V1.2.28 原实现，不纳入新无线引擎的数据推断。

**重要：V1.3.0 构建成功不等于实机兼容认证。生产设备建议先保持 `mode=legacy`，待测试完成后再决定是否启用新引擎。**
