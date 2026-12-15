# TGEEK UI V1.2.22 在线与离线安装

适用于原版 OpenWrt 24.10.x（IPK）和 25.12.x（APK）。两种软件包已构建成功，尚待软路由实机验证。原生安装目录不变，下载均在 /tmp 下完成。

## 0. 已安装独立 Panel 的设备迁移

新版内嵌 r50，与独立 Panel 文件冲突。先通过 LAN SSH 备份监控配置（含私密凭据，请勿分享）：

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

确认备份存在后，25 使用 `apk del luci-app-tgeek-panel`，24 使用 `opkg remove luci-app-tgeek-panel`。不使用强制覆盖。安装新版成功后，将备份的三个 JSON 配置恢复至 `/etc/tgeek-panel/`，保留原权限；如备份中有 tgeek-panel.uci，将其恢复至 /etc/config/tgeek-panel 并 chmod 600；保留原 PVE 配对。不要恢复旧程序文件。若迁移失败，可以用原 r50 包回退。先确保有旧安装包再卸载。已安装旧版 TGEEK UI 不需要先卸载；升级后强制刷新浏览器。

## 1. 在线下载安装（24 / 25 自动识别）

当前仓库公开，可直接从固定发布分支匿名下载，无需 GitHub Token。

通过 LAN SSH 登录测试软路由，整段复制执行。脚本自动识别系统并下载对应实际构建产物，检查固定包摘要及 APK 公钥，使用原生包管理器安装。缺少 curl 时从当前官方软件源安装所需工具。不改网络配置、软件源或原版 LuCI 文件。

```sh
(
  set -e
  umask 077
  . /etc/openwrt_release

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      FORMAT=ipk
      THEME=luci-theme-tgeek_1.2.22-1_all.ipk
      APP=luci-app-tgeek-ui_1.2.22-1_all.ipk
      THEME_SHA=34594d26b8bd921f568effb17cc5af54d8c9a54f206a488bf4454ced9cc4422b
      APP_SHA=849f458395f5d5498780195bd365df3556bd9e32dec5ab71b8ec969958b7af1b
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.2.22-r1.apk
      APP=luci-app-tgeek-ui-1.2.22-r1.apk
      THEME_SHA=8e84e7959fa0e5f55e6cdc1586e66fd36a3f6fe081442b35687abae99a62b8b7
      APP_SHA=18ed8fe2f47e163d5e4eb12d203918bf676c7942b8584c149e177f1fc5c501f8
      ;;
    *) echo "不支持此系统版本: $DISTRIB_RELEASE"; exit 1 ;;
  esac

  command -v "$PM" >/dev/null
  if { [ "$PM" = apk ] && apk info -e luci-app-tgeek-panel; } || { [ "$PM" = opkg ] && opkg list-installed | grep -q '^luci-app-tgeek-panel '; }; then
    echo '检测到独立 Panel，请先按上方迁移说明备份并卸载，再执行安装。'; exit 1
  fi
  "$PM" update
  if ! command -v curl >/dev/null; then
    if [ "$PM" = apk ]; then
      apk add curl ca-bundle
    else
      opkg install curl ca-bundle
    fi
  fi

  WORK=$(mktemp -d /tmp/tgeek-ui-1.2.22.XXXXXX)
  cd "$WORK"
  # 固定发布分支，避免 Actions Artifacts 到期。
  REPO=yuanyunxing-crypto/tgeek-openwrt-ui
  REF=release/v1.2.22
  download() {
    curl --fail --silent --show-error --location \
      --proto '=https' --proto-redir '=https' \
      --connect-timeout 15 --max-time 180 \
      -o "$1" \
      "https://raw.githubusercontent.com/$REPO/$REF/release/v1.2.22/$FORMAT/$1"
  }
  download "$THEME"
  download "$APP"
  if [ "$PM" = apk ]; then
    download tgeek-ui-preview.pem
  fi

  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" |
    sha256sum -c -

  if [ "$PM" = apk ]; then
    printf '%s\n' '36bd450e59368f8f9522fd906a3c6830ff21e12aff3c55d1c9d7d1c289fbdb64  tgeek-ui-preview.pem' | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.2.22-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.2.22-preview.pem
    apk verify "./$THEME" "./$APP"
    apk add "./$THEME" "./$APP"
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
  echo "TGEEK UI 安装完成，临时文件位于 $WORK"
)
```

仅在信任此构建发布者后运行：APK 会导入经过固定 SHA256 校验的 Preview 公钥。不会绕过签名验证。安装包已同时保存在仓库固定版本目录和 GitHub Release，在线安装锁定发布分支及 SHA256，不依赖 Actions 产物的保留期限。当前公开仓库无需令牌；若未来转为私有，需改用认证下载。

## 1A. 离线上传安装（24 / 25 自动识别）

适用于路由器不能访问 GitHub、下载缓慢或希望提前保存安装包的场景。在线安装仍可使用第 1 节。两种方式使用完全相同的发布包。首次安装若缺少依赖，需提前准备与系统版本、架构一致的官方依赖包；完全断网时不能自动补齐。已有 TGEEK UI 的覆盖升级通常更适合此方式。独立 Panel 用户先完成第 0 节迁移。

### A. 在电脑上下载安装文件

| OpenWrt 24.10.x（IPK） | OpenWrt 25.12.x（APK） |
| --- | --- |
| [主题 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.2.22/luci-theme-tgeek_1.2.22-1_all.ipk) | [主题 APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.2.22/luci-theme-tgeek-1.2.22-r1.apk) |
| [应用 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.2.22/luci-app-tgeek-ui_1.2.22-1_all.ipk) | [应用 APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.2.22/luci-app-tgeek-ui-1.2.22-r1.apk) |
| [SHA256SUMS-IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.2.22/SHA256SUMS-IPK)（备用校验） | [SHA256SUMS-APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.2.22/SHA256SUMS-APK)（备用校验） |
| 无需额外公钥 | [APK 签名公钥](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/download/v1.2.22/tgeek-ui-preview.pem)（必需） |

保留原始文件名，不要混用不同版本的包或公钥。仅在信任此发布者后安装。

### B. 上传至 OpenWrt

通过 LAN SSH 创建临时目录：

```sh
mkdir -p /tmp/tgeek-ui-1.2.22
chmod 700 /tmp/tgeek-ui-1.2.22
```

使用已支持 SCP/SFTP 的文件传输工具将对应文件上传至该目录。Mac 终端也可直接使用以下命令（示例 LAN IP 为 192.168.2.1，请替换为实际地址；先进入电脑下载目录）：

OpenWrt 24：

```sh
cd ~/Downloads
scp -O luci-theme-tgeek_1.2.22-1_all.ipk luci-app-tgeek-ui_1.2.22-1_all.ipk root@192.168.2.1:/tmp/tgeek-ui-1.2.22/
```

OpenWrt 25：

```sh
cd ~/Downloads
scp -O luci-theme-tgeek-1.2.22-r1.apk luci-app-tgeek-ui-1.2.22-r1.apk tgeek-ui-preview.pem root@192.168.2.1:/tmp/tgeek-ui-1.2.22/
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
      THEME=luci-theme-tgeek_1.2.22-1_all.ipk
      APP=luci-app-tgeek-ui_1.2.22-1_all.ipk
      THEME_SHA=34594d26b8bd921f568effb17cc5af54d8c9a54f206a488bf4454ced9cc4422b
      APP_SHA=849f458395f5d5498780195bd365df3556bd9e32dec5ab71b8ec969958b7af1b
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.2.22-r1.apk
      APP=luci-app-tgeek-ui-1.2.22-r1.apk
      THEME_SHA=8e84e7959fa0e5f55e6cdc1586e66fd36a3f6fe081442b35687abae99a62b8b7
      APP_SHA=18ed8fe2f47e163d5e4eb12d203918bf676c7942b8584c149e177f1fc5c501f8
      ;;
    *) echo "不支持此系统版本: $DISTRIB_RELEASE"; exit 1 ;;
  esac

  command -v "$PM" >/dev/null
  if { [ "$PM" = apk ] && apk info -e luci-app-tgeek-panel; } || { [ "$PM" = opkg ] && opkg list-installed | grep -q '^luci-app-tgeek-panel '; }; then
    echo '检测到独立 Panel，请先按上方迁移说明备份并卸载，再执行安装。'; exit 1
  fi
  cd /tmp/tgeek-ui-1.2.22
  # 仅使用已上传文件，不更新软件索引，不下载 TGEEK 包。
  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" |
    sha256sum -c -

  if [ "$PM" = apk ]; then
    printf '%s\n' '36bd450e59368f8f9522fd906a3c6830ff21e12aff3c55d1c9d7d1c289fbdb64  tgeek-ui-preview.pem' | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.2.22-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.2.22-preview.pem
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
  echo "TGEEK UI 本地安装完成"
)
```

安装成功后按第 2 节启用主题并刷新浏览器。无需先卸载旧版 TGEEK UI 或重启路由器。离线流程尚待实机验证。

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

刷新确认正常后，24 使用 opkg remove luci-app-tgeek-ui luci-theme-tgeek，25 使用 apk del luci-app-tgeek-ui luci-theme-tgeek。确认不再需要该签名后才删除 /etc/apk/keys/tgeek-ui-v1.2.22-preview.pem。无需重启路由器，不清理其他公钥或整个 /tmp。

旧 COMPLETE 方案曾可能覆盖原生文件，已安装旧方案的设备先核对原生文件状态，勿直接覆盖升级。

## 4. 正式发布与备用下载

- [V1.2.22 发布页](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.2.22)
- [固定 APK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.22/release/v1.2.22/apk)
- [固定 IPK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.22/release/v1.2.22/ipk)
- [成功构建日志](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/49450830497)

IPK/APK 文件和公钥已核对 SHA256，实机兼容性仍待测试。独立 Panel 不再作为应用安装项，其余第三方组合包仍有仅暂存的限制。

## PVE 宿主配对

[PVE Exporter 1.4.2 安装与配对流程](TGEEK-UI-PVE-Install.md)。配对入口：系统 → TGEEK UI 设置 → PVE 宿主配对。已有正常配对直接沿用，无需独立 Panel 或重新生成 Token。网页配对失败时记录页面显示的阶段和错误信息，不发送 Token。升级后可执行以下只读命令验证：

```sh
sh /usr/libexec/tgeek-pve-environment
ls -l /usr/libexec/rpcd/tgeek-pve-pair
ubus call tgeek-pve-pair status
```

若 RPC 仍未注册，可在可信 LAN SSH 执行 `/etc/init.d/rpcd restart`（可能需要重新登录 LuCI），再检查状态。不输出或重新生成 Token。

## V1.2.22 更新

- 仅终端设备页面新增管理型交换机 SNMP 端口速率关联。复用现有 SNMP v2c/v3 配置及「已确认终端接入口」，不自动安装 SNMP 工具或修改交换机配置。
- 打开交换机设置，在已有 SNMP 目标的「已确认终端接入口」填写 NAS、电脑等直接连接的独占端口接口名称或 ifIndex（不是未经映射的 bridgePort 编号）。保留其他配置。不要把 AP、上联、下级交换机或共享端口设为独占终端口。
- 使用双向 64 位计数、明确桥端口映射、完整 FDB/Q-FDB 单一 MAC 以及连续有效样本。交换机 TX 对应终端下载、RX 对应上传；显示 SNMP 端口实测及实际采样间隔，保留原累计流量口径和无线计数优先级。首轮采集仅建立基线。
- 独立后台任务每 10 秒尝试一次，最多 4 台已配置交换机，单次 SNMP 请求超时 1.8 秒；原拓扑采集运行时主动让行，单实例锁，关闭终端页面 6 秒后不再发起，样本超过 25 秒不显示。仅使用 RAM 临时文件，不增加定时任务。
- 不支持完整 MIB、共享口、计数重置、链路变化、MAC 不唯一、查询失败时沿用原无线/conntrack 或暂无数据。没有已确认接入口时不采集端口计数。
- 如需暂停新功能，清空该交换机的「已确认终端接入口」即可（这也会撤销该字段原有的人工有线接入确认；需要完整保留原设置时，直接按下文回退 V1.2.21）。不需要关闭流量卸载。
- 保留 V1.2.21 的 MosDNS 查询备用机制、原有 WAN/LAN、CPU、拓扑、PVE Exporter 1.4.2、物理/虚拟网卡及其他应用。实际交换机兼容性和性能仍待实机验证。

## PassWall 快速添加示例

1. 仓库 → 自定义应用 → 快速添加 PassWall。如果尚未添加配套源，点击配置配套源进入预填表单。已有 GitHub Release 登记可保留，不等于原生源。
2. 获取并独立核对发布者签名公钥摘要，保存来源后在软件源管理点击启用并更新。查看任务日志；如失败，不使用强制忽略签名或依赖参数。
3. 返回自定义应用 → 快速添加 PassWall，确认适用系统、架构和包名后保存。已有同 ID 应用会进入编辑页；若旧记录绑定了 GitHub 下载来源，请手动切换至 PassWall 配套原生源。
4. 点击安装，先检查本地软件索引，再进行原生包管理器依赖预检。若本地索引缺少软件包，请先更新源列表后重试。已有 Nikki/MosDNS 时不要同时启用冲突的透明代理及 DNS 接管。

参考：[PassWall 配套仓库](https://github.com/moetayuko/openwrt-passwall-build)。配套来源实际可用包取决于第三方仓库；公钥摘要获取不能独立证明发布者身份。

## 回退至 V1.2.21（保留旧版独立分支）

V1.2.21 已包含未认证导航隔离修复。仅在必要时通过可信 LAN 管理回退。

在 LAN SSH 中操作。先确认仓库没有运行中的安装任务，备份 /etc/tgeek-panel、/etc/config/tgeek-panel（如存在）及 /etc/tgeek-ui（如存在）；备份含私密配置，请仅保存在本机。V1.2.21 已支持原生软件源管理，回退不必停用已启用的 TGEEK 软件源。回退只针对 TGEEK UI 和主题，不会自动卸载已经安装的第三方应用，也不删除自定义应用记录。

打开 [V1.2.21 固定版本安装文档](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.2.21/TGEEK-UI-1.2.21-Install.md)，复制其中完整在线安装脚本（保留旧版 REF、SHA256 和公钥验证）。只替换最后安装命令：

- OpenWrt 24：将 `opkg install "./$THEME" "./$APP"` 改为 `opkg install --force-downgrade "./$THEME" "./$APP"`。
- OpenWrt 25：使用原脚本的 `apk add "./$THEME" "./$APP"`，显式指定旧版两个本地软件包；保留 APK 签名验证。如求解器拒绝降级，停止并检查日志，不强制忽略依赖。

不需要先卸载 UI；完成后强制刷新浏览器，检查两个包均为 1.2.21。若安装失败，保留日志及备份，不执行强制覆盖、强制依赖或系统重置。回退流程未在实机验证。

[本版更新说明](native-ui/UI-FIX-1.2.22.md) · [上一版说明](native-ui/UI-FIX-1.2.21.md) · [手机布局修复](native-ui/UI-FIX-1.2.2.md) · [原生页面视觉边界](native-ui/UI-FEATURE-1.2.0.md) · [原生软件源说明](native-ui/UI-FEATURE-1.1.6.md)
