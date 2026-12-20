# TGEEK UI V1.3.4-r5 正式版

[正式版手册](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.4-r5/TGEEK-UI-1.3.4-Install.md) · [代理加速安装](#代理加速安装) · [在线安装](#1-在线安装--升级24--25-自动识别) · [离线安装](#2-离线安装) · [应用主题](#单独启用主题) · [启用无线引擎](#3-启用独立无线引擎)

本页命令使用正式版包。测试包与正式版包请勿混用，尤其是 APK 公钥。从 r4 升级请安装主题和应用两个包。首次使用请从第 1 节或第 2 节任选一种方式，安装成功后刷新 LuCI，再保存 AP 连接并执行第 3 节。

需要识别无线终端？保存 AP 连接后，请按[第 3 节启用独立无线引擎](#3-启用独立无线引擎)。

**已经装好应用和主题包？** 只需执行下方“单独启用主题”。首次安装或升级请选第 1 节或第 2 节，两个安装脚本都会在安装成功后启用 TGEEK。单独安装软件包只会注册主题。

## 单独启用主题

在 LuCI「系统 → 系统 → 语言和界面」中将「主题」设为 TGEEK，点击「保存并应用」。也可在 OpenWrt SSH 执行以下命令，任选一种方式即可。

```sh
(
set -eu
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
echo "切换前主题：$(uci -q get luci.main.mediaurlbase || echo 默认)"
[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ] || {
 echo "TGEEK 主题未正确安装，保持原主题"; exit 1
}
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci
echo "当前主题：$(uci get luci.main.mediaurlbase)"
)
```

刷新 LuCI。Mac 上使用 ⌘ + Shift + R，Windows 使用 Ctrl + F5。若只看到旧界面，重新登录 LuCI。无需重启路由器。

**NX54 只读采集预览。** 本版将子节点与无线终端关联到拓扑快照，按有效 DHCP 租约补齐空 IP。尚不支持在 TGEEK 中填写管理密码自动登录。若 OpenWrt 请求返回 302 跳转登录页，本版无法开始采集，建议等待认证适配后再升级。浏览器登录状态不会自动传给 OpenWrt。

## TGEEK MosDNS Rules

打开「软件下载 → 内置应用 → 网络与安全」，单独勾选 TGEEK MosDNS Rules 并确认安装。原版 MosDNS 继续独立安装。新安装不会自动应用规则，安装后打开「服务 → TGEEK MosDNS Rules」配置。

有管理权限时，进入「软件下载」会在空闲时自动检查更新。也可点击单个应用的「检查更新」。版本栏显示可用版本、内置清单版本或失败原因。GitHub Release 默认直连，可勾选直连失败后使用 gh-proxy.com，再手动检查。GitHub API 仍需直连。更新成功后自动刷新版本。该操作刷新当前软件源索引，不安装软件。发现新版后，对应行显示当前版本、目标版本和「更新」按钮。确认后执行单项预检及系统配置备份，服务可能短暂中断。检查结果有效 30 分钟。配置备份不包含容器数据和全部应用数据。

- 官方软件包、已配置订阅的 Nikki 和原版 MosDNS 按本机软件源检查。除 TGEEK MosDNS Rules 外，TGEEK 独立包和 DiskMan 按本版内置校验清单比对，不自动追踪未审核的 GitHub 新包。
- OAF 内核组件、脚本、自定义应用继续手动维护。没有候选版本不代表上游没有新版本。
- 保留原版 MosDNS。另外保留独立的 [TGEEK DNS Engine Preview 3](https://github.com/yuanyunxing-crypto/tgeek-dns-engine/tree/release/v2.1.0-preview.3)（2.1.0-r4）。单独勾选安装，需预装 python3、bind-dig、luci-base、rpcd。安装不自动接管 DNS，不迁移旧补丁。已有生产事务时先核实状态。安装后若菜单未刷新，可在维护窗口重启 rpcd 并重新登录 LuCI。

## 1. 在线安装 / 升级（24 / 25 自动识别）

默认从 GitHub Release 直连下载，使用下方固定的 SHA256 校验安装包和 APK 公钥，无需访问 raw.githubusercontent.com。直连失败可直接跳转到[代理加速安装](#代理加速安装)。

建议先在测试设备安装。通过可信 LAN 登录 OpenWrt root SSH，确认已安装原版 LuCI、应用依赖，检查 `df -h /tmp /overlay /root`。旧独立 TGEEK Panel 与 UI 冲突，请先完成迁移。以下命令下载至 /tmp、校验摘要、备份配置并安装。APK 使用本次发布的新公钥。只重启已启用的无线采集服务，无需重启路由器。

```sh
(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.4-5_all.ipk; APP=luci-app-tgeek-ui_1.3.4-5_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.4-r5.apk; APP=luci-app-tgeek-ui-1.3.4-r5.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
BASE="https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.4-r5"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.4.XXXXXX)"
cd "$WORK"
fetch() {
 if command -v curl >/dev/null 2>&1; then
  curl -fLsS --retry 2 --proto "=https" --proto-redir "=https" --connect-timeout 15 --max-time 180 -o "$1" "$BASE/$1"
 else
  wget -T 180 -O "$1" "$BASE/$1"
 fi
}
fetch "$THEME"
fetch "$APP"
if [ "$PM" = apk ]; then
 fetch tgeek-ui-v1.3.4.pem
 cat > SHA256SUMS <<'APK_SUMS'
26cf1fbb7e2a6c385bb2f8ad13f77589cd20fc88d05fd46bf4670d3cf43beb87  luci-app-tgeek-ui-1.3.4-r5.apk
e2e4dfc7c19f56ff088028364129e47d90067eb405d7cd1dc75c8083d77bf7f5  luci-theme-tgeek-1.3.4-r5.apk
4934a485175dbb7e1348448d566e52ce8f8d9130beb8561830bd21a0e12e2564  tgeek-ui-v1.3.4.pem
APK_SUMS
else
 cat > SHA256SUMS <<'IPK_SUMS'
aa67ee867f6e4dd52b5270075274025c96969e7a2343e5afcdba5cf2722c79ab  luci-app-tgeek-ui_1.3.4-5_all.ipk
6b4fd8d5234bdf8745661049bc7211d52786af3e6e9a712385ae84ceabfdab82  luci-theme-tgeek_1.3.4-5_all.ipk
IPK_SUMS
fi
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

## 代理加速安装

当 GitHub 直连超时或 raw.githubusercontent.com 解析失败时，使用本节替代第 1 节。无需重复执行其他安装方式。请先满足第 1 节的依赖及空间要求。在 OpenWrt root SSH 中复制整个代码块。

脚本通过第三方 gh-proxy.com 下载 V1.3.4-r5 的 GitHub Release 文件，校验值固定在脚本中。24.10 使用 IPK，25.12 使用 APK 并核验公钥和签名。校验失败时请停止安装，改用离线方式。代理只用于本次下载，无需更改 Nikki、DNS 或系统代理。安装后自动应用主题，保留无线引擎开关。首次使用无线引擎请继续第 3 节。

```sh
(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.4-5_all.ipk; APP=luci-app-tgeek-ui_1.3.4-5_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.4-r5.apk; APP=luci-app-tgeek-ui-1.3.4-r5.apk;;
 *) echo "不支持的系统：$DISTRIB_RELEASE"; exit 1;;
esac
BASE="https://gh-proxy.com/https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.4-r5"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.4.XXXXXX)"
cd "$WORK"
fetch() {
 if command -v curl >/dev/null 2>&1; then
  curl -fLsS --retry 2 --proto "=https" --proto-redir "=https" --connect-timeout 15 --max-time 180 -o "$1" "$BASE/$1"
 else
  wget -T 180 -O "$1" "$BASE/$1"
 fi
}
fetch "$THEME"
fetch "$APP"
if [ "$PM" = apk ]; then
 fetch tgeek-ui-v1.3.4.pem
 cat > SHA256SUMS <<'APK_SUMS'
26cf1fbb7e2a6c385bb2f8ad13f77589cd20fc88d05fd46bf4670d3cf43beb87  luci-app-tgeek-ui-1.3.4-r5.apk
e2e4dfc7c19f56ff088028364129e47d90067eb405d7cd1dc75c8083d77bf7f5  luci-theme-tgeek-1.3.4-r5.apk
4934a485175dbb7e1348448d566e52ce8f8d9130beb8561830bd21a0e12e2564  tgeek-ui-v1.3.4.pem
APK_SUMS
else
 cat > SHA256SUMS <<'IPK_SUMS'
aa67ee867f6e4dd52b5270075274025c96969e7a2343e5afcdba5cf2722c79ab  luci-app-tgeek-ui_1.3.4-5_all.ipk
6b4fd8d5234bdf8745661049bc7211d52786af3e6e9a712385ae84ceabfdab82  luci-theme-tgeek_1.3.4-5_all.ipk
IPK_SUMS
fi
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

## 2. 离线安装

先在 OpenWrt SSH 中执行 `mkdir -p /tmp/tgeek-ui-offline`。若目录中已有旧文件，请先移走，以免混用不同批次的包和公钥。

按系统从 [24.10 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.4-r5/release/v1.3.4-r5/ipk) 或 [25.12 APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.4-r5/release/v1.3.4-r5/apk) 下载同目录两个包和 SHA256SUMS。APK 还需同目录 tgeek-ui-v1.3.4.pem。通过 SCP 上传到新建的 /tmp/tgeek-ui-offline，确保已安装依赖。若从 Release 下载，先将对应的 SHA256SUMS-IPK 或 SHA256SUMS-APK 改名为 SHA256SUMS。

```sh
(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in
 24.10.*) PM=opkg; FORMAT=ipk; THEME=luci-theme-tgeek_1.3.4-5_all.ipk; APP=luci-app-tgeek-ui_1.3.4-5_all.ipk;;
 25.12.*) PM=apk; FORMAT=apk; THEME=luci-theme-tgeek-1.3.4-r5.apk; APP=luci-app-tgeek-ui-1.3.4-r5.apk;;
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

## 3. 启用独立无线引擎

首次安装默认使用旧版采集，升级保留原有开关。需要识别 AP、Mesh 子节点及无线终端归属时，在线或离线安装后都按本节操作。已装好主题和应用的用户无需重装。

### 保存 AP 配置

在 LuCI 打开「网络拓扑 → 无线终端识别 → 添加连接」，选择品牌和读取方式，填写管理地址、端口及该方式需要的认证信息，保存至少一个有效连接。华硕 AiMesh 请填写主节点管理地址。已保存连接可直接进行下一步。

### 启用并检查

在 OpenWrt 的 root SSH 中执行。启用命令会校验配置、设置开机自启并启动服务，无需重启路由器。已启用时跳过重复启用。

```sh
(
set -e
MODE=/usr/libexec/tgeek-wireless-engine-mode
if [ "$("$MODE" status)" = "mode=legacy" ]; then
  "$MODE" enable
fi
"$MODE" status
/etc/init.d/tgeek-wireless-engine status
for i in 1 2 3 4 5 6; do
  [ -s /var/run/tgeek-wireless/engine.json ] && [ -s /var/run/tgeek-wireless/evidence.json ] && break
  sleep 5
done
for f in engine.json evidence.json; do
  file="/var/run/tgeek-wireless/$f"
  if [ -s "$file" ]; then ls -l "$file"; else echo "尚未生成 $file"; fi
done
)
```

- **模式**显示 `mode=v1.3.0` 表示已选择独立引擎。这里的版本号是模式标识，UI 版本仍为 V1.3.4-r5 正式版。
- **服务**应显示 `running`。若模式已启用但服务未运行，执行 `/etc/init.d/tgeek-wireless-engine start`，再运行上面的检查。
- **采集**检查两个文件的更新时间，刷新 LuCI 网络拓扑，核对 AP 和终端归属。文件存在只说明有快照，不能证明本轮已取得终端。若仍为空，可在本机查看 `cat /var/run/tgeek-wireless/engine.json` 中的 `diagnostics`、`aps` 和 `clients`。分享输出前请遮盖设备信息，勿发送 AP 配置文件或密码。
- 若显示 `mode=legacy`，请检查启用时的报错和已保存的 AP 连接。若 NX54 返回 `login-required`，启用引擎也无法代替设备授权，详见文末说明。

### 日常使用与排查

启用后由服务定期采集。打开「网络拓扑」，展开 AP，核对已知无线设备是否出现在实际连接的节点下。切换 AP 后等待下一轮采集再刷新。无需每次开机重新启用。

如果华硕 AiMesh 显示“当前客户端表本轮可读”，拓扑却显示无线 0，可在 OpenWrt 上执行以下检查。最后一条会使用已保存的配置向华硕设备查询一次。

```sh
/usr/libexec/tgeek-wireless-engine-mode status
/etc/init.d/tgeek-wireless-engine status
lua /usr/share/tgeek-wireless-engine/diagnose-asus.lua
```

若为 `mode=legacy`，先执行本节上方的启用命令。若为 `running`，对照诊断中的 `clients` 和快照里的 `current_rows`、`last_success`。客户端总数可能包括有线记录，`MATCHED_DIAGNOSTIC_ROWS` 也不代表无线设备总数。若实时查询有数据但快照时间不再更新，可执行 `/etc/init.d/tgeek-wireless-engine restart` 仅重启采集服务，再检查快照。

### 可选：恢复旧版采集

以下命令停止独立引擎并取消其开机自启，保留 AP 配置。下一轮拓扑采集恢复旧版模式，状态应为 `mode=legacy`。

```sh
/usr/libexec/tgeek-wireless-engine-mode disable &&
/usr/libexec/tgeek-wireless-engine-mode status
```

## 4. 现场验收（只读采集）

```sh
uci get luci.main.mediaurlbase
if command -v apk >/dev/null; then
 apk info -v | grep -E '^luci-(app-tgeek-ui|theme-tgeek)-'
else
 opkg list-installed | grep -E '^luci-(app-tgeek-ui|theme-tgeek) '
fi
/usr/libexec/tgeek-wireless-engine-mode status
```

确认两个包均为 1.3.4-r5（IPK 为 1.3.4-5）。主题路径应为 `/luci-static/tgeek`。核对 WAN 卡片的 net1 · eth1 映射和互联网节点，检查双 WAN 分别折叠、交换机端口和相邻 AP 换行。已有 [PVE 配对](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.4-r5/TGEEK-UI-PVE-Install.md) 无需重做。

## 切回原主题

在「语言和界面」中重新选择切换前的主题并保存应用。若页面无法打开，可通过 SSH 切回随主题依赖安装的 Bootstrap，再刷新页面。此操作保留 TGEEK 应用及配置。

```sh
(
set -eu
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
[ -d /www/luci-static/bootstrap ] || { echo "未找到 Bootstrap"; exit 1; }
uci set luci.main.mediaurlbase=/luci-static/bootstrap
uci commit luci
uci get luci.main.mediaurlbase
)
```

## 版本回退

使用 [V1.3.3 稳定版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.3) 对应系统包，先备份当前配置，校验旧包签名和摘要，再使用 apk add --allow-downgrades --no-network 或 opkg install --force-downgrade 对两个本地包降级。若配置不兼容，核对并恢复安装前备份。不要删除位置记忆或重置系统。


## H3C 家用 Mesh

打开网络拓扑 → 无线终端识别 → 添加连接 → H3C 新华三 → 家用 Magic / NX54 Mesh AP → EasyMesh 只读采集。启用独立无线引擎，只配置主节点管理地址、协议和端口。原厂 HTTPS 登录页仅用于浏览器管理。采集状态可在 OpenWrt 本机查看 /var/run/tgeek-wireless/evidence.json，login-required 表示需要授权。无需重置设备。
