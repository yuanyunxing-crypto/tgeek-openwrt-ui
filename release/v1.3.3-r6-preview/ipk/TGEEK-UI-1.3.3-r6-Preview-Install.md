# TGEEK UI V1.3.3 Preview 安装说明（r6）

仅供测试，基于 V1.3.2。主层间距增至 68 像素，换行间距增至 42 像素。不同父节点的横线重叠时按 16 像素错层，相邻 WAN 与互联网卡片从侧边直连。相邻 AP 和 Docker 网络优先保留各自正下方的位置。容器、末端虚拟接口和末端隧道接口参与避让，优先向空闲侧排列，空间不足时换行。仅调整显示坐标和连线，沿用原有设备归属。H3C Magic NX54 仅提供只读 Web 探测，不代表 Mesh 或无线终端正式适配。请在 GitHub Actions 成功、预发布资产齐全后才执行。生产环境继续使用 V1.3.2。

## 在线安装 / 升级

可信 LAN SSH 执行；先确认 /tmp、overlay 空间及依赖。下载到 /tmp，校验摘要和 APK 签名，备份配置，不重启网络或整机。仅重启已启用的无线采集服务。

```sh
(
set -eu
umask 077
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.3-6_all.ipk; APP=luci-app-tgeek-ui_1.3.3-6_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.3-r6.apk; APP=luci-app-tgeek-ui-1.3.3-r6.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
BASE="https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.3-r6-preview/release/v1.3.3-r6-preview/$FORMAT"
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

## H3C 家用 Mesh 预览入口

网络拓扑 → 无线终端识别 → 添加连接 → 品牌 H3C 新华三 → 家用 Magic / NX54 Mesh AP → Web 探测（预览）。填写私有管理 IP 和实际端口。此模式不保存账号密码，不认证客户端接口；独立无线引擎须已启用。商用 AC/AP 可选 SNMP 或 SSH；管理型交换机请使用原交换机配置。
