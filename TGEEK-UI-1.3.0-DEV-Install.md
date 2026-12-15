# TGEEK UI V1.3.0 开发预览版在线与离线安装及回退

> **开发预览版，不是稳定版。** V1.3.0 以正式版 V1.2.28 为开发基线，重点增加独立无线引擎及品牌 Provider。当前仍应把 V1.2.28 作为生产回退目标。安装 V1.3.0 不会自动启用新无线引擎；默认继续使用旧版无线采集。全品牌 AP 实机、双向重启恢复、漫游、交换机端口定位及 PVE 隔离测试完成前，不建议在关键生产路由器启用新引擎。

适用系统：
- OpenWrt 24.10.x：IPK（主题 + UI）。
- OpenWrt 25.12.x：APK（主题 + UI，使用 V1.3.0 配套 Preview 公钥签名）。

安装包固定保存在 \`release/v1.3.0\` 分支的版本目录，不依赖 GitHub Actions 临时构建产物。以下步骤不修改原版 OpenWrt 网络、防火墙、DNS、DHCP、路由、VLAN、交换机或 PVE 配置。

## 0. 安装前检查与备份

通过可信 LAN SSH 登录 OpenWrt，先确认系统版本、架构和磁盘空间：

\`\`\`sh
cat /etc/openwrt_release
ubus call system board
df -h /overlay /tmp
\`\`\`

备份 TGEEK 配置及 LuCI 主题选择。备份可能包含 AP 凭据和 PVE Token，只保留在路由器本机，不要上传或粘贴到聊天：

\`\`\`sh
umask 077
BACKUP="/root/tgeek-ui-v1.3.0-preupgrade-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP/etc/config"
chmod 700 "$BACKUP" "$BACKUP/etc" "$BACKUP/etc/config"
[ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
for f in /etc/config/tgeek-panel /etc/config/tgeek-pve /etc/config/luci; do
  [ ! -f "$f" ] || cp -p "$f" "$BACKUP/etc/config/"
done
printf '%s\n' "$BACKUP" > /root/tgeek-ui-v1.3.0-backup-path
chmod 600 /root/tgeek-ui-v1.3.0-backup-path
echo "配置备份：$BACKUP"
\`\`\`

### 已安装独立 TGEEK Panel 的设备

V1.3.0 已内嵌 Panel。若设备仍单独安装 \`luci-app-tgeek-panel\`，先备份 \`/etc/tgeek-panel\` 和 \`/etc/config/tgeek-panel\`，确认备份可用后再移除独立 Panel，避免文件冲突：

- OpenWrt 24：\`opkg remove luci-app-tgeek-panel\`
- OpenWrt 25：\`apk del luci-app-tgeek-panel\`

不要使用强制覆盖参数。不要删除 \`/etc/tgeek-panel\` 配置目录；安装成功后如有需要，再按备份恢复配置文件。已经安装 V1.2.28 内嵌 UI 的设备无需先卸载旧版 UI，直接按下面步骤升级。

## 1. 在线下载安装（24 / 25 自动识别）

当前仓库公开，可从固定分支匿名下载，无需 GitHub Token。整段复制到 OpenWrt SSH 执行。脚本会：

1. 自动识别 OpenWrt 24.10.x 或 25.12.x，并选择正确的 IPK/APK。
2. 从 V1.3.0 固定分支下载对应主题包和 UI 包。
3. 使用文档内固定 SHA256 校验安装包；OpenWrt 25 还校验公钥 SHA256 并验证 APK 签名。
4. 安装前备份 TGEEK 配置；使用系统原生包管理器升级。
5. 检查无线引擎模式入口，**不会启用新引擎**。

脚本不执行 \`opkg update\` 或 \`apk update\`，不更改软件源。若安装时缺少依赖，原生包管理器可能需要访问设备现有软件源；不要通过忽略依赖或签名的方式强行安装。

\`\`\`sh
(
  set -eu
  umask 077
  . /etc/openwrt_release

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      FORMAT=ipk
      THEME=luci-theme-tgeek_1.3.0-1_all.ipk
      APP=luci-app-tgeek-ui_1.3.0-1_all.ipk
      THEME_SHA=33f28a24d86e28462f2d6f183173b44ec42ae69e98e2761088c7b63fce6f1f10
      APP_SHA=a252ef8d02236dcd993deb2262cf66db486e93c2c88ee38cbaceea2e34e621f3
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.3.0-r1.apk
      APP=luci-app-tgeek-ui-1.3.0-r1.apk
      THEME_SHA=63d508f784a76f9321457bbd3ef318894c21ef9c4795fefa538786768fa84712
      APP_SHA=61555d198c3bcbdf4a21c1fb4f0e9738283bdc5d12e029e763fbd2b043abd64d
      KEY_SHA=e891a8dca1232caa5aade54aed5692779eab6ea78ce13c4f25d0d9747bed15f2
      ;;
    *)
      echo "不支持此系统版本：$DISTRIB_RELEASE"
      exit 1
      ;;
  esac

  command -v "$PM" >/dev/null 2>&1
  if { [ "$PM" = apk ] && apk info -e luci-app-tgeek-panel >/dev/null 2>&1; } ||
     { [ "$PM" = opkg ] && opkg list-installed | grep -q '^luci-app-tgeek-panel '; }; then
    echo "检测到独立 luci-app-tgeek-panel。请先按第 0 节备份并移除独立 Panel。"
    exit 1
  fi

  REPO=yuanyunxing-crypto/tgeek-openwrt-ui
  REF=release/v1.3.0
  BASE="https://raw.githubusercontent.com/$REPO/$REF/release/v1.3.0/$FORMAT"
  WORK="$(mktemp -d /tmp/tgeek-ui-v1.3.0.XXXXXX)"
  cd "$WORK"

  download() {
    name="$1"
    url="$BASE/$name"
    if command -v curl >/dev/null 2>&1; then
      if curl --fail --silent --show-error --location \
        --connect-timeout 15 --max-time 180 -o "$name" "$url"; then
        return 0
      fi
      rm -f "$name"
    fi
    command -v wget >/dev/null 2>&1 || {
      echo "需要 curl 或 wget 下载文件"
      exit 1
    }
    wget -T 180 -O "$name" "$url"
  }

  echo "===== 下载 V1.3.0 安装包 ====="
  download "$THEME"
  download "$APP"
  if [ "$PM" = apk ]; then
    download tgeek-ui-preview.pem
  fi

  echo "===== SHA256 校验 ====="
  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" | sha256sum -c -
  if [ "$PM" = apk ]; then
    printf '%s  %s\n' "$KEY_SHA" tgeek-ui-preview.pem | sha256sum -c -
  fi

  echo "===== 安装前备份 ====="
  BACKUP="/root/tgeek-ui-v1.3.0-preupgrade-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$BACKUP/etc/config"
  chmod 700 "$BACKUP" "$BACKUP/etc" "$BACKUP/etc/config"
  [ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
  for f in /etc/config/tgeek-panel /etc/config/tgeek-pve /etc/config/luci; do
    [ ! -f "$f" ] || cp -p "$f" "$BACKUP/etc/config/"
  done
  printf '%s\n' "$BACKUP" > /root/tgeek-ui-v1.3.0-backup-path
  chmod 600 /root/tgeek-ui-v1.3.0-backup-path
  echo "配置备份：$BACKUP"

  echo "===== 安装 V1.3.0 ====="
  if [ "$PM" = apk ]; then
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.3.0-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.3.0-preview.pem
    apk verify "./$THEME" "./$APP"
    apk add "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  echo "===== 安装结果检查 ====="
  test -x /usr/libexec/tgeek-wireless-engine-mode
  /usr/libexec/tgeek-wireless-engine-mode status
  echo "TGEEK UI V1.3.0 安装完成。临时文件：$WORK"
  echo "无线引擎保持默认关闭；不要执行 enable，先完成实机验证。"
)
\`\`\`

## 1A. 离线上传安装（24 / 25 自动识别）

适用于路由器无法访问 GitHub、下载较慢，或希望先在电脑保存安装文件的场景。离线安装与在线安装使用相同版本包和 SHA256。请保留原始文件名，不要混用不同版本的包、公钥或校验值。

### A. 在电脑上下载对应文件

**OpenWrt 24.10.x（IPK）**

- [主题 IPK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/ipk/luci-theme-tgeek_1.3.0-1_all.ipk)
- [应用 IPK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/ipk/luci-app-tgeek-ui_1.3.0-1_all.ipk)
- [SHA256SUMS](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/ipk/SHA256SUMS)

**OpenWrt 25.12.x（APK）**

- [主题 APK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/apk/luci-theme-tgeek-1.3.0-r1.apk)
- [应用 APK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/apk/luci-app-tgeek-ui-1.3.0-r1.apk)
- [APK 签名公钥](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/apk/tgeek-ui-preview.pem)
- [SHA256SUMS](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/apk/SHA256SUMS)

> 注意：本版本校验文件实际名称是 **SHA256SUMS**，不是 SHA256SUMS-APK。公钥文件必须和本次 V1.3.0 APK 同批下载。不要只复制公钥文件名或执行 chmod；必须先把真实文件下载/上传到路由器。

### B. 上传至 OpenWrt

路由器 SSH 执行：

\`\`\`sh
mkdir -p /tmp/tgeek-ui-v1.3.0
chmod 700 /tmp/tgeek-ui-v1.3.0
\`\`\`

电脑终端进入下载目录后，按系统类型上传。以下示例 LAN 地址为 \`192.168.5.1\`，请按实际地址修改。

OpenWrt 24：

\`\`\`sh
cd ~/Downloads
scp -O luci-theme-tgeek_1.3.0-1_all.ipk luci-app-tgeek-ui_1.3.0-1_all.ipk root@192.168.5.1:/tmp/tgeek-ui-v1.3.0/
\`\`\`

OpenWrt 25：

\`\`\`sh
cd ~/Downloads
scp -O luci-theme-tgeek-1.3.0-r1.apk luci-app-tgeek-ui-1.3.0-r1.apk tgeek-ui-preview.pem root@192.168.5.1:/tmp/tgeek-ui-v1.3.0/
\`\`\`

也可使用支持 SCP/SFTP 的文件传输工具上传。上传后先在路由器检查：

\`\`\`sh
ls -lh /tmp/tgeek-ui-v1.3.0
\`\`\`

确认文件名和数量正确后再继续。

### C. 校验并安装（路由器 SSH）

以下脚本不会下载 TGEEK 安装包，也不会更新软件源。自动识别 24/25，校验固定 SHA256；25 额外校验公钥并验证 APK 签名。

\`\`\`sh
(
  set -eu
  umask 077
  . /etc/openwrt_release
  cd /tmp/tgeek-ui-v1.3.0

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      THEME=luci-theme-tgeek_1.3.0-1_all.ipk
      APP=luci-app-tgeek-ui_1.3.0-1_all.ipk
      THEME_SHA=33f28a24d86e28462f2d6f183173b44ec42ae69e98e2761088c7b63fce6f1f10
      APP_SHA=a252ef8d02236dcd993deb2262cf66db486e93c2c88ee38cbaceea2e34e621f3
      ;;
    25.12.*)
      PM=apk
      THEME=luci-theme-tgeek-1.3.0-r1.apk
      APP=luci-app-tgeek-ui-1.3.0-r1.apk
      THEME_SHA=63d508f784a76f9321457bbd3ef318894c21ef9c4795fefa538786768fa84712
      APP_SHA=61555d198c3bcbdf4a21c1fb4f0e9738283bdc5d12e029e763fbd2b043abd64d
      KEY_SHA=e891a8dca1232caa5aade54aed5692779eab6ea78ce13c4f25d0d9747bed15f2
      ;;
    *)
      echo "不支持此系统版本：$DISTRIB_RELEASE"
      exit 1
      ;;
  esac

  if { [ "$PM" = apk ] && apk info -e luci-app-tgeek-panel >/dev/null 2>&1; } ||
     { [ "$PM" = opkg ] && opkg list-installed | grep -q '^luci-app-tgeek-panel '; }; then
    echo "检测到独立 luci-app-tgeek-panel，请先按第 0 节迁移。"
    exit 1
  fi

  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" | sha256sum -c -

  if [ "$PM" = apk ]; then
    printf '%s  %s\n' "$KEY_SHA" tgeek-ui-preview.pem | sha256sum -c -
  fi

  BACKUP="/root/tgeek-ui-v1.3.0-preupgrade-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$BACKUP/etc/config"
  chmod 700 "$BACKUP" "$BACKUP/etc" "$BACKUP/etc/config"
  [ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
  for f in /etc/config/tgeek-panel /etc/config/tgeek-pve /etc/config/luci; do
    [ ! -f "$f" ] || cp -p "$f" "$BACKUP/etc/config/"
  done
  printf '%s\n' "$BACKUP" > /root/tgeek-ui-v1.3.0-backup-path
  chmod 600 /root/tgeek-ui-v1.3.0-backup-path
  echo "配置备份：$BACKUP"

  if [ "$PM" = apk ]; then
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.3.0-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.3.0-preview.pem
    apk verify "./$THEME" "./$APP"
    apk add --no-network "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  test -x /usr/libexec/tgeek-wireless-engine-mode
  /usr/libexec/tgeek-wireless-engine-mode status
  echo "TGEEK UI V1.3.0 本地安装完成；无线引擎仍保持默认关闭。"
)
\`\`\`

如果 APK 缺少依赖，\`apk add --no-network\` 会停止，不会联网补包。请先准备与当前 OpenWrt 版本和架构匹配的依赖包；不要使用忽略依赖或签名的参数。IPK 若缺少依赖，也应先准备匹配的软件包，不要强制覆盖。

## 2. 启用 TGEEK 主题

安装成功后再执行：

\`\`\`sh
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
\`\`\`

浏览器强制刷新。若要恢复原版主题，见第 5 节。

## 3. 无线引擎模式与安装后检查

V1.3.0 安装后默认保持旧版 AP 采集。只读检查：

\`\`\`sh
/usr/libexec/tgeek-wireless-engine-mode status
\`\`\`

当前阶段不要为了“让新引擎生效”就直接执行 enable。只有在独立测试设备、维护窗口和回退方案都准备好后，才按第四阶段验证计划逐项启用。需要立即回到旧版无线采集时：

\`\`\`sh
/usr/libexec/tgeek-wireless-engine-mode disable
/usr/libexec/tgeek-wireless-engine-mode status
\`\`\`

## 4. 完整回退到正式版 V1.2.28

V1.3.0 的回退目标固定为 **V1.2.28**。回退脚本会先关闭 V1.3.0 无线引擎，再下载 V1.2.28 对应系统包并校验 SHA256；OpenWrt 25 还会校验 V1.2.28 公钥摘要和 APK 签名。回退时会备份当前配置，降级 UI 包并保留 TGEEK/PVE/LuCI 配置，不修改网络、防火墙、DHCP、路由、VLAN、交换机或 PVE 设置。

### 在线获取并执行回退脚本

\`\`\`sh
(
  set -eu
  URL="https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh"
  OUT="/root/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh"
  if command -v curl >/dev/null 2>&1; then
    curl --fail --silent --show-error --location -o "$OUT" "$URL"
  elif command -v wget >/dev/null 2>&1; then
    wget -T 180 -O "$OUT" "$URL"
  else
    echo "需要 curl 或 wget 下载回退脚本"
    exit 1
  fi
  chmod 700 "$OUT"
  sh "$OUT"
)
\`\`\`

也可以先在电脑下载 [V1.3.0 → V1.2.28 回退脚本](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)，通过 SCP 上传到路由器，再执行：

\`\`\`sh
sh /root/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh
\`\`\`

回退完成后检查无线引擎状态并强制刷新浏览器。脚本会保留回退包和配置备份；无需重启 network 或整机。若回退脚本校验失败、下载失败或包管理器拒绝安装，停止操作并保留日志，不要手工删除配置或强制降级。

## 5. 恢复原版主题 / 卸载

先恢复原版 LuCI 主题：

\`\`\`sh
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
\`\`\`

浏览器刷新确认原版 LuCI 正常后，再按系统卸载：

- OpenWrt 24：\`opkg remove luci-app-tgeek-ui luci-theme-tgeek\`
- OpenWrt 25：\`apk del luci-app-tgeek-ui luci-theme-tgeek\`

确认不再需要 V1.3.0 APK 签名后，才可单独删除 \`/etc/apk/keys/tgeek-ui-v1.3.0-preview.pem\)。不要删除其他 APK 公钥，不要清空整个 \`/etc/apk/keys\` 或 \`/tmp\`。卸载前请确保已完成配置备份；卸载不会替用户清理 TGEEK 配置和历史备份。

## 6. 固定版本文件与发布记录

- [V1.3.0 开发预览分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0)
- [OpenWrt 24 IPK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0/ipk)
- [OpenWrt 25 APK、公钥及校验文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0/apk)
- [V1.3.0 Release 页面](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.0)
- [V1.2.28 正式版分支（回退目标）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28)

### 本次构建固定 SHA256

| 平台 | 文件 | SHA256 |
|---|---|---|
| OpenWrt 24 | \`luci-theme-tgeek_1.3.0-1_all.ipk\` | \`33f28a24d86e28462f2d6f183173b44ec42ae69e98e2761088c7b63fce6f1f10\` |
| OpenWrt 24 | \`luci-app-tgeek-ui_1.3.0-1_all.ipk\` | \`a252ef8d02236dcd993deb2262cf66db486e93c2c88ee38cbaceea2e34e621f3\` |
| OpenWrt 25 | \`luci-theme-tgeek-1.3.0-r1.apk\` | \`63d508f784a76f9321457bbd3ef318894c21ef9c4795fefa538786768fa84712\` |
| OpenWrt 25 | \`luci-app-tgeek-ui-1.3.0-r1.apk\` | \`61555d198c3bcbdf4a21c1fb4f0e9738283bdc5d12e029e763fbd2b043abd64d\` |
| OpenWrt 25 | \`tgeek-ui-preview.pem\` | \`e891a8dca1232caa5aade54aed5692779eab6ea78ce13c4f25d0d9747bed15f2\` |

## 7. 兼容性与验证范围

- CI/解析器 fixture 通过不等于硬件兼容认证。
- 已加入 Linksys JNAP、华硕 AiMesh、Xiaomi MiWiFi、TP-Link Omada、H3C SNMP/SSH、锐捷 SSH 等 Provider；各型号、固件及 API 差异仍需实机验证。
- H3C NX54 当前没有可用实机数据，不能据此宣称该型号已完成认证。
- 需要继续完成 AP 单独重启恢复、OpenWrt 单独重启后重新发现、无线终端跨 AP 漫游、交换机物理端口定位、PVE 虚拟网络拓扑隔离回归。
- 新引擎默认关闭，旧版采集仍为默认路径。未完成以上验证前，不把 V1.3.0 标记为生产稳定版。

