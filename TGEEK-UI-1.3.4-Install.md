# TGEEK UI V1.3.4-r6 正式版安装手册

[GitHub 正式 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.4-r6) · [24.10 IPK 校验文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.4-r6/SHA256SUMS-IPK) · [25.12 APK 校验文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.4-r6/SHA256SUMS-APK)

**版本：V1.3.4-r6 Stable 正式版。** 支持 OpenWrt 24.10.x（IPK/opkg）及 25.12.x（APK/apk）。本次 Release 提供 x86_64 构建包。请勿将 r6 包、公钥或校验文件与旧版本混用。

## 一、版本内容与重要说明

- 统一六个自研插件的 GitHub Release 动态更新检查，支持 Stable、Preview、Beta、RC，排除 Draft。
- 单个插件仓库没有 Release、网络失败或资产不匹配时，应单独显示状态，不阻断其他插件检查和更新。
- 更新资产按 OpenWrt 分支、架构及包格式匹配，并执行 SHA256 校验。
- Nikki Device Routing 已纳入更新管理；其仓库尚无 Release 时显示“尚无 Release”，不影响其他插件。
- **TGEEK DNS Engine 明确排除在统一动态更新列表之外**：不检查其 Release，不自动安装、升级、卸载或更改其现有状态。
- Firewall Fix 只允许下载、校验和暂存；执行脚本必须由管理员另行确认，不会因“检查更新”而自动执行。
- OpenWrt 24.10 使用 IPK/opkg；25.12 使用 APK/apk。APK 使用本次 Release 附带的公钥。

## 二、安装前检查

建议先在测试设备验证，再升级生产路由器。通过可信 LAN 登录 root SSH：

~~~sh
echo "===== OpenWrt 版本与架构 ====="
cat /etc/openwrt_release
ubus call system board
echo "===== 空间 ====="
df -h /tmp /overlay /root
echo "===== LuCI 待提交更改 ====="
uci -q changes luci
~~~

确认设备属于支持的 OpenWrt 版本和 x86_64 构建目标，/tmp 与可写空间充足，且没有未提交的 LuCI 更改。旧版独立 TGEEK Panel 若与本应用冲突，请先按对应迁移说明处理。首次升级建议保留本地控制台或带外管理通道。

## 三、在线安装 / 升级（自动识别 24.10 / 25.12）

本节脚本会自动识别 OpenWrt 版本、下载对应 IPK 或 APK、校验 SHA256、备份 TGEEK 配置、安装应用和主题，并在安装成功后**自动应用 TGEEK 主题**。25.12 还会安装本次 Release 的 APK 公钥并验证 APK 签名。下载或校验失败会停止，不会继续安装。

~~~sh
(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
BASE="https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.4-r6"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.4-r6.XXXXXX)"
cd "$WORK"

fetch() {
  if command -v curl >/dev/null 2>&1; then
    curl -fLsS --retry 2 --proto "=https" --proto-redir "=https" --connect-timeout 15 --max-time 180 -o "$1" "$BASE/$1"
  else
    wget -T 180 -O "$1" "$BASE/$1"
  fi
}

case "$DISTRIB_RELEASE" in
  24.10.*)
    PM=opkg
    THEME=luci-theme-tgeek_1.3.4-6_all.ipk
    APP=luci-app-tgeek-ui_1.3.4-6_all.ipk
    fetch SHA256SUMS-IPK
    cp SHA256SUMS-IPK SHA256SUMS
    fetch "$THEME"
    fetch "$APP"
    ;;
  25.12.*)
    PM=apk
    THEME=luci-theme-tgeek-1.3.4-r6.apk
    APP=luci-app-tgeek-ui-1.3.4-r6.apk
    KEY=tgeek-ui-v1.3.4-r6.pem
    fetch SHA256SUMS-APK
    cp SHA256SUMS-APK SHA256SUMS
    fetch "$THEME"
    fetch "$APP"
    fetch "$KEY"
    ;;
  *)
    echo "不支持的 OpenWrt 版本：$DISTRIB_RELEASE"
    exit 1
    ;;
esac

sha256sum -c SHA256SUMS

BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.4-r6-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
  [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "配置备份位置：$BACKUP"

if [ "$PM" = apk ]; then
  mkdir -p /etc/apk/keys
  cp "$KEY" /etc/apk/keys/
  chmod 644 "/etc/apk/keys/$KEY"
  apk verify "./$THEME" "./$APP"
  apk add --no-network "./$THEME" "./$APP"
else
  opkg install "./$THEME" "./$APP"
fi

[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ] || {
  echo "TGEEK 主题未正确安装，请检查包管理器输出"
  exit 1
}
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci

echo "TGEEK 主题已自动应用：$(uci -q get luci.main.mediaurlbase)"
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then
  /etc/init.d/tgeek-wireless-engine restart
  echo "检测到无线引擎原本已启用，已重启采集服务"
else
  echo "无线引擎保持原状态（未自动启用）。首次启用请按第七节操作。"
fi
echo "安装完成。安装文件保留在：$WORK"
echo "配置备份：$BACKUP"
)
~~~

安装完成后刷新 LuCI（Windows：Ctrl+F5；macOS：Command+Shift+R），无需例行重启路由器。主题已由脚本自动应用，不需要再到“系统 → 系统 → 语言和界面”手动切换。若当前系统已有无线引擎启用标记，安装脚本会重启该采集服务；不会擅自启用原本关闭的无线引擎。

## 四、代理加速安装

当 GitHub 直连下载超时或连接失败时，使用本节替代第三节。代理只改变下载入口，**SHA256 校验、APK 签名验证、备份、安装和自动应用主题流程完全相同**。

下面使用 gh-proxy.com 示例。第三方代理的可用性由其服务方决定；如不可用，可替换为自己信任且支持 GitHub Release 下载的 HTTPS 代理。不要关闭证书校验，不要跳过 SHA256 或 APK 签名验证。

~~~sh
(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
BASE="https://gh-proxy.com/https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.4-r6"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.4-r6-proxy.XXXXXX)"
cd "$WORK"

fetch() {
  curl -fLsS --retry 2 --proto "=https" --proto-redir "=https" --connect-timeout 15 --max-time 180 -o "$1" "$BASE/$1"
}

case "$DISTRIB_RELEASE" in
  24.10.*)
    PM=opkg
    THEME=luci-theme-tgeek_1.3.4-6_all.ipk
    APP=luci-app-tgeek-ui_1.3.4-6_all.ipk
    fetch SHA256SUMS-IPK
    cp SHA256SUMS-IPK SHA256SUMS
    fetch "$THEME"
    fetch "$APP"
    ;;
  25.12.*)
    PM=apk
    THEME=luci-theme-tgeek-1.3.4-r6.apk
    APP=luci-app-tgeek-ui-1.3.4-r6.apk
    KEY=tgeek-ui-v1.3.4-r6.pem
    fetch SHA256SUMS-APK
    cp SHA256SUMS-APK SHA256SUMS
    fetch "$THEME"
    fetch "$APP"
    fetch "$KEY"
    ;;
  *)
    echo "不支持的 OpenWrt 版本：$DISTRIB_RELEASE"
    exit 1
    ;;
esac

sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.4-r6-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
  [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "配置备份位置：$BACKUP"

if [ "$PM" = apk ]; then
  mkdir -p /etc/apk/keys
  cp "$KEY" /etc/apk/keys/
  chmod 644 "/etc/apk/keys/$KEY"
  apk verify "./$THEME" "./$APP"
  apk add --no-network "./$THEME" "./$APP"
else
  opkg install "./$THEME" "./$APP"
fi

[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ] || {
  echo "TGEEK 主题未正确安装，请检查包管理器输出"
  exit 1
}
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci
echo "TGEEK 主题已自动应用：$(uci -q get luci.main.mediaurlbase)"
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then
  /etc/init.d/tgeek-wireless-engine restart
else
  echo "无线引擎保持关闭；首次启用请按第七节操作。"
fi
echo "安装完成。配置备份：$BACKUP"
)
~~~

如果路由器没有 curl，请先通过可信软件源安装 curl，或使用第三节直连方式中的 wget 下载函数并将 BASE 改为代理地址。代理不可用或校验失败时停止安装，改用第五节离线方式。

## 五、离线安装

在电脑浏览器打开 [V1.3.4-r6 GitHub Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.4-r6)，按系统下载同一 Release 的全部必需文件：

- **OpenWrt 24.10：** luci-app-tgeek-ui_1.3.4-6_all.ipk、luci-theme-tgeek_1.3.4-6_all.ipk、SHA256SUMS-IPK。
- **OpenWrt 25.12：** luci-app-tgeek-ui-1.3.4-r6.apk、luci-theme-tgeek-1.3.4-r6.apk、SHA256SUMS-APK、tgeek-ui-v1.3.4-r6.pem。

在路由器创建目录并通过 SCP 上传：

~~~sh
mkdir -p /tmp/tgeek-ui-offline
~~~

将对应校验文件改名为 SHA256SUMS 后上传到同一目录。以下命令会校验、备份、安装并自动应用主题。

**24.10 离线安装：**

~~~sh
(
set -eu
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in 24.10.*) ;; *) echo "系统不是 24.10.x"; exit 1;; esac
cd /tmp/tgeek-ui-offline
sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.4-r6-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
  [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
opkg install ./luci-theme-tgeek_1.3.4-6_all.ipk ./luci-app-tgeek-ui_1.3.4-6_all.ipk
[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ]
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci
echo "TGEEK 主题已自动应用；配置备份：$BACKUP"
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then /etc/init.d/tgeek-wireless-engine restart; fi
)
~~~

**25.12 离线安装：**

~~~sh
(
set -eu
. /etc/openwrt_release
case "$DISTRIB_RELEASE" in 25.12.*) ;; *) echo "系统不是 25.12.x"; exit 1;; esac
cd /tmp/tgeek-ui-offline
sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.4-r6-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config" /etc/apk/keys
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve luci; do
  [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
cp tgeek-ui-v1.3.4-r6.pem /etc/apk/keys/
chmod 644 /etc/apk/keys/tgeek-ui-v1.3.4-r6.pem
apk verify ./luci-theme-tgeek-1.3.4-r6.apk ./luci-app-tgeek-ui-1.3.4-r6.apk
apk add --no-network ./luci-theme-tgeek-1.3.4-r6.apk ./luci-app-tgeek-ui-1.3.4-r6.apk
[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ]
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci
echo "TGEEK 主题已自动应用；配置备份：$BACKUP"
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then /etc/init.d/tgeek-wireless-engine restart; fi
)
~~~

## 六、安装完成后自动应用说明

在线、代理加速、离线三种方式均执行同样的收尾动作：

1. 确认 TGEEK 主题文件和主题注册项已安装。
2. 将 luci.main.mediaurlbase 设置为 /luci-static/tgeek 并提交 UCI。
3. 如果无线引擎原本已启用，则重启采集服务使新版本生效；如果原本关闭，则保持关闭，不擅自改变用户选择。
4. 输出安装目录和配置备份目录。

如浏览器仍显示旧样式，执行强制刷新或退出 LuCI 后重新登录。无需重启整台路由器。

## 七、启动独立无线引擎（首次启用）

**注意：安装 UI 不会自动开启无线引擎。** 这样可以避免首次升级时未经配置就启动 AP 采集。首次启用前，先在 LuCI「网络拓扑 → 无线终端识别 → 添加连接」填写并保存至少一个 AP 的管理地址、品牌、协议和所需认证信息。华硕 AiMesh 请填写主节点管理地址。

通过 root SSH 执行：

~~~sh
(
set -eu
MODE=/usr/libexec/tgeek-wireless-engine-mode
[ -x "$MODE" ] || { echo "未找到无线引擎管理程序，请检查安装包"; exit 1; }
echo "===== 当前模式 ====="
"$MODE" status
echo "===== 启用独立无线引擎 ====="
"$MODE" enable
echo "===== 启动状态 ====="
/etc/init.d/tgeek-wireless-engine enable
/etc/init.d/tgeek-wireless-engine start
"$MODE" status
/etc/init.d/tgeek-wireless-engine status
)
~~~

正常情况下模式显示 mode=v1.3.0，服务显示 running。mode=v1.3.0 是独立引擎模式标识，不是 UI 版本号。服务已设置开机自启，无需重启路由器。

等待一至两轮采集后检查快照：

~~~sh
ls -l /var/run/tgeek-wireless/engine.json /var/run/tgeek-wireless/evidence.json
~~~

文件存在只代表生成过快照，不保证本轮采集成功。请在 LuCI 网络拓扑检查 AP、Mesh 子节点和终端归属；若为空或更新时间不变化，再查看日志和 diagnostics：

~~~sh
logread -e tgeek-wireless
cat /var/run/tgeek-wireless/engine.json
cat /var/run/tgeek-wireless/evidence.json
~~~

分享输出前请遮盖管理地址、MAC、SSID 和设备信息，切勿发送 AP 密码或完整连接配置。若 NX54 返回 login-required，表示设备侧认证尚未通过；启动引擎不能绕过设备认证。

**恢复旧版采集模式（保留 AP 配置）：**

~~~sh
/usr/libexec/tgeek-wireless-engine-mode disable
/usr/libexec/tgeek-wireless-engine-mode status
/etc/init.d/tgeek-wireless-engine status
~~~

## 八、更新中心行为与安全边界

- 在「软件下载」中检查自研插件 Release；每个插件单独显示检查状态、版本和更新结果。
- 支持 Stable、Preview、Beta、RC；Draft 不参与更新候选。
- Release API 超时、限流、404、无匹配资产或摘要校验失败，应显示该插件检查失败，不得误报“已是最新”。
- 单个插件失败不应阻断其他插件的检查或更新。
- 更新前再次确认 Release tag、资产名及 SHA256；更新后核对包管理器实际安装版本。
- Nikki Device Routing 暂无 Release 时显示未发布状态，不回退到未经发布的文件，不自动安装。
- TGEEK DNS Engine 不在本版统一动态更新范围内，保持其现有安装状态。
- Firewall Fix 仅下载、校验和暂存；执行必须由管理员单独确认，并建议在 LAN 维护窗口操作。

## 九、安装验收

~~~sh
echo "===== 当前主题 ====="
uci -q get luci.main.mediaurlbase
echo "===== 已安装包 ====="
if command -v apk >/dev/null 2>&1; then
  apk info -v | grep -E '^luci-(app-tgeek-ui|theme-tgeek)-'
else
  opkg list-installed | grep -E '^luci-(app-tgeek-ui|theme-tgeek) '
fi
echo "===== 无线引擎模式 ====="
/usr/libexec/tgeek-wireless-engine-mode status 2>/dev/null || true
/etc/init.d/tgeek-wireless-engine status 2>/dev/null || true
~~~

确认应用和主题均为 r6（IPK 包版本为 1.3.4-6，APK 包版本为 1.3.4-r6），主题路径为 /luci-static/tgeek。进入 LuCI 检查首页、网络拓扑、软件中心和插件 Release 检查。

## 十、切回原主题与版本回退

若只需切回原生 LuCI 外观，在「系统 → 系统 → 语言和界面」选择原主题并保存。也可通过 SSH 切回 Bootstrap：

~~~sh
[ -d /www/luci-static/bootstrap ] || { echo "未找到 Bootstrap"; exit 1; }
uci set luci.main.mediaurlbase=/luci-static/bootstrap
uci commit luci
uci get luci.main.mediaurlbase
~~~

此操作不会卸载 TGEEK UI 或删除配置。

回退前备份当前配置，下载目标稳定版对应系统的应用包和主题包，并使用该版本自己的 SHA256 文件及 APK 公钥完成校验。OpenWrt 24.10 使用 opkg install --force-downgrade；OpenWrt 25.12 使用 apk add --allow-downgrades --no-network。两个包应来自同一 Release。不要混用不同版本的主题、应用、公钥和配置备份；不要通过恢复出厂设置回退。
