# TGEEK UI V1.1.6 Preview 在线安装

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
      THEME=luci-theme-tgeek_1.1.6-1_all.ipk
      APP=luci-app-tgeek-ui_1.1.6-1_all.ipk
      THEME_SHA=PENDING_455abb3bea8184a2f8dabf0001fb9393be8424e6a7f79f39cbabb9099c7c62f1
      APP_SHA=PENDING_0a5fb1f3a1963bc50170cee673cab88dace94485f76a19ac11dcfd8628e57f5c
      ;;
    25.12.*)
      PM=apk
      FORMAT=apk
      THEME=luci-theme-tgeek-1.1.6-r1.apk
      APP=luci-app-tgeek-ui-1.1.6-r1.apk
      THEME_SHA=PENDING_d8a6d8cd5c2e50215e34e06e3a8691d747a6cbe779a3e5bb9f6f3c5570d52d3a
      APP_SHA=PENDING_2b51a0e70c4a926bff51d666ee193d4b532f827565dad0b06ef5525d0d2bc7b9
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

  WORK=$(mktemp -d /tmp/tgeek-ui-1.1.6.XXXXXX)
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
  REF=release/v1.1.6
  download() {
    printf 'header = "Authorization: Bearer %s"\n' "$TGEEK_TOKEN" |
      curl --config - --fail --silent --show-error --location \
        --proto '=https' --proto-redir '=https' \
        --connect-timeout 15 --max-time 180 \
        -H 'Accept: application/vnd.github.raw+json' \
        -o "$1" \
        "https://api.github.com/repos/$REPO/contents/release/v1.1.6/$FORMAT/$1?ref=$REF"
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
    printf '%s\n' 'PENDING_f0ec866b57d15019134614c97fce6abe47ebc20a917033b8f93f51bce9228759  tgeek-ui-preview.pem' | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.1.6-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.1.6-preview.pem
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

浏览器强制刷新。硬件监控入口：状态 → 系统总览；网络 → 网络拓扑、终端设备、物理端口与流量；应用 → 应用中心；仓库（或系统 → 软件下载）。主题安装不自动安装应用，第三方安装文件暂存 /tmp/tgeek-apps/。部分网络补丁、内核模块及未验证组合包仅下载暂存。

## 3. 恢复原版 / 卸载

```sh
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
```

刷新确认正常后，24 使用 opkg remove luci-app-tgeek-ui luci-theme-tgeek，25 使用 apk del luci-app-tgeek-ui luci-theme-tgeek。确认不再需要该签名后才删除 /etc/apk/keys/tgeek-ui-v1.1.6-preview.pem。无需重启路由器，不清理其他公钥或整个 /tmp。

旧 COMPLETE 方案曾可能覆盖原生文件，已安装旧方案的设备先核对原生文件状态，勿直接覆盖升级。

## 4. 正式发布与备用下载

- [V1.1.6 Preview 发布页](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.1.6-preview)
- [固定 APK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/main/release/v1.1.6/apk)
- [固定 IPK 文件目录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/main/release/v1.1.6/ipk)
- [成功构建日志](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48985085659)

IPK/APK 文件和公钥已核对 SHA256，实机兼容性仍待测试。独立 Panel 不再作为应用安装项，其余第三方组合包仍有仅暂存的限制。

## PVE 宿主配对

[PVE Exporter 1.4.2 安装与原版配对流程](TGEEK-UI-PVE-Install.md)。已有配对直接沿用，无需独立 Panel。

## V1.1.6 更新

- 一级菜单「软件下载」改为「仓库」，「应用程序」改为「应用」，原系统子菜单及页面标题不变。
- 自定义软件源新增原生 IPK/APK 类型，支持分支、架构、多个地址、签名公钥、SHA256 及 {release}/{arch} 模板。
- 保存来源不启用；用户核对公钥后明确启用并更新，更新失败回滚新建源文件和新建公钥。停用仅移除独立 TGEEK 源文件，保留公钥。
- 自定义应用支持关联多个依赖源，原生源模式隐藏无关下载字段，安装前检查依赖源已启用；原 GitHub、HTTPS、源码暂存及登记来源保持兼容。
- 增加 PassWall 配套源快速填写，依据项目公开 README，仅配置 passwall_luci 和 passwall_packages。
- 原内置应用、监控、拓扑和其他功能不变。IPK/APK 构建及静态回归测试通过；未在路由器上验证第三方源启用及安装。公钥获取摘要不能独立证明发布者身份。

## PassWall 配套软件源示例

1. 仓库 → 软件源 / 下载来源管理 → 添加来源 → 快速填写 PassWall 配套源。核对系统、架构及软件源地址。
2. 获取公钥摘要，与可信发布者公布的公钥独立核对后保存；点击启用并更新，查看任务日志。不要把仅由同一下载获得的摘要当作发布者身份验证。
3. 自定义应用 → 添加应用，ID 填 passwall，名称填 PassWall，下载来源选 PassWall 配套软件源，处理方式选已配置原生源安装，填写包名 luci-app-passwall, luci-i18n-passwall-zh-cn，系统与架构匹配当前设备。保存后确认安装。
4. 若依赖求解失败，保留日志，不使用强制依赖参数。已有 Nikki/MosDNS 时不要同时启用冲突的透明代理及 DNS 接管。

参考：[PassWall 配套仓库](https://github.com/moetayuko/openwrt-passwall-build)。实际可用包及依赖取决于第三方软件源，不保证安装成功。

## 回退至 V1.1.5（保留旧版独立分支）

在 LAN SSH 中操作。先确认仓库没有运行中的安装任务，备份 /etc/tgeek-panel、/etc/config/tgeek-panel（如存在）及 /etc/tgeek-ui（如存在）；备份含私密配置，请仅保存在本机。回退前先停用 V1.1.6 中启用的 TGEEK 管理软件源；停用后公钥仍保留，请单独核对后再处理，不删除其他来源共享的公钥。旧版无法管理新增原生源类型。回退只针对 TGEEK UI 和主题，不会自动卸载已经安装的第三方应用，也不删除自定义应用记录。

打开 [V1.1.5 固定版本安装文档](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/release/v1.1.5/TGEEK-UI-1.1.5-Install.md)，复制其中完整在线安装脚本（保留旧版 REF、SHA256 和公钥验证）。只替换最后安装命令：

- OpenWrt 24：将 `opkg install "./$THEME" "./$APP"` 改为 `opkg install --force-downgrade "./$THEME" "./$APP"`。
- OpenWrt 25：使用原脚本的 `apk add "./$THEME" "./$APP"`，显式指定旧版两个本地软件包；保留 APK 签名验证。如求解器拒绝降级，停止并检查日志，不强制忽略依赖。

不需要先卸载 UI；完成后强制刷新浏览器，检查两个包均为 1.1.5。若安装失败，保留日志及备份，不执行强制覆盖、强制依赖或系统重置。回退流程未在实机验证。

[菜单说明](native-ui/UI-FIX-1.1.6.md) · [软件源与自定义应用说明](native-ui/UI-FEATURE-1.1.6.md)
