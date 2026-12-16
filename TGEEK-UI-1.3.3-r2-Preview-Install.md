# TGEEK UI V1.3.3 Preview 安装说明（r2）

仅供测试，基于 V1.3.2。拓扑按真实深度分层，同级基础设施同行，终端共享空闲列，满行后自动换行；H3C Magic NX54 仅提供只读 Web 探测，不代表 Mesh 或无线终端正式适配。请在 GitHub Actions 成功、预发布资产齐全后才执行。生产环境继续使用 V1.3.2。

## 在线安装 / 升级

可信 LAN SSH 执行；先确认 /tmp、overlay 空间及依赖。下载到 /tmp，校验摘要和 APK 签名，备份配置，不重启网络或整机。仅重启已启用的无线采集服务。

```sh
(
set -eu
umask 077
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.3-2_all.ipk; APP=luci-app-tgeek-ui_1.3.3-2_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.3-r2.apk; APP=luci-app-tgeek-ui-1.3.3-r2.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
BASE="https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.3-r2-preview/release/v1.3.3-r2-preview/$FORMAT"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.3.XXXXXX)"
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
if [ "$PM" = apk ]; then fetch tgeek-ui-v1.3.3.pem; fi
sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.3-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
 [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "备份：$BACKUP"
if [ "$PM" = apk ]; then
 mkdir -p /etc/apk/keys
 cp tgeek-ui-v1.3.3.pem /etc/apk/keys/
 chmod 644 /etc/apk/keys/tgeek-ui-v1.3.3.pem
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

## 回退

使用 [V1.3.2 稳定版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.2) 对应系统包，先备份当前配置，校验旧包签名和摘要，再使用 apk add --allow-downgrades --no-network 或 opkg install --force-downgrade 对两个本地包降级。若配置不兼容，核对并恢复安装前备份。不要删除位置记忆或重置系统。
