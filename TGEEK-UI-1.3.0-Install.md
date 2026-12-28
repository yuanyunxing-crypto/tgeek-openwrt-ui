# TGEEK UI V1.3.0 正式版在线与离线安装及回退

> 历史提示：V1.3.0 之前的 TGEEK UI 发布包已停止提供，本文提到的 V1.2.28 回退下载链接不再可用。请使用现存正式版本及对应安装手册。

> **正式发布版。** V1.3.0 以正式版 V1.2.28 为开发基线，包含独立无线引擎及品牌 Provider。UI 与原有功能已完成自动化回归；用户已在 Tgeek 与 JaminHome 两台 OpenWrt 设备上实际启用独立无线引擎，状态均为 `mode=v1.3.0`。新安装默认仍采用保守模式，升级不会擅自改变设备当前的引擎开关状态。各品牌 AP、不同固件及交换机型号仍按具体型号记录验证结果，不能将两台路由器的通过结果扩大解释为所有品牌/型号均已认证。完整回退目标为 V1.2.28。

适用系统：
- OpenWrt 24.10.x：IPK（主题 + UI）。
- OpenWrt 25.12.x：APK（主题 + UI，使用 V1.3.0 配套正式版公钥签名）。

安装包固定保存在 `release/v1.3.0` 分支的版本目录，不依赖 GitHub Actions 临时构建产物。以下步骤不修改原版 OpenWrt 网络、防火墙、DNS、DHCP、路由、VLAN、交换机或 PVE 配置。

## 0. 安装前检查与备份

通过可信 LAN SSH 登录 OpenWrt，先确认系统版本、架构和磁盘空间：

```sh
cat /etc/openwrt_release
ubus call system board
df -h /overlay /tmp
```

备份 TGEEK 配置及 LuCI 主题选择。备份可能包含 AP 凭据和 PVE Token，只保留在路由器本机，不要上传或粘贴到聊天：

```sh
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
```

### 已安装独立 TGEEK Panel 的设备

V1.3.0 已内嵌 Panel。若设备仍单独安装 `luci-app-tgeek-panel`，先备份 `/etc/tgeek-panel` 和 `/etc/config/tgeek-panel`，确认备份可用后再移除独立 Panel，避免文件冲突：

- OpenWrt 24：`opkg remove luci-app-tgeek-panel`
- OpenWrt 25：`apk del luci-app-tgeek-panel`

不要使用强制覆盖参数。不要删除 `/etc/tgeek-panel` 配置目录；安装成功后如有需要，再按备份恢复配置文件。已经安装 V1.2.28 内嵌 UI 的设备无需先卸载旧版 UI，直接按下面步骤升级。

## 1. 在线下载安装（24 / 25 自动识别）

当前仓库公开，可从固定分支匿名下载，无需 GitHub Token。整段复制到 OpenWrt SSH 执行。脚本会：

1. 自动识别 OpenWrt 24.10.x 或 25.12.x，并选择正确的 IPK/APK。
2. 从 V1.3.0 固定分支下载对应主题包和 UI 包。
3. 使用同批次 `SHA256SUMS` 校验安装包和公钥；OpenWrt 25 还验证 APK 签名。
4. 安装前备份 TGEEK 配置；使用系统原生包管理器升级。
5. 检查无线引擎模式入口，**不会自动开启或关闭引擎**；首次安装默认关闭，升级时保留原有状态。

脚本不执行 `opkg update` 或 `apk update`，不更改软件源。若安装时缺少依赖，原生包管理器可能需要访问设备现有软件源；不要通过忽略依赖或签名的方式强行安装。

```sh
(
  set -eu
  umask 077
  . /etc/openwrt_release

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      FORMAT=ipk
      THEME=luci-theme-tgeek_1.3.0-2_all.ipk
      APP=luci-app-tgeek-ui_1.3.0-2_all.ipk
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.3.0-r2.apk
      APP=luci-app-tgeek-ui-1.3.0-r2.apk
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
  download SHA256SUMS
  if [ "$PM" = apk ]; then
    download tgeek-ui-release.pem
  fi

  echo "===== SHA256 校验 ====="
  sha256sum -c SHA256SUMS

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
    cp tgeek-ui-release.pem /etc/apk/keys/tgeek-ui-v1.3.0-release.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.3.0-release.pem
    apk verify "./$THEME" "./$APP"
    apk add "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  echo "===== 安装结果检查 ====="
  test -x /usr/libexec/tgeek-wireless-engine-mode
  /usr/libexec/tgeek-wireless-engine-mode status
  echo "TGEEK UI V1.3.0 安装完成。临时文件：$WORK"
  echo "无线引擎状态保持安装前设置；首次安装默认关闭，升级不会擅自关闭已启用的引擎。"
)
```

## 1A. 离线上传安装（24 / 25 自动识别）

适用于路由器无法访问 GitHub、下载较慢，或希望先在电脑保存安装文件的场景。离线安装与在线安装使用相同版本包和 SHA256。请保留原始文件名，不要混用不同版本的包、公钥或校验值。

### A. 在电脑上下载对应文件

**OpenWrt 24.10.x（IPK）**

- [主题 IPK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/ipk/luci-theme-tgeek_1.3.0-2_all.ipk)
- [应用 IPK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/ipk/luci-app-tgeek-ui_1.3.0-2_all.ipk)
- [SHA256SUMS](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/ipk/SHA256SUMS)

**OpenWrt 25.12.x（APK）**

- [主题 APK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/apk/luci-theme-tgeek-1.3.0-r2.apk)
- [应用 APK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/apk/luci-app-tgeek-ui-1.3.0-r2.apk)
- [APK 签名公钥](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/apk/tgeek-ui-release.pem)
- [SHA256SUMS](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/release/v1.3.0/apk/SHA256SUMS)

> 注意：本版本校验文件实际名称是 **SHA256SUMS**，不是 SHA256SUMS-APK。公钥文件必须和本次 V1.3.0 APK 同批下载。不要只复制公钥文件名或执行 chmod；必须先把真实文件下载/上传到路由器。

### B. 上传至 OpenWrt

路由器 SSH 执行：

```sh
mkdir -p /tmp/tgeek-ui-v1.3.0
chmod 700 /tmp/tgeek-ui-v1.3.0
```

电脑终端进入下载目录后，按系统类型上传。以下示例 LAN 地址为 `192.168.5.1`，请按实际地址修改。

OpenWrt 24：

```sh
cd ~/Downloads
scp -O luci-theme-tgeek_1.3.0-2_all.ipk luci-app-tgeek-ui_1.3.0-2_all.ipk SHA256SUMS root@192.168.5.1:/tmp/tgeek-ui-v1.3.0/
```

OpenWrt 25：

```sh
cd ~/Downloads
scp -O luci-theme-tgeek-1.3.0-r2.apk luci-app-tgeek-ui-1.3.0-r2.apk tgeek-ui-release.pem SHA256SUMS root@192.168.5.1:/tmp/tgeek-ui-v1.3.0/
```

也可使用支持 SCP/SFTP 的文件传输工具上传。上传后先在路由器检查：

```sh
ls -lh /tmp/tgeek-ui-v1.3.0
```

确认文件名和数量正确后再继续。

### C. 校验并安装（路由器 SSH）

以下脚本不会下载 TGEEK 安装包，也不会更新软件源。自动识别 24/25，按同批次 `SHA256SUMS` 校验文件；25 额外验证 APK 签名。

```sh
(
  set -eu
  umask 077
  . /etc/openwrt_release
  cd /tmp/tgeek-ui-v1.3.0

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      THEME=luci-theme-tgeek_1.3.0-2_all.ipk
      APP=luci-app-tgeek-ui_1.3.0-2_all.ipk
      ;;
    25.12.*)
      PM=apk
      THEME=luci-theme-tgeek-1.3.0-r2.apk
      APP=luci-app-tgeek-ui-1.3.0-r2.apk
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

  sha256sum -c SHA256SUMS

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
    cp tgeek-ui-release.pem /etc/apk/keys/tgeek-ui-v1.3.0-release.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.3.0-release.pem
    apk verify "./$THEME" "./$APP"
    apk add --no-network "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  test -x /usr/libexec/tgeek-wireless-engine-mode
  /usr/libexec/tgeek-wireless-engine-mode status
  echo "TGEEK UI V1.3.0 本地安装完成；无线引擎状态保持安装前设置。"
)
```

如果 APK 缺少依赖，`apk add --no-network` 会停止，不会联网补包。请先准备与当前 OpenWrt 版本和架构匹配的依赖包；不要使用忽略依赖或签名的参数。IPK 若缺少依赖，也应先准备匹配的软件包，不要强制覆盖。

## 2. 启用 TGEEK 主题

安装成功后再执行：

```sh
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
```

浏览器强制刷新。若要恢复原版主题，见第 5 节。

## 3. 无线引擎模式与安装后检查

首次安装默认保持旧版 AP 采集；升级时不会改动已有的引擎启用标记。只读检查：

```sh
/usr/libexec/tgeek-wireless-engine-mode status
```

`mode=v1.3.0` 表示独立无线引擎已启用；`mode=legacy` 表示使用旧版采集。Tgeek 与 JaminHome 两台设备已实测返回 `mode=v1.3.0`。首次部署时如需启用新引擎，应先备份并确认回退路径；需要恢复旧版无线采集时：

```sh
/usr/libexec/tgeek-wireless-engine-mode disable
/usr/libexec/tgeek-wireless-engine-mode status
```

## 4. 完整回退到正式版 V1.2.28

V1.3.0 的回退目标固定为 **V1.2.28**。回退脚本会先关闭 V1.3.0 无线引擎，再下载 V1.2.28 对应系统包并校验 SHA256；OpenWrt 25 还会校验 V1.2.28 公钥摘要和 APK 签名。回退时会备份当前配置，降级 UI 包并保留 TGEEK/PVE/LuCI 配置，不修改网络、防火墙、DHCP、路由、VLAN、交换机或 PVE 设置。

### 在线获取并执行回退脚本

```sh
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
```

也可以先在电脑下载 [V1.3.0 → V1.2.28 回退脚本](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.3.0/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh)，通过 SCP 上传到路由器，再执行：

```sh
sh /root/TGEEK-UI-V1.3.0-Rollback-to-V1.2.28.sh
```

回退完成后检查无线引擎状态并强制刷新浏览器。脚本会保留回退包和配置备份；无需重启 network 或整机。若回退脚本校验失败、下载失败或包管理器拒绝安装，停止操作并保留日志，不要手工删除配置或强制降级。

## 5. 恢复原版主题 / 卸载

先恢复原版 LuCI 主题：

```sh
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
```

浏览器刷新确认原版 LuCI 正常后，再按系统卸载：

- OpenWrt 24：`opkg remove luci-app-tgeek-ui luci-theme-tgeek`
- OpenWrt 25：`apk del luci-app-tgeek-ui luci-theme-tgeek`

确认不再需要 V1.3.0 APK 签名后，才可单独删除 `/etc/apk/keys/tgeek-ui-v1.3.0-release.pem`。不要删除其他 APK 公钥，不要清空整个 `/etc/apk/keys` 或 `/tmp`。卸载前请确保已完成配置备份；卸载不会替用户清理 TGEEK 配置和历史备份。

## 6. 固定版本文件与发布记录

- [V1.3.0 正式发布分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0)
- [OpenWrt 24 IPK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0/ipk)
- [OpenWrt 25 APK、公钥及校验文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.3.0/apk)
- [V1.3.0 Release 页面](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.3.0)
- [V1.2.28 回退包（保存在 V1.3.0 分支）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.3.0/release/v1.2.28)

### 本次正式构建 SHA256

下载对应目录中的 `SHA256SUMS`，安装前执行 `sha256sum -c SHA256SUMS`。Release 附件另提供 `SHA256SUMS-IPK` 和 `SHA256SUMS-APK`。

| 平台 | 文件 | SHA256 |
|---|---|---|
| OpenWrt 24 | `luci-theme-tgeek_1.3.0-2_all.ipk` | `a5e66a587b021d1435ac85cfa43ea05a93916241822036b54c5409add2546e9c` |
| OpenWrt 24 | `luci-app-tgeek-ui_1.3.0-2_all.ipk` | `39365955de7a37890db0eb709c0bddc2b962a242130729c669e2a4179160bf56` |
| OpenWrt 25 | `luci-theme-tgeek-1.3.0-r2.apk` | `e8bbd8fc06ffcd7d5786a1393c5b57c5b70d75bb280c3a295eafe646d3c33620` |
| OpenWrt 25 | `luci-app-tgeek-ui-1.3.0-r2.apk` | `178d192eed3b69adb08b9c19eb3d95e849ffbe041654c97f2bb71e9e3284981f` |
| OpenWrt 25 | `tgeek-ui-release.pem（APK 公钥）` | `ab9e12b00ee65014e83420df843d1c49ad2ee7155321f44e734c3efa991fa572` |

## 7. 兼容性与验证范围

- CI/解析器 fixture 通过不等于硬件兼容认证。
- 已加入 Linksys JNAP、华硕 AiMesh、Xiaomi MiWiFi、TP-Link Omada、H3C SNMP/SSH、锐捷 SSH 等 Provider；各型号、固件及 API 差异仍需实机验证。
- H3C NX54 当前没有可用实机数据，不能据此宣称该型号已完成认证。
- 需要继续完成 AP 单独重启恢复、OpenWrt 单独重启后重新发现、无线终端跨 AP 漫游、交换机物理端口定位、PVE 虚拟网络拓扑隔离回归。
- V1.3.0 是正式发布版本。新安装默认关闭无线引擎；升级时保留原有模式。Tgeek 与 JaminHome 已实际运行 `mode=v1.3.0`。其他品牌/型号及尚未完成的拓扑、重启、漫游测试仍按矩阵逐项标注，不以通用 Provider 存在代替硬件认证。


