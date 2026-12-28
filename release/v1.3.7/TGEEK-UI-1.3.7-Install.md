# TGEEK UI V1.3.7 正式版 安装手册

[GitHub 正式版下载](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.7) · [24.10 IPK 校验文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.7/SHA256SUMS-IPK) · [25.12 APK 校验文件](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.7/SHA256SUMS-APK)

**版本：V1.3.7 正式版。** 本版基于 V1.3.6-r3，包含交换机手动拓扑识别及既有软件仓库和 OAF 内核匹配改进。支持 OpenWrt 24.10.x（IPK/opkg）及 25.12.x（APK/apk）。本次 Release 提供 x86_64 构建包。请勿将本版包、公钥或校验文件与旧版本混用。

[在线安装](#online) · [代理加速](#proxy) · [离线安装](#offline) · [主题](#theme) · [无线引擎](#wireless) · [流量统计](#meter) · [回退](#rollback)

## 一、版本内容与重要说明

本版延续 V1.3.6 的功能，为 OpenWrt 25.12 的 x86_64 设备增加按完整内核 ABI 选择、校验并安装 OAF 的流程。终端累计收发沿用正式版。默认开机后台计量，按路由器本地自然月清零。原有实时速率、在线判断和拓扑逻辑沿用 r6。建议先在测试设备验证。使用 GitHub Release 直连为首选，代理和离线方式任选一种。校验清单的摘要已固定在本页脚本中。

### 交换机拓扑

支持 SKS3200-8E1X 与 SKS3200M-8GPY1XF 的手动 MAC 表导入；固件接口及自动采集尚未实机验证。详见 [8E1X 说明](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.7/docs/SKS3200-8E1X.md)和 [8GPY1XF 说明](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.3.7/docs/SKS3200M-8GPY1XF.md)。

### 本版改进

- GitHub Release API 限流或不可用时，Docker Firewall Fix 回退到适配当前系统的固定摘要包，界面标明「仓库固定版本」。

- 设备分流优先读取 GitHub Release；仓库暂无 Release 时使用固定提交中的 0.1.8 包，25.12 安装前验证 APK 签名。缺少 Nikki 时通过官方订阅安装前置应用。
- 修复全新系统缺少 `install` 命令导致 Nikki 前置软件源配置失败的问题。
- OpenWrt 25.12.7 / x86_64 / 6.12.122 可校验并暂存 Docker Firewall Fix，尚未验证该组合，脚本不会自动执行。
- OAF 已提供与 25.12.6 / 6.12.112 和 25.12.7 / 6.12.122 官方 x86_64 内核完整 ABI 匹配的软件包；安装前验证摘要、签名及依赖。其他内核需先发布对应 ABI 的软件包，匹配失败会停止安装。
- [仓库支持与验证范围](TGEEK-UI-1.3.7-Repository-Support.md)


- 修复 OpenWrt 25 软件源检查只读取已安装清单，导致未安装的官方软件误报未找到。
- Login 同一系统系列按架构匹配发布包，并用同一份 Release 信息完成新安装和更新检查；具体兼容性仍以实际设备验证为准。
- 未安装的 Nikki 和原版 MosDNS 显示其已有安装路径；Firewall Fix 与 OAF 继续遵循原有系统及内核限制。
- 保留 GitHub SHA256 校验、各应用独立检查及原有 UI。

- 适配 OpenWrt 24.10 和 25.12 的 Python，修复部分系统缺少 `time.tzset()` 时流量服务无法启动的问题。自然月以设备本地时区计算。
- 优化新服务首次安装的启动流程，避免因停止不存在的旧实例而出现误导性提示。
- 更新期间会重启正在运行的流量服务，当前累计数据可能清零。早期流量服务未成功运行期间的流量无法补算。
- APK 升级时若出现 `.apk-new` 配置文件，原有 AP 和交换机配置仍保留。检查前请勿覆盖原文件。

### 沿用 r6 的更新功能

- 统一六个自研插件的 GitHub Release 动态更新检查，支持 Stable、Preview、Beta、RC，排除 Draft。
- 单个插件仓库没有 Release、网络失败或资产不匹配时，应单独显示状态，不阻断其他插件检查和更新。
- 更新资产按 OpenWrt 分支、架构及包格式匹配，并执行 SHA256 校验。
- Nikki Device Routing 已纳入更新管理；其仓库尚无 Release 时显示“仓库固定版本”，不误称最新版本，也不影响其他插件。
- **TGEEK DNS Engine 明确排除在统一动态更新列表之外**：不检查其 Release，不自动安装、升级、卸载或更改其现有状态。
- Firewall Fix 的 25.12.7 组合只下载、校验和暂存；已验证的其他组合依其原有安装确认流程处理，检查更新本身不会执行脚本。
- OpenWrt 24.10 使用 IPK/opkg；25.12 使用 APK/apk。APK 使用本次 Release 附带的公钥。

### 软件中心使用 OAF、Nikki 设备分流和 Docker 修复

1. 更新本正式版后，打开 LuCI「软件下载」，刷新页面，分别检查 OAF 和 Nikki 设备分流。勾选要安装的应用并启动任务；缺少 Nikki 前置应用时，设备分流安装流程会配置 Nikki 官方源并安装它。
2. 在官方 OpenWrt 25.12.6 / x86_64 / `6.12.112~b4125196ecec75391093e1e2edeba490-r1`，软件中心将选择对应 OAF 包；25.12.7 使用其自身匹配的包。其他内核或后续版本只有在发布了对应完整 ABI 的包后才能安装。页面提示找不到匹配包时，不要使用别的内核模块强行安装。
3. OAF 软件包在官方用户环境通过了签名和依赖安装检查；该检查没有加载内核模块或运行安装脚本，实际过滤效果仍需在路由器验证。安装 OAF 可能启动服务并影响软件流量卸载，请选择合适的维护时间。
4. Docker Firewall Fix 在 25.12.7 目前只下载、校验和暂存，不自动执行；25.12.6 的执行仍须满足上游脚本的检查条件。具体支持和测试范围见 [仓库支持说明](TGEEK-UI-1.3.7-Repository-Support.md)。

## 二、安装前检查

需要原版 LuCI、Python 3、ip-full、curl、jsonfilter 等应用依赖。离线安装前请备齐依赖。新计量需要 nft 命令以及内核支持 netdev 入站和出站钩子与动态集合。先执行 `command -v nft`，并用 `date` 核对路由器时区和时间。设备不支持时请看流量统计排查步骤。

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

<a id="online"></a>
## 三、在线安装 / 升级（自动识别 24.10 / 25.12）

本节脚本会自动识别 OpenWrt 版本、下载对应 IPK 或 APK、校验 SHA256、备份 TGEEK 配置、安装应用和主题，并在安装成功后**自动应用 TGEEK 主题**。25.12 还会安装本次 Release 的 APK 公钥并验证 APK 签名，然后更新软件源并自动安装缺少的依赖。下载、校验或软件源更新失败会停止，不会继续安装。

~~~sh
(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
BASE="https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.7"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.7.XXXXXX)"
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
    THEME=luci-theme-tgeek_1.3.7-1_all.ipk
    APP=luci-app-tgeek-ui_1.3.7-1_all.ipk
    fetch SHA256SUMS-IPK
    cp SHA256SUMS-IPK SHA256SUMS
    fetch "$THEME"
    fetch "$APP"
    ;;
  25.12.*)
    PM=apk
    THEME=luci-theme-tgeek-1.3.7-r1.apk
    APP=luci-app-tgeek-ui-1.3.7-r1.apk
    KEY=tgeek-ui-v1.3.7.pem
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

case "$DISTRIB_RELEASE" in
  24.10.*) SUM=378a2c47d85f2c6ec1488560a072a3869e1626c523d75edbb9760614a95a9749 ;;
  25.12.*) SUM=7f7d74395bdb19d5d354efe2dca5bb19ea04488c036b1e04d311a2dab09f895a ;;
  *) exit 1 ;;
esac
echo "$SUM  SHA256SUMS" | sha256sum -c -
sha256sum -c SHA256SUMS

BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.7-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve tgeek_meter luci; do
  [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "配置备份位置：$BACKUP"

if [ "$PM" = apk ]; then
  mkdir -p /etc/apk/keys
  cp "$KEY" /etc/apk/keys/
  chmod 644 "/etc/apk/keys/$KEY"
  apk verify "./$THEME" "./$APP"
  apk update
  apk add "./$THEME" "./$APP"
else
  opkg update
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

<a id="proxy"></a>
## 四、代理加速安装

当 GitHub 直连下载超时或连接失败时，使用本节替代第三节。代理只改变 TGEEK 安装包的下载入口，**SHA256 校验、APK 签名验证、依赖安装、备份和自动应用主题流程与直连相同**。OpenWrt 25.12 的缺失依赖仍从设备配置的软件源下载，需确保这些软件源可访问。

下面使用 gh-proxy.com 示例。第三方代理的可用性由其服务方决定；如不可用，可替换为自己信任且支持 GitHub Release 下载的 HTTPS 代理。不要关闭证书校验，不要跳过 SHA256 或 APK 签名验证。

~~~sh
(
set -eu
umask 077
[ -z "$(uci -q changes luci)" ] || { echo "请先处理 LuCI 待提交的更改"; exit 1; }
. /etc/openwrt_release
BASE="https://gh-proxy.com/https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.3.7"
WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.7-proxy.XXXXXX)"
cd "$WORK"

fetch() {
  curl -fLsS --retry 2 --proto "=https" --proto-redir "=https" --connect-timeout 15 --max-time 180 -o "$1" "$BASE/$1"
}

case "$DISTRIB_RELEASE" in
  24.10.*)
    PM=opkg
    THEME=luci-theme-tgeek_1.3.7-1_all.ipk
    APP=luci-app-tgeek-ui_1.3.7-1_all.ipk
    fetch SHA256SUMS-IPK
    cp SHA256SUMS-IPK SHA256SUMS
    fetch "$THEME"
    fetch "$APP"
    ;;
  25.12.*)
    PM=apk
    THEME=luci-theme-tgeek-1.3.7-r1.apk
    APP=luci-app-tgeek-ui-1.3.7-r1.apk
    KEY=tgeek-ui-v1.3.7.pem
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

case "$DISTRIB_RELEASE" in
  24.10.*) SUM=378a2c47d85f2c6ec1488560a072a3869e1626c523d75edbb9760614a95a9749 ;;
  25.12.*) SUM=7f7d74395bdb19d5d354efe2dca5bb19ea04488c036b1e04d311a2dab09f895a ;;
  *) exit 1 ;;
esac
echo "$SUM  SHA256SUMS" | sha256sum -c -
sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.7-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve tgeek_meter luci; do
  [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
echo "配置备份位置：$BACKUP"

if [ "$PM" = apk ]; then
  mkdir -p /etc/apk/keys
  cp "$KEY" /etc/apk/keys/
  chmod 644 "/etc/apk/keys/$KEY"
  apk verify "./$THEME" "./$APP"
  apk update
  apk add "./$THEME" "./$APP"
else
  opkg update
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

<a id="offline"></a>
## 五、离线安装

**离线前提：** 两个 TGEEK 包不包含系统软件依赖。请提前在目标设备安装齐全依赖；OpenWrt 25.12 的离线命令保留 `--no-network`，缺依赖时不会自动下载。如果设备的软件源可联网，建议使用第三或第四节自动补齐依赖。

在电脑浏览器打开 [V1.3.7 GitHub Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.7)，按系统下载同一 Release 的全部必需文件：

- **OpenWrt 24.10：** luci-app-tgeek-ui_1.3.7-1_all.ipk、luci-theme-tgeek_1.3.7-1_all.ipk、SHA256SUMS-IPK。
- **OpenWrt 25.12：** luci-app-tgeek-ui-1.3.7-r1.apk、luci-theme-tgeek-1.3.7-r1.apk、SHA256SUMS-APK、tgeek-ui-v1.3.7.pem。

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
umask 077
[ -z "$(uci -q changes luci)" ] || exit 1
cd /tmp/tgeek-ui-offline
case "$DISTRIB_RELEASE" in
  24.10.*) SUM=378a2c47d85f2c6ec1488560a072a3869e1626c523d75edbb9760614a95a9749 ;;
  25.12.*) SUM=7f7d74395bdb19d5d354efe2dca5bb19ea04488c036b1e04d311a2dab09f895a ;;
  *) exit 1 ;;
esac
echo "$SUM  SHA256SUMS" | sha256sum -c -
sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.7-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve tgeek_meter luci; do
  [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
opkg install ./luci-theme-tgeek_1.3.7-1_all.ipk ./luci-app-tgeek-ui_1.3.7-1_all.ipk
[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ] || exit 1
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
umask 077
[ -z "$(uci -q changes luci)" ] || exit 1
cd /tmp/tgeek-ui-offline
case "$DISTRIB_RELEASE" in
  24.10.*) SUM=378a2c47d85f2c6ec1488560a072a3869e1626c523d75edbb9760614a95a9749 ;;
  25.12.*) SUM=7f7d74395bdb19d5d354efe2dca5bb19ea04488c036b1e04d311a2dab09f895a ;;
  *) exit 1 ;;
esac
echo "$SUM  SHA256SUMS" | sha256sum -c -
sha256sum -c SHA256SUMS
BACKUP="$(mktemp -d /root/tgeek-ui-v1.3.7-backup.XXXXXX)"
mkdir -p "$BACKUP/etc/config" /etc/apk/keys
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in tgeek-panel tgeek-pve tgeek_meter luci; do
  [ ! -f "/etc/config/$f" ] || cp -p "/etc/config/$f" "$BACKUP/etc/config/"
done
cp tgeek-ui-v1.3.7.pem /etc/apk/keys/
chmod 644 /etc/apk/keys/tgeek-ui-v1.3.7.pem
apk verify ./luci-theme-tgeek-1.3.7-r1.apk ./luci-app-tgeek-ui-1.3.7-r1.apk
apk add --no-network ./luci-theme-tgeek-1.3.7-r1.apk ./luci-app-tgeek-ui-1.3.7-r1.apk
[ "$(uci -q get luci.themes.TGEEK)" = /luci-static/tgeek ] && [ -d /www/luci-static/tgeek ] || exit 1
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci
echo "TGEEK 主题已自动应用；配置备份：$BACKUP"
if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then /etc/init.d/tgeek-wireless-engine restart; fi
)
~~~

<a id="theme"></a>
## 六、安装完成后自动应用说明

在线、代理加速、离线三种方式均执行同样的收尾动作：

1. 确认 TGEEK 主题文件和主题注册项已安装。
2. 将 luci.main.mediaurlbase 设置为 /luci-static/tgeek 并提交 UCI。
3. 如果无线引擎原本已启用，则重启采集服务使新版本生效；如果原本关闭，则保持关闭，不擅自改变用户选择。
4. 输出安装目录和配置备份目录。

如浏览器仍显示旧样式，执行强制刷新或退出 LuCI 后重新登录。无需重启整台路由器。

<a id="wireless"></a>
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

<a id="meter"></a>
## 终端累计流量

服务默认启用，无需先登录 LuCI 或启用无线引擎。默认选择 LAN 的 l3_device，取不到时使用 br-lan。只统计穿过所选接口的 IPv4 和 IPv6 单播，按 MAC 汇总。上传按来源 MAC，下载按目的 MAC。可能包含访问路由器的流量，同网段交换、硬件卸载或下级 NAT 可能影响可见范围。不要为了统计关闭现有加速。

流量保存在内核和 RAM 中。默认每月 1 日 00:00 按路由器本地时间切换周期，重启、停止后重启计量服务、接口重建或重装也可能提前清零。累计起点见 status 的 start（Unix 秒）。页面登录和退出不清零。无人查看时约 60 秒汇总一次，终端页面活跃时约 2 秒刷新快照。上下行集合各限 512 个 MAC，显示最多 512 台，full 为 true 时新设备可能漏计。不记录历史曲线。

### 查看和验证

~~~sh
date
/etc/init.d/tgeek-lan-meter status
uci show tgeek_meter
cat /var/run/tgeek-lan-bytes/status
head /var/run/tgeek-lan-bytes/snapshot
nft list table netdev tgeek_lan_bytes
logread -e tgeek-lan-meter
~~~

关闭所有终端页面，在同一设备上分别使用 IPv4、IPv6 下载，等 65 秒后再读取快照。TGEEK_LAN_BYTES 每行依次是 MAC、累计下载字节、累计上传字节。核对同一 MAC 的两个计数。无快照时沿用旧采样，请检查 nft、LAN 设备名和系统日志。分享日志前遮盖 MAC 与地址。

### 配置清零周期

cycle 可用 day（每天）、week（周一）、month（每月）、boot（仅随启动周期）。day 仅对 month 生效，范围 1 至 28。下方恢复默认自然月，更改后重启该服务将清空当前计数。若自动选择错误，可在提交前用 `uci set tgeek_meter.main.device='br-lan'` 指定实际 LAN 设备。

~~~sh
(
set -e
[ -z "$(uci -q changes tgeek_meter)" ] || exit 1
uci set tgeek_meter.main.enabled='1'
uci set tgeek_meter.main.cycle='month'
uci set tgeek_meter.main.day='1'
uci commit tgeek_meter
/etc/init.d/tgeek-lan-meter enable
/etc/init.d/tgeek-lan-meter restart
)
~~~

### 关闭新计量，恢复原采样

执行后会丢弃本期计数。重新启用时执行上面的周期配置命令。

~~~sh
(
set -e
[ -z "$(uci -q changes tgeek_meter)" ] || exit 1
uci set tgeek_meter.main.enabled='0'
uci commit tgeek_meter
/etc/init.d/tgeek-lan-meter stop
/etc/init.d/tgeek-lan-meter disable
)
~~~

## 八、更新中心行为与安全边界

- 在「软件下载」中检查自研插件 Release；每个插件单独显示检查状态、版本和更新结果。
- 支持 Stable、Preview、Beta、RC；Draft 不参与更新候选。
- Release API 超时、限流、404、无匹配资产或摘要校验失败，应显示该插件检查失败，不得误报“已是最新”。
- 单个插件失败不应阻断其他插件的检查或更新。
- 更新前再次确认 Release tag、资产名及 SHA256；更新后核对包管理器实际安装版本。
- Nikki Device Routing 暂无 Release 时显示仓库固定版本；包地址固定到已有提交，APK 安装校验签名。
- TGEEK DNS Engine 不在本版统一动态更新范围内，保持其现有安装状态。
- 25.12.7 的 Docker Firewall Fix 仅下载、校验和暂存；执行脚本前需单独检查兼容性，并建议在 LAN 维护窗口操作。

<a id="opkg-login-repair"></a>
## OpenWrt 24 安装时 Login 配置失败

如果安装日志显示 `luci-app-tgeek-login` 的 `preflight.sh: Permission denied`，先检查设备上该文件的实际权限。已核验 Login V1.3.0 官方 24.10 IPK 中该文件为 0755。设备上可能安装的是其他包或文件权限发生了变化，仍需以本机检查结果为准。

以下命令只修复这个脚本的执行权限，再让 opkg 配置该登录插件。确认 UI 和主题包均已安装且 LuCI 无待提交更改后，才继续应用 TGEEK 主题。登录插件配置脚本可能会重启 rpcd，已启用的无线采集服务会在完成后重启。

~~~sh
(
set -eu

SCRIPT=/usr/lib/tgeek-login/preflight.sh
command -v opkg >/dev/null 2>&1 || {
  echo "未找到 opkg，请确认这是 OpenWrt 24。"; exit 1
}
[ -f "$SCRIPT" ] && [ ! -L "$SCRIPT" ] || {
  echo "登录插件文件不存在或为符号链接，请停止并检查 $SCRIPT"; exit 1
}

echo "===== 修复前权限 ====="
ls -l "$SCRIPT"
chmod 0755 "$SCRIPT"

echo "===== 完成登录插件配置 ====="
opkg configure luci-app-tgeek-login
opkg status luci-app-tgeek-login

echo "===== 检查 UI 和主题包 ====="
for package in luci-theme-tgeek luci-app-tgeek-ui; do
  opkg status "$package" | grep -q '^Status: .* installed$' || {
    echo "$package 尚未配置完成，请检查 opkg status $package"; exit 1
  }
done

echo "===== 应用主题 ====="
[ "$(uci -q get luci.themes.TGEEK || true)" = /luci-static/tgeek ] &&
[ -d /www/luci-static/tgeek ] || {
  echo "TGEEK 主题文件或注册项缺失，未修改当前主题。"; exit 1
}
[ -z "$(uci -q changes luci || true)" ] || {
  echo "LuCI 存在未提交配置，请先处理后再应用主题。"; exit 1
}
uci set luci.main.mediaurlbase=/luci-static/tgeek
uci commit luci

if [ -f /etc/tgeek-panel/wireless-engine-enabled ] &&
   [ -x /etc/init.d/tgeek-wireless-engine ]; then
  /etc/init.d/tgeek-wireless-engine restart
fi

echo "修复完成。当前主题：$(uci -q get luci.main.mediaurlbase)"
)
~~~

如果文件不存在、是符号链接，或修改权限后仍报错，请保留报错并检查 `ls -l /usr/lib/tgeek-login/`、`opkg status luci-app-tgeek-login` 和 `mount`。不要卸载登录插件或强制跳过配置。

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

确认应用和主题均为本次正式版软件包（IPK 包版本为 1.3.7-1，APK 包版本为 1.3.7-r1），主题路径为 /luci-static/tgeek。进入 LuCI 检查首页、网络拓扑、软件中心和插件 Release 检查。

<a id="rollback"></a>
## 十、切回原主题与版本回退

若只需切回原生 LuCI 外观，在「系统 → 系统 → 语言和界面」选择原主题并保存。也可通过 SSH 切回 Bootstrap：

~~~sh
[ -d /www/luci-static/bootstrap ] || { echo "未找到 Bootstrap"; exit 1; }
uci set luci.main.mediaurlbase=/luci-static/bootstrap
uci commit luci
uci get luci.main.mediaurlbase
~~~

此操作不会卸载 TGEEK UI 或删除配置。

回退至 [r6 正式版](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.4-r6) 前先按上节关闭新计量服务。回退前备份当前配置，下载目标稳定版对应系统的应用包和主题包，并使用该版本自己的 SHA256 文件及 APK 公钥完成校验。OpenWrt 24.10 使用 opkg install --force-downgrade；OpenWrt 25.12 使用 apk add --allow-downgrades --no-network。两个包应来自同一 Release。不要混用不同版本的主题、应用、公钥和配置备份；不要通过恢复出厂设置回退。
