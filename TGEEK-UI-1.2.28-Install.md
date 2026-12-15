# TGEEK UI V1.2.28 在线与离线安装及回滚

适用于原版 OpenWrt 24.10.x（IPK）和 25.12.x（APK）。本版在继承 V1.2.27 物理机/PVE 环境识别的基础上，修复通用 AP/AC 采集恢复与失败负缓存问题。两种软件包以本版 CI 构建结果为准，硬盘温度仍取决于设备、驱动及硬盘盒 SMART 透传能力。原生安装目录不变，下载均在 /tmp 下完成。

## V1.2.28 无线采集恢复与回滚保护

- 所有已配置 AP/AC 来源独立采集；单个来源首次失败时进行一次有界重试，不阻塞其他来源。
- 只有结构有效的成功响应更新 last-good 缓存；失败响应不覆盖成功数据，也不会成为 60 秒负缓存。
- Linksys JNAP 的成功响应必须包含有效的 output.devices 表；有效空表与错误响应分开处理。
- 不修改 OpenWrt 网络接口、防火墙、DNS、路由、桥接、VLAN、DHCP 或转发；不改交换机物理端口/FDB/SNMP 和 PVE 拓扑。
- 保留 V1.2.27 原包，并提供 SHA256/签名验证的回滚脚本。AP 型号/固件仍需实机验证。

## 继承 V1.2.27 环境识别与本机硬件采集

- OpenWrt 裸机：依据本机 DMI 与虚拟化标志识别为物理机；CPU 具备 `vmx` / `svm` 能力不会被误判为虚拟机。
- PVE + OpenWrt：即使 CPU 类型设为 `host`，仍依据 QEMU/KVM DMI 或 hypervisor CPUID 标志进入候选识别；PVE 配对仍需认证 Exporter 并唯一匹配来宾身份。
- 物理机不显示 PVE 宿主配对入口，硬件页继续读取 OpenWrt 本机 CPU、内存、磁盘型号与容量；NVMe 温度及 SATA/mSATA SMART 温度按硬件支持情况显示。USB 硬盘盒若不透传 SMART，仍可显示块设备信息但不保证温度。
- 不对 Ubuntu/PVE 宿主机发起扫描，不更改其他服务器、虚拟机或网络配置。

## 0. 已安装独立 Panel 的设备迁移

新版内嵌 TGEEK Panel r51，与独立 Panel 文件冲突。先通过 LAN SSH 备份监控配置（含私密凭据，请勿分享）：

```sh
umask 077
BACKUP=$(mktemp -d /root/tgeek-panel-migration.XXXXXX)
cp -a /etc/tgeek-panel "$BACKUP/"
if [ -f /etc/config/tgeek-panel ]; then
  cp -p /etc/config/tgeek-panel "$BACKUP/tgeek-panel.uci"
  chmod 600 "$BACKUP/tgeek-panel.uci"
fi
echo "$BACKUP"
```

确认备份存在后，25 使用 `apk del luci-app-tgeek-panel`，24 使用 `opkg remove luci-app-tgeek-panel`。不使用强制覆盖。安装新版成功后，将备份的三个 JSON 配置恢复至 `/etc/tgeek-panel/`，保留原权限；如备份中有 tgeek-panel.uci，将其恢复至 /etc/config/tgeek-panel 并 chmod 600；保留原 PVE 配对。不要恢复旧程序文件。若迁移失败，使用 V1.2.27 UI 原包回退；安装前先确保 V1.2.27 回滚脚本及包可下载。已安装旧版 TGEEK UI 不需要先卸载；升级后强制刷新浏览器。

## 1. 在线下载安装（24 / 25 自动识别）

当前仓库公开，可直接从固定发布分支匿名下载，无需 GitHub Token。

通过 LAN SSH 登录测试软路由，整段复制执行。脚本自动识别系统并下载对应实际构建产物，检查固定包摘要及 APK 公钥，使用原生包管理器安装。下载优先使用 curl，失败后使用系统已有 wget；不执行 opkg/apk update，不因第三方软件源暂时不可用而中断 TGEEK 包下载。不改网络配置、软件源或原版 LuCI 文件。

```sh
(
  set -e
  umask 077
  . /etc/openwrt_release

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      FORMAT=ipk
      THEME=luci-theme-tgeek_1.2.28-1_all.ipk
      APP=luci-app-tgeek-ui_1.2.28-1_all.ipk
      THEME_SHA=14ffe6371516fc896bbcfe69d670439ce16374eb78343003c11b9db17df1c465
      APP_SHA=b17d5d95758ca6946306b7f582e5d0c2d3a28780972dbdbeb2684f9c5993a2b7
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.2.28-r1.apk
      APP=luci-app-tgeek-ui-1.2.28-r1.apk
      THEME_SHA=de1b20e114b9d6b0bf4791e0ffa7d085d5736ccd62f36d0c02cb4b6b2e97b0a0
      APP_SHA=0a0539db1f4d693caf41f9e181ab0ec70510f651b68bbb2e9ecb77e978f12377
      ;;
    *) echo "不支持此系统版本: $DISTRIB_RELEASE"; exit 1 ;;
  esac

  command -v "$PM" >/dev/null
  if { [ "$PM" = apk ] && apk info -e luci-app-tgeek-panel; } || { [ "$PM" = opkg ] && opkg list-installed | grep -q '^luci-app-tgeek-panel '; }; then
    echo '检测到独立 Panel，请先按上方迁移说明备份并卸载，再执行安装。'; exit 1
  fi
  WORK=$(mktemp -d /tmp/tgeek-ui-1.2.28.XXXXXX)
  cd "$WORK"
  # 安装前备份 TGEEK 配置和 LuCI 主题选择，供人工恢复。
  BACKUP="/root/tgeek-ui-1.2.28-preupgrade-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$BACKUP/etc/config"
  chmod 700 "$BACKUP" "$BACKUP/etc" "$BACKUP/etc/config"
  [ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
  for f in /etc/config/tgeek-panel /etc/config/tgeek-pve /etc/config/luci; do
    [ ! -f "$f" ] || cp -p "$f" "$BACKUP/etc/config/"
  done
  printf '%s\n' "$BACKUP" > /root/tgeek-ui-1.2.28-backup-path
  chmod 600 /root/tgeek-ui-1.2.28-backup-path
  echo "配置备份：$BACKUP"
  # 固定发布分支，避免 Actions Artifacts 到期。
  REPO=yuanyunxing-crypto/tgeek-openwrt-ui
  REF=release/v1.2.28
  download() {
    url="https://raw.githubusercontent.com/$REPO/$REF/release/v1.2.28/$FORMAT/$1"
    if command -v curl >/dev/null 2>&1; then
      if curl --fail --silent --show-error --location --connect-timeout 15 --max-time 180 -o "$1" "$url"; then
        return 0
      fi
      rm -f "$1"
    fi
    command -v wget >/dev/null 2>&1 || { echo '需要 curl 或 wget 才能下载'; exit 1; }
    wget -T 180 -O "$1" "$url"
  }
  download "$THEME"
  download "$APP"
  if [ "$PM" = apk ]; then
    download tgeek-ui-preview.pem
  fi

  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" |
    sha256sum -c -

  if [ "$PM" = apk ]; then
    printf '%s\n' 'c0d1c5e8a0606f9b8a2696dd016f5a09a034c456f60e6bad8ec7894a2f61d019  tgeek-ui-preview.pem' | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem
    apk verify "./$THEME" "./$APP"
    apk add "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  # 检查环境识别与本机硬件采集组件，不发起网络请求。\n  test -x /usr/libexec/tgeek-pve-environment\n  test -x /usr/libexec/tgeek-panel-hardware\n  test -x /usr/libexec/tgeek-panel-disks\n  echo "部署环境识别：$(/usr/libexec/tgeek-pve-environment)"\n\n  # 检查实际安装的新版后端及备用版本列表，不发起网络请求。
  test -r /usr/libexec/tgeek-mosdns-releases.py
  test -x /usr/libexec/tgeek-ui-apps
  /usr/libexec/tgeek-ui-apps mosdns-local-list
  echo "MosDNS 本地版本查询通过"
  test -r /usr/libexec/tgeek-switch-rates.py
  grep -q 'TGEEK_SWITCH_SAMPLE' /usr/libexec/tgeek-panel-rates
  grep -q 'SNMP端口实测' /www/luci-static/resources/tgeek/panel.js
  echo "交换机终端速率模块文件检查通过"
  grep -q 'linksys_diagnostics' /usr/share/tgeek-panel/topology-ap.lua
  grep -q 'GetNodesWirelessNetworkConnections' /usr/libexec/tgeek-topology-wireless.lua
  grep -q 'h3c-magic' /usr/share/tgeek-panel/wireless-config.lua
  echo "无线识别兼容性模块文件检查通过"
  grep -q 'last-known-good' /usr/libexec/tgeek-topology-wireless.lua
  grep -q 'timeout 10 lua /usr/libexec/tgeek-topology-wireless.lua' /usr/libexec/tgeek-topology-collect
  echo "AP 采集恢复与负缓存修复检查通过"
  echo "TGEEK UI 1.2.28 安装完成，临时文件位于 $WORK"
)
```

仅在信任此构建发布者后运行：APK 会导入经过固定 SHA256 校验的 Preview 公钥。不会绕过签名验证。安装包已同时保存在仓库固定版本目录的 release 分支，在线安装锁定发布分支及 SHA256，不依赖 Actions 产物的保留期限。当前公开仓库无需令牌；若未来转为私有，需改用认证下载。

## 1A. 离线上传安装（24 / 25 自动识别）

适用于路由器不能访问 GitHub、下载缓慢或希望提前保存安装包的场景。在线安装仍可使用第 1 节。两种方式使用完全相同的发布包。首次安装若缺少依赖，需提前准备与系统版本、架构一致的官方依赖包；完全断网时不能自动补齐。已有 TGEEK UI 的覆盖升级通常更适合此方式。独立 Panel 用户先完成第 0 节迁移。

### A. 在电脑上下载安装文件

| OpenWrt 24.10.x（IPK） | OpenWrt 25.12.x（APK） |
| --- | --- |
| [主题 IPK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.2.28/release/v1.2.28/ipk/luci-theme-tgeek_1.2.28-1_all.ipk) | [主题 APK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.2.28/release/v1.2.28/apk/luci-theme-tgeek-1.2.28-r1.apk) |
| [应用 IPK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.2.28/release/v1.2.28/ipk/luci-app-tgeek-ui_1.2.28-1_all.ipk) | [应用 APK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.2.28/release/v1.2.28/apk/luci-app-tgeek-ui-1.2.28-r1.apk) |
| [SHA256SUMS-IPK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.2.28/release/v1.2.28/ipk/SHA256SUMS-IPK)（备用校验） | [SHA256SUMS-APK](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.2.28/release/v1.2.28/apk/SHA256SUMS-APK)（备用校验） |
| 无需额外公钥 | [APK 签名公钥](https://raw.githubusercontent.com/yuanyunxing-crypto/tgeek-openwrt-ui/release/v1.2.28/release/v1.2.28/apk/tgeek-ui-preview.pem)（必需） |

保留原始文件名，不要混用不同版本的包或公钥。仅在信任此发布者后安装。

### B. 上传至 OpenWrt

通过 LAN SSH 创建临时目录：

```sh
mkdir -p /tmp/tgeek-ui-1.2.28
chmod 700 /tmp/tgeek-ui-1.2.28
```

使用已支持 SCP/SFTP 的文件传输工具将对应文件上传至该目录。Mac 终端也可直接使用以下命令（示例 LAN IP 为 192.168.2.1，请替换为实际地址；先进入电脑下载目录）：

OpenWrt 24：

```sh
cd ~/Downloads
scp -O luci-theme-tgeek_1.2.28-1_all.ipk luci-app-tgeek-ui_1.2.28-1_all.ipk root@192.168.2.1:/tmp/tgeek-ui-1.2.28/
```

OpenWrt 25：

```sh
cd ~/Downloads
scp -O luci-theme-tgeek-1.2.28-r1.apk luci-app-tgeek-ui-1.2.28-r1.apk tgeek-ui-preview.pem root@192.168.2.1:/tmp/tgeek-ui-1.2.28/
```

### C. 校验并安装（路由器 SSH）

以下脚本自动识别 24/25，使用与在线安装相同的固定 SHA256，APK 保留签名验证，不执行软件源更新。APK 禁止网络下载；IPK 使用本地包安装，若缺少依赖可能尝试访问已配置软件源，完全离线时须先准备依赖。不要使用强制忽略依赖或签名的参数。

```sh
(
  set -e
  umask 077
  . /etc/openwrt_release

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      FORMAT=ipk
      THEME=luci-theme-tgeek_1.2.28-1_all.ipk
      APP=luci-app-tgeek-ui_1.2.28-1_all.ipk
      THEME_SHA=14ffe6371516fc896bbcfe69d670439ce16374eb78343003c11b9db17df1c465
      APP_SHA=b17d5d95758ca6946306b7f582e5d0c2d3a28780972dbdbeb2684f9c5993a2b7
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.2.28-r1.apk
      APP=luci-app-tgeek-ui-1.2.28-r1.apk
      THEME_SHA=de1b20e114b9d6b0bf4791e0ffa7d085d5736ccd62f36d0c02cb4b6b2e97b0a0
      APP_SHA=0a0539db1f4d693caf41f9e181ab0ec70510f651b68bbb2e9ecb77e978f12377
      ;;
    *) echo "不支持此系统版本: $DISTRIB_RELEASE"; exit 1 ;;
  esac

  command -v "$PM" >/dev/null
  if { [ "$PM" = apk ] && apk info -e luci-app-tgeek-panel; } || { [ "$PM" = opkg ] && opkg list-installed | grep -q '^luci-app-tgeek-panel '; }; then
    echo '检测到独立 Panel，请先按上方迁移说明备份并卸载，再执行安装。'; exit 1
  fi
  cd /tmp/tgeek-ui-1.2.28
  # 安装前备份 TGEEK 配置和 LuCI 主题选择，供人工恢复。
  BACKUP="/root/tgeek-ui-1.2.28-preupgrade-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$BACKUP/etc/config"
  chmod 700 "$BACKUP" "$BACKUP/etc" "$BACKUP/etc/config"
  [ ! -d /etc/tgeek-panel ] || cp -a /etc/tgeek-panel "$BACKUP/etc/"
  for f in /etc/config/tgeek-panel /etc/config/tgeek-pve /etc/config/luci; do
    [ ! -f "$f" ] || cp -p "$f" "$BACKUP/etc/config/"
  done
  printf '%s\n' "$BACKUP" > /root/tgeek-ui-1.2.28-backup-path
  chmod 600 /root/tgeek-ui-1.2.28-backup-path
  echo "配置备份：$BACKUP"
  # 仅使用已上传文件，不更新软件索引，不下载 TGEEK 包。
  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" |
    sha256sum -c -

  if [ "$PM" = apk ]; then
    printf '%s\n' 'c0d1c5e8a0606f9b8a2696dd016f5a09a034c456f60e6bad8ec7894a2f61d019  tgeek-ui-preview.pem' | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem
    apk verify "./$THEME" "./$APP"
    apk add --no-network "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  # 检查实际安装的新版后端及备用版本列表，不发起网络请求。
  test -r /usr/libexec/tgeek-mosdns-releases.py
  test -x /usr/libexec/tgeek-ui-apps
  /usr/libexec/tgeek-ui-apps mosdns-local-list
  echo "MosDNS 本地版本查询通过"
  test -r /usr/libexec/tgeek-switch-rates.py
  grep -q 'TGEEK_SWITCH_SAMPLE' /usr/libexec/tgeek-panel-rates
  grep -q 'SNMP端口实测' /www/luci-static/resources/tgeek/panel.js
  echo "交换机终端速率模块文件检查通过"
  grep -q 'linksys_diagnostics' /usr/share/tgeek-panel/topology-ap.lua
  grep -q 'GetNodesWirelessNetworkConnections' /usr/libexec/tgeek-topology-wireless.lua
  grep -q 'h3c-magic' /usr/share/tgeek-panel/wireless-config.lua
  echo "无线识别兼容性模块文件检查通过"
  test -r /usr/libexec/tgeek-topology-wireless.lua
grep -q 'last-known-good' /usr/libexec/tgeek-topology-wireless.lua
echo "AP 采集恢复模块检查通过"
echo "TGEEK UI 本地安装完成"
)
```

安装成功后按第 2 节启用主题并刷新浏览器。无需先卸载旧版 TGEEK UI 或重启路由器。离线流程尚待实机验证。

## 1B. 紧急回滚到 V1.2.27

升级前安装脚本会将 `/etc/tgeek-panel`、`/etc/config/tgeek-panel`、`/etc/config/tgeek-pve`（如存在）及 `/etc/config/luci` 备份到 `/root/tgeek-ui-1.2.28-preupgrade-*`。回滚脚本会恢复 TGEEK Panel/AP/交换机/PVE 配置到升级前备份状态，并仅重新设置 LuCI 的 TGEEK 主题选择；升级后新增的 TGEEK 配置会被回滚覆盖，请先另行备份。

如果升级后拓扑或 AP 采集出现回归，通过 LAN SSH 执行：

```sh
sh /root/TGEEK-UI-1.2.28-Rollback.sh
```

脚本从固定 `release/v1.2.27` 下载原主题与应用包，校验固定 SHA256；OpenWrt 25 另外校验旧版 Preview 公钥并验证 APK 签名，OpenWrt 25 通过先卸载两项 TGEEK UI 包、再安装已验证的旧版 APK 实现回退（apk-tools 没有通用的 `--force-downgrade` 选项）；OpenWrt 24 使用 opkg 的 `--force-downgrade`。不会执行 `apk update`/`opkg update`，不会重启 network，不修改防火墙、交换机或 PVE 配置。回滚下载文件与安装前备份均保留。若脚本文件未随安装文档保存，可从本仓库 `TGEEK-UI-1.2.28-Rollback.sh` 获取。

## 2. 启用主题

确认安装成功后执行：

```sh
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
```

浏览器强制刷新。硬件监控入口：状态 → 系统总览；网络 → 网络拓扑、终端设备、网络接口与流量；应用 → 应用中心；仓库（或系统 → 软件下载）。主题安装不自动安装应用，第三方安装文件暂存 /tmp/tgeek-apps/。部分网络补丁、内核模块及未验证组合包仅下载暂存。

## 3. 恢复原版 / 卸载

```sh
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
```

刷新确认正常后，24 使用 opkg remove luci-app-tgeek-ui luci-theme-tgeek，25 使用 apk del luci-app-tgeek-ui luci-theme-tgeek。确认不再需要该签名后才删除 /etc/apk/keys/tgeek-ui-v1.2.28-preview.pem。无需重启路由器，不清理其他公钥或整个 /tmp。

旧 COMPLETE 方案曾可能覆盖原生文件，已安装旧方案的设备先核对原生文件状态，勿直接覆盖升级。

## 4. 正式发布与备用下载

- [V1.2.28 发布分支](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28)
- [固定 APK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28/release/v1.2.28/apk)
- [固定 IPK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.28/release/v1.2.28/ipk)
- [成功构建日志](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/49463353401)

IPK/APK 文件和公钥已核对 SHA256，实机兼容性仍待测试。独立 Panel 不再作为应用安装项，其余第三方组合包仍有仅暂存的限制。

## PVE 宿主配对

[PVE Exporter 1.4.2 安装与配对流程](TGEEK-UI-PVE-Install.md)。配对入口：系统 → TGEEK UI 设置 → PVE 宿主配对。已有正常配对直接沿用，无需独立 Panel 或重新生成 Token。网页配对失败时记录页面显示的阶段和错误信息，不发送 Token。升级后可执行以下只读命令验证：

```sh
sh /usr/libexec/tgeek-pve-environment
ls -l /usr/libexec/rpcd/tgeek-pve-pair
ubus call tgeek-pve-pair status
```

若 RPC 仍未注册，可在可信 LAN SSH 执行 `/etc/init.d/rpcd restart`（可能需要重新登录 LuCI），再检查状态。不输出或重新生成 Token。

## V1.2.28 更新：终端列表表头与详情收纳

- 独立终端页新增自适应固定表头：设备名称 / IP、状态、实时下载、实时上传、累计收发、MAC 地址。
- 速率来源、后台样本年龄默认隐藏，展开单台设备详情后显示，仍随原心跳更新。
- 保留 V1.2.25 的 SNMP 采集逻辑、拓扑和其他功能。实机视觉待验证。

### 继承 V1.2.25 的功能

- 修复终端页面后加载的四列样式覆盖；宽屏同行显示设备、IP、状态、上下行、来源、累计及 MAC，窄屏自动收纳。
- SNMP 接口数据拆分为必要 OID 列读取，避免完整 IF-MIB 表超时；保留 Counter64 两次有效样本。
- ifHighSpeed 返回零时尝试 ifSpeed，均未知则不虚构协商速率；六段 Q-FDB 索引仅在经典 FDB 完全佐证时兼容。
- 原 AP、共享端口、上联排除与其他功能保持不变；实机效果待验证。

### 继承 V1.2.24 的功能

- 网络拓扑：按实际分支可用空间自动多列或单列；保留连接证据、父子关系、折叠与默认缩放。
- 终端设备：折叠箭头同行，速率来源合并显示，宽屏增加 MAC 与累计收发，窄屏自适应；原统计与刷新不变。
- NX54 管理诊断入口及无需密码的表单修复；交换机 Web 动态 MAC 表兼容 H3C、Cisco 及标准格式。等价格式转换不会更新旧表时间戳，重新核对后可明确刷新。保留原有 SNMP。

### 继承 V1.2.23 的功能

- 管理型交换机复用现有 SNMP v2c/v3 配置。人工确认终端端口不再必填；已知 LAN MAC 与新鲜 FDB 唯一映射、双向 Counter64 及连续有效样本可生成候选端口关联速率，不等于单终端独立计数。人工确认端口仍可使用。共享端口、AP、无线终端、上联及冲突不分配端口流量，异常沿用旧统计。
- 打开「网络 → 终端设备」启动原有独立后台采集，仍每 10 秒尝试一次；普通 snmpwalk 单次超时 3 秒、批量 1.8 秒，原拓扑采集时让行、单实例、不新增定时任务。保留原 WAN/LAN、CPU、前端刷新和累计流量口径。
- 修正 AP 上联和共享 FDB 分组的归属边界。明确当前无线关联优先；临时缺少 AP 客户端记录时保留历史证据，不凭 FDB 推断为有线或 Wi-Fi。已知 AP 端口下无关联终端显示接入待辨。
- Linksys MX5300 / Velop：兼容 JNAP MAC 及当前连接类型字段，缺少父级但存在无线证据时保留 Wi-Fi、AP 待定位；未知类型只记录诊断。原有 60 秒缓存周期内补充一次只读 GetNodesWirelessNetworkConnections；仅采用时间戳经校验的近 90 秒站点记录（epoch / ISO 8601），不执行 Refresh 或 Set 请求。接口未支持或记录过期时沿用原路径。
- H3C Magic NX54：无线识别 → 添加连接 → 本机 API → H3C Magic NX54（管理诊断，实验）。仅验证配置的 Web 管理地址，不发送或保存密码。NX54 原厂无线客户端 API 尚未确认，不能自动识别其无线客户端；企业 H3C AC/AP 继续使用原有 SNMP/SSH。其他品牌不变。
- 诊断仅保存在 RAM；交换机读取阶段见 /tmp/tgeek-panel/traffic/switch-diagnostics.json，领势缓存 /var/run/tgeek-topology/wireless-*.json 中的 linksys_diagnostics / linksys_pending_clients。不要公开完整配置或凭据。
- 保留 PVE Exporter 1.4.2、原拓扑关联逻辑、物理及虚拟网卡、MosDNS、Nikki、DNS 和应用中心。MX5300、NX54 及具体交换机实机验证仍待完成。保留 V1.2.24 及历史版本回退。

### 升级后验证（只读）

先打开终端设备页面，再检查：

```sh
cat /tmp/tgeek-panel/traffic/switch-diagnostics.json
cat /tmp/tgeek-panel/traffic/switch.snapshot
```

重新进入网络拓扑，等待已有缓存刷新。检查领势客户端诊断：

```sh
python3 - <<'PY'
import glob,json
for p in glob.glob('/var/run/tgeek-topology/wireless-*.json'):
    with open(p) as f: d=json.load(f)
    if d.get('source')=='Linksys 本机 JNAP':
        print(json.dumps(d.get('linksys_diagnostics',{}),ensure_ascii=False))
        print('clients:',len(d.get('clients',[])))
PY
```

如未取得新速率或无线记录，保留原统计，检查上述诊断；不关闭流量卸载，不修改交换机端口配置。

## PassWall 快速添加示例

1. 仓库 → 自定义应用 → 快速添加 PassWall。如果尚未添加配套源，点击配置配套源进入预填表单。已有 GitHub Release 登记可保留，不等于原生源。
2. 获取并独立核对发布者签名公钥摘要，保存来源后在软件源管理点击启用并更新。查看任务日志；如失败，不使用强制忽略签名或依赖参数。
3. 返回自定义应用 → 快速添加 PassWall，确认适用系统、架构和包名后保存。已有同 ID 应用会进入编辑页；若旧记录绑定了 GitHub 下载来源，请手动切换至 PassWall 配套原生源。
4. 点击安装，先检查本地软件索引，再进行原生包管理器依赖预检。若本地索引缺少软件包，请先更新源列表后重试。已有 Nikki/MosDNS 时不要同时启用冲突的透明代理及 DNS 接管。

参考：[PassWall 配套仓库](https://github.com/moetayuko/openwrt-passwall-build)。配套来源实际可用包取决于第三方仓库；公钥摘要获取不能独立证明发布者身份。



## 回退至 V1.2.25

先通过可信 LAN SSH 备份 /etc/tgeek-panel、/etc/config/tgeek-panel（如存在）和 /etc/tgeek-ui（如存在）。打开 [V1.2.25 固定安装文档](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.2.25/TGEEK-UI-1.2.25-Install.md)，保留旧版 REF、摘要及签名校验。OpenWrt 24 将最后安装命令改为 opkg install --force-downgrade；OpenWrt 25 显式安装两个旧版 APK，若依赖求解拒绝则停止排查，不绕过签名或依赖。无需重置路由器。实机回退待验证。

[本版更新说明](native-ui/UI-FIX-1.2.28.md) · [V1.2.28 回滚脚本](TGEEK-UI-1.2.28-Rollback.sh)
