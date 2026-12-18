# TGEEK UI V1.3.4 Preview 1

进入「软件下载 → 内置应用」，点击「检查更新」。该操作刷新当前软件源索引，不安装软件。发现新版后，对应行显示当前版本、目标版本和「更新」按钮。确认后执行单项预检及系统配置备份，服务可能短暂中断。检查结果有效 30 分钟。配置备份不包含容器数据和全部应用数据。

- 官方软件包、已配置订阅的 Nikki 和原版 MosDNS 按本机软件源检查。TGEEK 独立包和 DiskMan 按本版内置校验清单比对，不自动追踪未审核的 GitHub 新包。
- OAF 内核组件、脚本、自定义应用继续手动维护。没有候选版本不代表上游没有新版本。
- 保留原版 MosDNS。旧 TGEEK MosDNS 下载项替换为 [TGEEK DNS Engine Preview 3](https://github.com/yuanyunxing-crypto/tgeek-dns-engine/tree/release/v2.1.0-preview.3)（2.1.0-r4）。单独勾选安装，需预装 python3、bind-dig、luci-base、rpcd。安装不自动接管 DNS，不迁移旧补丁。已有生产事务时先核实状态。安装后若菜单未刷新，可在维护窗口重启 rpcd 并重新登录 LuCI。

## 1. 在线安装 / 升级（24 / 25 自动识别）

建议先在测试设备安装。通过可信 LAN 登录 OpenWrt root SSH，确认已安装原版 LuCI、应用依赖，检查 `df -h /tmp /overlay /root`。旧独立 TGEEK Panel 与 UI 冲突，请先完成迁移。以下命令下载至 /tmp、校验摘要、备份配置并安装。APK 使用本次发布的新公钥。只重启已启用的无线采集服务，无需重启路由器。

```sh
(
set -eu
umask 077
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.4-1_all.ipk; APP=luci-app-tgeek-ui_1.3.4-1_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.4-r1.apk; APP=luci-app-tgeek-ui-1.3.4-r1.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
BASE="https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.4-preview.1/release/v1.3.4-preview.1/$FORMAT"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.4.XXXXXX)"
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
if [ "$PM" = apk ]; then fetch tgeek-ui-v1.3.4.pem; fi
sha256sum -c SHA256SUMS
if [ -f /etc/apk/keys/tgeek-ui-v1.3.4.pem ] && [ "$PM" = apk ]; then
 cp -p /etc/apk/keys/tgeek-ui-v1.3.4.pem "$WORK/previous-key.pem"
fi
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.4-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -f "$WORK/previous-key.pem" ] || cp -p "$WORK/previous-key.pem" "$BACKUP/"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
 [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "备份：$BACKUP"
if [ "$PM" = apk ]; then
 mkdir -p /etc/apk/keys
 cp tgeek-ui-v1.3.4.pem /etc/apk/keys/
 chmod 644 /etc/apk/keys/tgeek-ui-v1.3.4.pem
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

按系统从 [24.10 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.4-preview.1/release/v1.3.4-preview.1/ipk) 或 [25.12 APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.4-preview.1/release/v1.3.4-preview.1/apk) 下载同目录两个包和 SHA256SUMS。APK 还需同目录 tgeek-ui-v1.3.4.pem。通过 SCP 上传到新建的 /tmp/tgeek-ui-offline，确保已安装依赖。若从 Release 下载，先将对应的 SHA256SUMS-IPK 或 SHA256SUMS-APK 改名为 SHA256SUMS。

```sh
(
set -eu
umask 077
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.4-1_all.ipk; APP=luci-app-tgeek-ui_1.3.4-1_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.4-r1.apk; APP=luci-app-tgeek-ui-1.3.4-r1.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
WORK=/tmp/tgeek-ui-offline
cd "$WORK"
sha256sum -c SHA256SUMS
if [ -f /etc/apk/keys/tgeek-ui-v1.3.4.pem ] && [ "$PM" = apk ]; then
 cp -p /etc/apk/keys/tgeek-ui-v1.3.4.pem "$WORK/previous-key.pem"
fi
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.4-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -f "$WORK/previous-key.pem" ] || cp -p "$WORK/previous-key.pem" "$BACKUP/"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
 [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "备份：$BACKUP"
if [ "$PM" = apk ]; then
 mkdir -p /etc/apk/keys
 cp tgeek-ui-v1.3.4.pem /etc/apk/keys/
 chmod 644 /etc/apk/keys/tgeek-ui-v1.3.4.pem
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

## 3. 现场验收（只读采集）

```sh
if command -v apk >/dev/null; then
 apk info -v | grep -E '^luci-(app-tgeek-ui|theme-tgeek)-'
else
 opkg list-installed | grep -E '^luci-(app-tgeek-ui|theme-tgeek) '
fi
/usr/libexec/tgeek-wireless-engine-mode status
```

确认两个包均为 1.3.4-r1（IPK 为 1.3.4-1）。刷新浏览器缓存，选择 TGEEK 主题。核对 WAN 卡片的 net1 · eth1 映射和互联网节点，检查双 WAN 分别折叠、交换机端口和相邻 AP 换行。已有 [PVE 配对](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.4-preview.1/TGEEK-UI-PVE-Install.md) 无需重做。无线引擎默认关闭，升级保留开关，mode=v1.3.0 是协议标识。

## 回退

使用 [V1.3.3 稳定版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.3) 对应系统包，先备份当前配置，校验旧包签名和摘要，再使用 apk add --allow-downgrades --no-network 或 opkg install --force-downgrade 对两个本地包降级。若配置不兼容，核对并恢复安装前备份。不要删除位置记忆或重置系统。

## H3C 家用 Mesh 预览入口

网络拓扑 → 无线终端识别 → 添加连接 → 品牌 H3C 新华三 → 家用 Magic / NX54 Mesh AP → Web 探测（预览）。填写私有管理 IP 和实际端口。此模式不保存账号密码，不认证客户端接口；独立无线引擎须已启用。商用 AC/AP 可选 SNMP 或 SSH；管理型交换机请使用原交换机配置。
