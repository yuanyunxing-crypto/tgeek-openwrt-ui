# TGEEK UI V1.3.4-r4 测试包

从本分支的 GitHub Actions 成功运行中下载对应系统的 Artifact，解压后按下方离线安装。请勿混用 r3 软件包或公钥。

## TGEEK MosDNS Rules

打开「软件下载 → 内置应用 → 网络与安全」，单独勾选 TGEEK MosDNS Rules 并确认安装。原版 MosDNS 继续独立安装。新安装不会自动应用规则，安装后打开「服务 → TGEEK MosDNS Rules」配置。

后续点击「检查更新」，有更新时核对当前版本及目标版本，点击该行「更新」。程序只跟踪 [官方仓库](https://github.com/yuanyunxing-crypto/tgeek-mosdns-rules) 的最新正式发行，需直连 GitHub API 及发布文件。仅支持 x86/64 的 24.10.x 和 25.12.x。安装时从现有源补齐依赖。下载包按同一发行的 SHA256SUMS 核验，第三方 APK 使用单次本地免签，仅在信任发布者时确认。操作前备份规则和配置。旧 TGEEK MosDNS 不会自动卸载或迁移，不要同时接管 DNS。

## 离线安装

将对应系统压缩包内的文件上传到新建的 /tmp/tgeek-ui-offline，使用 root SSH 执行下方命令。

```sh
(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.4-4_all.ipk; APP=luci-app-tgeek-ui_1.3.4-4_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.4-r4.apk; APP=luci-app-tgeek-ui-1.3.4-r4.apk;;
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
[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ] || {
 echo "TGEEK 主题未正确安装，保持原主题"; exit 1
}
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci
echo "当前主题：$(uci get luci.main.mediaurlbase)"
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then
 /etc/init.d/tgeek-wireless-engine restart
fi
/usr/libexec/tgeek-wireless-engine-mode status
echo "安装完成，文件保留：$WORK"
)
```

