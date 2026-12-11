# TGEEK UI V1.0.12 Preview 在线安装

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

当前仓库是私有仓库，固定版本文件在线下载需要认证。请在 GitHub Settings → Developer settings → Personal access tokens → Fine-grained tokens 创建短期令牌，仅授权本仓库 Contents: Read-only。不要将令牌提交到仓库、粘贴到聊天或保存到路由器文件。

通过 LAN SSH 登录测试软路由，整段复制执行。脚本会提示输入令牌（不回显），自动识别系统并下载对应实际构建产物，检查固定包摘要及 APK 公钥，使用原生包管理器安装。缺少 curl 时从当前官方软件源安装所需工具。不改网络配置、软件源或原版 LuCI 文件。

```sh
(
  set -e
  umask 077
  . /etc/openwrt_release

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      FORMAT=ipk
      THEME=luci-theme-tgeek_1.0.12-1_all.ipk
      APP=luci-app-tgeek-ui_1.0.12-1_all.ipk
      THEME_SHA=38be56da1964f364882c15c20467b4b9c6c0fc1740e588a06425f85cfb82027e
      APP_SHA=275d376e1225b397126ceb94fde847a0ebd18e9c0044e357d8e245e388d0e598
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.0.12-r1.apk
      APP=luci-app-tgeek-ui-1.0.12-r1.apk
      THEME_SHA=f5dd20a44805b0c27099e2da487690da14b9bf93b7a9845bb3b4b425d2adc290
      APP_SHA=9d29cf21225d16431a0b9ba2a81f23d677c877199a5c7888f5218ca0896b07be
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

  WORK=$(mktemp -d /tmp/tgeek-ui-1.0.12.XXXXXX)
  cd "$WORK"
  trap 'unset TGEEK_TOKEN' EXIT
  printf 'GitHub 临时令牌: '
  IFS= read -r -s TGEEK_TOKEN
  printf '\n'
  case "$TGEEK_TOKEN" in
    ''|*[!A-Za-z0-9_]*) echo "令牌格式无效"; exit 1 ;;
  esac

  # 固定发布文件，避免 Actions Artifacts 到期。
  REPO=yuanyunxing-crypto/tgeek-openwrt-ui
  REF=release/v1.0.12
  download() {
    printf 'header = "Authorization: Bearer %s"\n' "$TGEEK_TOKEN" |
      curl --config - --fail --silent --show-error --location \
        --proto '=https' --proto-redir '=https' \
        --connect-timeout 15 --max-time 180 \
        -H 'Accept: application/vnd.github.raw+json' \
        -o "$1" \
        "https://api.github.com/repos/$REPO/contents/release/v1.0.12/$FORMAT/$1?ref=$REF"
  }
  download "$THEME"
  download "$APP"
  if [ "$PM" = apk ]; then
    download tgeek-ui-preview.pem
  fi
  unset TGEEK_TOKEN

  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" |
    sha256sum -c -

  if [ "$PM" = apk ]; then
    printf '%s\n' 'a5f0f3b5b32f1953a47876179df48ce99dff6b91e24daf9829ed2e4ba2d6fc48  tgeek-ui-preview.pem' | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.0.12-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.0.12-preview.pem
    apk verify "./$THEME" "./$APP"
    apk add "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  echo "TGEEK UI 安装完成，临时文件位于 $WORK"
)
```

仅在信任此构建发布者后运行：APK 会导入经过固定 SHA256 校验的 Preview 公钥。不会绕过签名验证。安装包已同时保存在仓库固定版本目录和 GitHub Release，在线安装锁定发布分支及 SHA256，不依赖 Actions 产物的保留期限。GitHub 私有仓库不支持匿名下载。仓库若改为公开，可进一步改用无需令牌的公开 Release 下载地址。

## 2. 启用主题

确认安装成功后执行：

```sh
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
```

浏览器强制刷新。硬件监控入口：状态 → 系统总览；网络 → 网络拓扑、终端设备、物理端口与流量；系统 → 应用中心。主题安装不自动安装应用，第三方安装文件暂存 /tmp/tgeek-apps/。部分网络补丁、内核模块及未验证组合包仅下载暂存。

## 3. 恢复原版 / 卸载

```sh
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
```

刷新确认正常后，24 使用 opkg remove luci-app-tgeek-ui luci-theme-tgeek，25 使用 apk del luci-app-tgeek-ui luci-theme-tgeek。确认不再需要该签名后才删除 /etc/apk/keys/tgeek-ui-v1.0.12-preview.pem。无需重启路由器，不清理其他公钥或整个 /tmp。

旧 COMPLETE 方案曾可能覆盖原生文件，已安装旧方案的设备先核对原生文件状态，勿直接覆盖升级。

## 4. 正式发布与备用下载

- [V1.0.12 Preview 发布页](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.12-preview)
- [固定 APK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/main/release/v1.0.12/apk)
- [固定 IPK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/main/release/v1.0.12/ipk)
- [成功构建日志](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48784108816)

IPK/APK 文件和公钥已核对 SHA256，实机兼容性仍待测试。独立 Panel 不再作为应用安装项，其余第三方组合包仍有仅暂存的限制。

## PVE 宿主配对

[PVE Exporter 1.4.2 安装与原版配对流程](TGEEK-UI-PVE-Install.md)。已有配对直接沿用，无需独立 Panel。

## V1.0.12 更新

- 手机和平板（≤900px）：双层抽屉导航、触控按钮、监控卡片、端口换行、应用中心纵向卡片及 PVE 表单适配。
- 拓扑默认收起高级工具，按真实连接深度同层排列，终端叶子集中底部；保留缩放、折叠、全屏及动态线路。
- UniFi 风格端口可视化，按真实协商速率着色，点击查看端口详情和关联逻辑接口流量；PVE 宿主单独分组，不将逻辑计数冒充物理端口计数。
- 首屏避免原版菜单闪现，异常时保留原生菜单回退；自定义 Logo 保留橙色分隔线。
- 页脚增加 TGEEK · 钛极生活及当前 UI 构建版本，保留原生 LuCI/OpenWrt 版本信息。
- 继承 V1.0.11 防火墙安装及 PVE 功能：25.12.6 x86_64 / 6.12.112 / Docker 29.6.1 的 Firewall Fix 支持单选安装，可能重载防火墙或重启 Docker；24 仍暂存。未新增采集进程。尚未实机验证手机浏览器、拓扑渲染及端口刷新；SNMP 交换机端口面板及历史曲线未加入。

[修复说明](native-ui/UI-FIX-1.0.12.md) · [PVE 配对](TGEEK-UI-PVE-Install.md) · [应用安装教程](native-ui/APP-INSTALL-1.0.7.md)
