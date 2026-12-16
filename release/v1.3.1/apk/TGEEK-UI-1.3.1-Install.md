# TGEEK UI V1.3.1 正式版安装说明（r5）

正式发布基于 r4 已验证源码，仅调整发布元数据和安装文档，不改变拓扑算法。公司 PVE/Linksys 与家里物理机/ASUS 当前显示正常；家里三台离线设备待上线验证，其他品牌未全部实测。引擎模式 mode=v1.3.0 是兼容协议标识，不代表包版本。

## 1. 在线安装 / 升级（24 / 25 自动识别）

通过可信 LAN SSH 执行整段。先备份配置，下载到 /tmp，验证摘要及 APK 签名，不更新软件源，不重启网络或整机。已启用引擎时，仅重启 TGEEK 无线采集服务以加载新解析器。

```sh
(
set -eu
umask 077
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.1-5_all.ipk; APP=luci-app-tgeek-ui_1.3.1-5_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.1-r5.apk; APP=luci-app-tgeek-ui-1.3.1-r5.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
BASE="https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.1/release/v1.3.1/$FORMAT"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.1.XXXXXX)"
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
if [ "$PM" = apk ]; then fetch tgeek-ui-v1.3.1.pem; fi
sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.1-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
 [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "备份：$BACKUP"
if [ "$PM" = apk ]; then
 mkdir -p /etc/apk/keys
 cp tgeek-ui-v1.3.1.pem /etc/apk/keys/
 chmod 644 /etc/apk/keys/tgeek-ui-v1.3.1.pem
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

从 [正式发布分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.1/release/v1.3.1) 下载对应目录的两份安装包、SHA256SUMS（APK 另需同批公钥），上传至路由器独立 /tmp 目录。执行上述脚本时将 BASE、WORK、fetch 函数及 fetch 调用替换为 cd 到上传目录，保留校验、备份、安装和服务重启步骤。使用本次发布对应公钥，不忽略签名。

## 3. 现场验收（只读采集）

```sh
apk list --installed | grep -E 'luci-(app-tgeek-ui|theme-tgeek)'
/usr/libexec/tgeek-wireless-engine-mode status
/etc/init.d/tgeek-wireless-engine status
cat /var/run/tgeek-wireless/engine.json
cat /var/run/tgeek-wireless/evidence.json
lua /usr/share/tgeek-wireless-engine/diagnose-asus.lua f8:d5:54:fe:79:f9
```

OpenWrt 24 使用 opkg list-installed 替代 apk list。诊断会额外登录 AP 读取客户端表，不修改 AP 配置；避免频繁重复执行。检查 wired_mac 是否不再作为无线投影、NAS/摄像头/交换机是否恢复物理路径、烘干机是否仍有多个 AP 候选。不要上传配置文件、账号、密码或 Token。

## 4. 回退

仅切换旧采集：/usr/libexec/tgeek-wireless-engine-mode disable

完整回退可使用 [V1.3.0 正式版安装文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0)，先下载并校验旧包、备份当前配置、停止无线服务，再使用原生包管理器降级（IPK 使用 --force-downgrade；APK 如不允许直接降级，移除两个 TGEEK UI 包后本地安装已验证旧包，恢复备份及原引擎模式）。不要删除其他包、网络配置或整个公钥目录。也保留原 [V1.2.28 完整回退脚本](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)。

## 5. 验证范围

新增 Linksys 节点实时无线查询、ASUS Mesh 转发清单去重、当前有线/冲突证据交回 LAN 拓扑及旧无线历史撤销。保留 r3 的 PVE、交换机与 AP 上联机制。公司及家里当前在线设备显示经用户确认正常；仍需观察三台离线设备恢复、长期运行和其他品牌兼容性。旧安装残留自动清理尚未完成；不宣称全部品牌实机已验证。
