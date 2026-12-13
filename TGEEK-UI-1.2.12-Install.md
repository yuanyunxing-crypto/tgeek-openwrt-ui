# TGEEK UI V1.2.12 在线安装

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
      THEME=luci-theme-tgeek_1.2.12-1_all.ipk
      APP=luci-app-tgeek-ui_1.2.12-1_all.ipk
      THEME_SHA=e926764c44d574d8b3836a7bc5703da39fe6d787afc65504954fc33c2b1f28a0
      APP_SHA=5eb7fd37adecf613aa0dfff2533b7ba797b8ec305665a2b8008f80684e5a696c
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.2.12-r1.apk
      APP=luci-app-tgeek-ui-1.2.12-r1.apk
      THEME_SHA=b9cee7c46540e61028eedab0ef4a825db79466ffcd6e80c869db83b2e84a92d1
      APP_SHA=cab13c5ced7341d4d8c661dd5e9b609e6a7cf6f178e7764e493993fe3a39cfa9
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

  WORK=$(mktemp -d /tmp/tgeek-ui-1.2.12.XXXXXX)
  cd "$WORK"
  # 固定发布分支，避免 Actions Artifacts 到期。
  REPO=yuanyunxing-crypto/tgeek-openwrt-ui
  REF=release/v1.2.12
  download() {
    curl --fail --silent --show-error --location \
      --proto '=https' --proto-redir '=https' \
      --connect-timeout 15 --max-time 180 \
      -o "$1" \
      "https://raw.githubusercontent.com/$REPO/$REF/release/v1.2.12/$FORMAT/$1"
  }
  download "$THEME"
  download "$APP"
  if [ "$PM" = apk ]; then
    download tgeek-ui-preview.pem
  fi

  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" |
    sha256sum -c -

  if [ "$PM" = apk ]; then
    printf '%s\n' 'd42da16da87403d417eeaa2f462bfff18d3f863a71de46798efcd2111ea045e6  tgeek-ui-preview.pem' | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.2.12-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.2.12-preview.pem
    apk verify "./$THEME" "./$APP"
    apk add "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  echo "TGEEK UI 安装完成，临时文件位于 $WORK"
)
```

仅在信任此构建发布者后运行：APK 会导入经过固定 SHA256 校验的 Preview 公钥。不会绕过签名验证。安装包已同时保存在仓库固定版本目录和 GitHub Release，在线安装锁定发布分支及 SHA256，不依赖 Actions 产物的保留期限。当前公开仓库无需令牌；若未来转为私有，需改用认证下载。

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

刷新确认正常后，24 使用 opkg remove luci-app-tgeek-ui luci-theme-tgeek，25 使用 apk del luci-app-tgeek-ui luci-theme-tgeek。确认不再需要该签名后才删除 /etc/apk/keys/tgeek-ui-v1.2.12-preview.pem。无需重启路由器，不清理其他公钥或整个 /tmp。

旧 COMPLETE 方案曾可能覆盖原生文件，已安装旧方案的设备先核对原生文件状态，勿直接覆盖升级。

## 4. 正式发布与备用下载

- [V1.2.12 发布页](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.2.12)
- [固定 APK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.12/release/v1.2.12/apk)
- [固定 IPK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.2.12/release/v1.2.12/ipk)
- [成功构建日志](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/49090011716)

IPK/APK 文件和公钥已核对 SHA256，实机兼容性仍待测试。独立 Panel 不再作为应用安装项，其余第三方组合包仍有仅暂存的限制。

## PVE 宿主配对

[PVE Exporter 1.4.2 安装与原版配对流程](TGEEK-UI-PVE-Install.md)。已有配对直接沿用，无需独立 Panel。

## V1.2.12 更新

- 修复管理员使用自定义 Logo 后无法点击恢复按钮的问题，保留原有写权限检查和 RPC ACL。
- 恢复默认 Logo 后，设置预览、顶部品牌及浏览器图标统一使用内置 TGEEK 蓝橙标志。
- UI 不再自动继承登录插件图片；现有自定义 Logo 升级时保留，主动恢复仅删除 UI 独立图片，不修改登录插件。
- 继承 V1.2.11 网络接口自然等高、V1.2.9 拓扑及终端访问优化；原生 LuCI、OAF、防火墙、采集及其他功能不变。
- 自动构建及回归检查通过，手机和桌面实际 Logo 恢复效果待验证。

## PassWall 快速添加示例

1. 仓库 → 自定义应用 → 快速添加 PassWall。如果尚未添加配套源，点击配置配套源进入预填表单。已有 GitHub Release 登记可保留，不等于原生源。
2. 获取并独立核对发布者签名公钥摘要，保存来源后在软件源管理点击启用并更新。查看任务日志；如失败，不使用强制忽略签名或依赖参数。
3. 返回自定义应用 → 快速添加 PassWall，确认适用系统、架构和包名后保存。已有同 ID 应用会进入编辑页；若旧记录绑定了 GitHub 下载来源，请手动切换至 PassWall 配套原生源。
4. 点击安装，先检查本地软件索引，再进行原生包管理器依赖预检。若本地索引缺少软件包，请先更新源列表后重试。已有 Nikki/MosDNS 时不要同时启用冲突的透明代理及 DNS 接管。

参考：[PassWall 配套仓库](https://github.com/moetayuko/openwrt-passwall-build)。配套来源实际可用包取决于第三方仓库；公钥摘要获取不能独立证明发布者身份。

## 回退至 V1.2.11（保留旧版独立分支）

在 LAN SSH 中操作。先确认仓库没有运行中的安装任务，备份 /etc/tgeek-panel、/etc/config/tgeek-panel（如存在）及 /etc/tgeek-ui（如存在）；备份含私密配置，请仅保存在本机。V1.2.11 已支持原生软件源管理，回退不必停用已启用的 TGEEK 软件源。回退只针对 TGEEK UI 和主题，不会自动卸载已经安装的第三方应用，也不删除自定义应用记录。

打开 [V1.2.11 固定版本安装文档](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.2.11/TGEEK-UI-1.2.11-Install.md)，复制其中完整在线安装脚本（保留旧版 REF、SHA256 和公钥验证）。只替换最后安装命令：

- OpenWrt 24：将 `opkg install "./$THEME" "./$APP"` 改为 `opkg install --force-downgrade "./$THEME" "./$APP"`。
- OpenWrt 25：使用原脚本的 `apk add "./$THEME" "./$APP"`，显式指定旧版两个本地软件包；保留 APK 签名验证。如求解器拒绝降级，停止并检查日志，不强制忽略依赖。

不需要先卸载 UI；完成后强制刷新浏览器，检查两个包均为 1.2.11。若安装失败，保留日志及备份，不执行强制覆盖、强制依赖或系统重置。回退流程未在实机验证。

[本版修复说明](native-ui/UI-FIX-1.2.12.md) · [上一版说明](native-ui/UI-FIX-1.2.11.md) · [手机布局修复](native-ui/UI-FIX-1.2.2.md) · [原生页面视觉边界](native-ui/UI-FEATURE-1.2.0.md) · [原生软件源说明](native-ui/UI-FEATURE-1.1.6.md)
