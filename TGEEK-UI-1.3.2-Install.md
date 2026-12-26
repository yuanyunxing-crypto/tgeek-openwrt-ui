# TGEEK UI V1.3.2 正式版安装说明（r1）

基于 V1.3.1 正式版，新增持久化终端定位记忆。无新有效定位证据时保留上次位置，租约过期且无在线证据的普通终端从拓扑移除，但保留后台记忆。引擎 mode=v1.3.0 为兼容协议标识。

## 1. 在线安装 / 升级（24 / 25 自动识别）

通过可信 LAN SSH 执行整段。要求原版 LuCI 已安装、依赖已满足、/tmp 与 overlay 有足够空间。先用 df -h 检查；旧独立 Panel 与 UI 不共存。下载到 /tmp，校验后先备份配置，验证摘要及 APK 签名，不更新软件源，不重启网络或整机。已启用引擎时，仅重启 TGEEK 无线采集服务以加载新解析器。

```sh
(
set -eu
umask 077
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.2-1_all.ipk; APP=luci-app-tgeek-ui_1.3.2-1_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.2-r1.apk; APP=luci-app-tgeek-ui-1.3.2-r1.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
BASE="https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.2/release/v1.3.2/$FORMAT"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.2.XXXXXX)"
cd "$WORK"
fetch() {
 if command -v curl >/dev/null 2>&1; then
  curl -fLsS --connect-timeout 15 --max-time 180 -o "$1" "$BASE/$1"
 else
  wget -T 180 -O "$1" "$BASE/$1"
 fi
}
fetch "$THEME"
fetch "$APP"
fetch SHA256SUMS
if [ "$PM" = apk ]; then fetch tgeek-ui-v1.3.2.pem; fi
sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.2-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
 [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "备份：$BACKUP"
if [ "$PM" = apk ]; then
 mkdir -p /etc/apk/keys
 cp tgeek-ui-v1.3.2.pem /etc/apk/keys/
 chmod 644 /etc/apk/keys/tgeek-ui-v1.3.2.pem
 apk verify "./$THEME" "./$APP"
 apk add --no-network "./$THEME" "./$APP"
else
 opkg install "./$THEME" "./$APP"
fi
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then
 /etc/init.d/tgeek-wireless-engine restart
fi
/usr/libexec/tgeek-wireless-engine-mode status
echo "安装完成，文件保留：$WORK"
)
```

## 2. 离线安装

在电脑下载对应系统的完整文件，再使用 SCP/SFTP 上传到 OpenWrt 的独立目录 `/tmp/tgeek-ui-offline`。两个系统的包不要混用。以下为本地安装，不会自动下载缺少的依赖；首次安装必须预先准备与固件版本、架构一致的依赖包。

| 系统 | 下载目录 | 必需文件 |
|---|---|---|
| 24.10.x | [IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.2/release/v1.3.2/ipk) | 两个 IPK、SHA256SUMS |
| 25.12.x | [APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.2/release/v1.3.2/apk) | 两个 APK、SHA256SUMS、tgeek-ui-v1.3.2.pem |

在 OpenWrt root SSH 执行：

```sh
(
set -eu
umask 077
. /etc/openwrt_release
cd /tmp/tgeek-ui-offline
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; THEME=luci-theme-tgeek_1.3.2-1_all.ipk; APP=luci-app-tgeek-ui_1.3.2-1_all.ipk;;
 25.12.*) PM=apk; THEME=luci-theme-tgeek-1.3.2-r1.apk; APP=luci-app-tgeek-ui-1.3.2-r1.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
sha256sum -c SHA256SUMS
for dep in luci-base luci-theme-bootstrap luci-app-package-manager uclient-fetch ca-bundle jsonfilter flock coreutils-stat rpcd-mod-file ip-full coreutils-timeout smartmontools lua luci-lib-jsonc curl python3; do
 if [ "$PM" = apk ]; then
  apk info -e "$dep" >/dev/null 2>&1 || { echo "缺少依赖：$dep，请先离线补齐"; exit 1; }
 else
  opkg status "$dep" | grep -q '^Status: .* installed"$(mktemp -d /root/tgeek-ui-v1.3.2-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
 [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "备份：$BACKUP"
if [ "$PM" = apk ]; then
 mkdir -p /etc/apk/keys
 cp tgeek-ui-v1.3.2.pem /etc/apk/keys/
 chmod 644 /etc/apk/keys/tgeek-ui-v1.3.2.pem
 apk verify "./$THEME" "./$APP"
 apk add --no-network "./$THEME" "./$APP"
else
 opkg install "./$THEME" "./$APP"
fi
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then
 /etc/init.d/tgeek-wireless-engine restart
fi
/usr/libexec/tgeek-wireless-engine-mode status
)
```

IPK 离线模式要求路由器已经安装所需依赖；以下脚本在缺依赖时会停止，而不是尝试在线下载。不要使用强制忽略依赖或签名选项。首次在线安装缺依赖时，按原版固件软件源补齐后再执行；第三方 Panel 与 UI 包冲突时先备份并按迁移方案处理，不强制覆盖。安装后在 LuCI「系统 → 系统 → 语言和界面」选择 TGEEK 主题（若已有则保持）。

## PVE 宿主对接

物理机不需要安装 Exporter。PVE 虚拟机用户参考 [PVE 完整配对说明](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.2/TGEEK-UI-PVE-Install.md)，已有正常配对无需重复安装。

## 3. 现场验收（只读采集）

```sh
apk list --installed | grep -E 'luci-(app-tgeek-ui|theme-tgeek)'
/usr/libexec/tgeek-wireless-engine-mode status
/etc/init.d/tgeek-wireless-engine status
cat /var/run/tgeek-wireless/engine.json
cat /var/run/tgeek-wireless/evidence.json
ls -l /etc/tgeek-panel/location-memory.json

```

OpenWrt 24 使用 opkg list-installed 替代 apk list。新安装默认不启用独立无线引擎；需要时在 SSH 执行 /usr/libexec/tgeek-wireless-engine-mode enable。升级保留原开关。检查 wired_mac 是否不再作为无线投影、NAS/摄像头/交换机是否恢复物理路径、烘干机是否仍有多个 AP 候选。不要上传配置文件、账号、密码或 Token。

## 4. 回退

仅切换旧采集：/usr/libexec/tgeek-wireless-engine-mode disable

完整回退优先使用 [V1.3.1 正式版安装文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.1/release/v1.3.1)，先下载并校验旧包、备份当前配置、停止无线服务，再使用原生包管理器降级（IPK 使用 --force-downgrade；APK 如不允许直接降级，移除两个 TGEEK UI 包后本地安装已验证旧包，恢复备份及原引擎模式）。不要删除其他包、网络配置或整个公钥目录。也保留原 [V1.2.28 完整回退脚本](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)。

## 5. 定位记忆与现场验收

新增 /etc/tgeek-panel/location-memory.json，按 MAC 保存最后有效位置，不按时间过期，容量最多512条，拓扑仍受原有安全容量限制。位置变化或定期检查点写盘。重新上线优先采用新有效定位，否则恢复历史位置；离线且租约过期的普通终端隐藏，静态绑定例外。保持原有实时在线判断，不增加 Ping 或 AP 登录频率。升级前备份包含该文件的 /etc/tgeek-panel。保留 V1.3.1 的 PVE、交换机、Linksys、ASUS 分类逻辑。专项自动化回归已通过，V1.3.2 实机尚待验证。
 || { echo "缺少依赖：$dep，请先离线补齐"; exit 1; }
 fi
done
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.2-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
 [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "备份：$BACKUP"
if [ "$PM" = apk ]; then
 mkdir -p /etc/apk/keys
 cp tgeek-ui-v1.3.2.pem /etc/apk/keys/
 chmod 644 /etc/apk/keys/tgeek-ui-v1.3.2.pem
 apk verify "./$THEME" "./$APP"
 apk add --no-network "./$THEME" "./$APP"
else
 opkg install "./$THEME" "./$APP"
fi
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then
 /etc/init.d/tgeek-wireless-engine restart
fi
/usr/libexec/tgeek-wireless-engine-mode status
)
```

IPK 离线模式要求路由器已经安装所需依赖；以下脚本在缺依赖时会停止，而不是尝试在线下载。不要使用强制忽略依赖或签名选项。首次在线安装缺依赖时，按原版固件软件源补齐后再执行；第三方 Panel 与 UI 包冲突时先备份并按迁移方案处理，不强制覆盖。安装后在 LuCI「系统 → 系统 → 语言和界面」选择 TGEEK 主题（若已有则保持）。

## PVE 宿主对接

物理机不需要安装 Exporter。PVE 虚拟机用户参考 [PVE 完整配对说明](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.2/TGEEK-UI-PVE-Install.md)，已有正常配对无需重复安装。

## 3. 现场验收（只读采集）

```sh
apk list --installed | grep -E 'luci-(app-tgeek-ui|theme-tgeek)'
/usr/libexec/tgeek-wireless-engine-mode status
/etc/init.d/tgeek-wireless-engine status
cat /var/run/tgeek-wireless/engine.json
cat /var/run/tgeek-wireless/evidence.json
ls -l /etc/tgeek-panel/location-memory.json

```

OpenWrt 24 使用 opkg list-installed 替代 apk list。新安装默认不启用独立无线引擎；需要时在 SSH 执行 /usr/libexec/tgeek-wireless-engine-mode enable。升级保留原开关。检查 wired_mac 是否不再作为无线投影、NAS/摄像头/交换机是否恢复物理路径、烘干机是否仍有多个 AP 候选。不要上传配置文件、账号、密码或 Token。

## 4. 回退

仅切换旧采集：/usr/libexec/tgeek-wireless-engine-mode disable

完整回退优先使用 [V1.3.1 正式版安装文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.1/release/v1.3.1)，先下载并校验旧包、备份当前配置、停止无线服务，再使用原生包管理器降级（IPK 使用 --force-downgrade；APK 如不允许直接降级，移除两个 TGEEK UI 包后本地安装已验证旧包，恢复备份及原引擎模式）。不要删除其他包、网络配置或整个公钥目录。也保留原 [V1.2.28 完整回退脚本](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)。

## 5. 定位记忆与现场验收

新增 /etc/tgeek-panel/location-memory.json，按 MAC 保存最后有效位置，不按时间过期，容量最多512条，拓扑仍受原有安全容量限制。位置变化或定期检查点写盘。重新上线优先采用新有效定位，否则恢复历史位置；离线且租约过期的普通终端隐藏，静态绑定例外。保持原有实时在线判断，不增加 Ping 或 AP 登录频率。升级前备份包含该文件的 /etc/tgeek-panel。保留 V1.3.1 的 PVE、交换机、Linksys、ASUS 分类逻辑。专项自动化回归已通过，V1.3.2 实机尚待验证。


启用主题
```sh
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
```
