# TGEEK UI V1.0.0 Preview 在线安装

适用于原版 OpenWrt 24.10.x（IPK）和 25.12.x（APK）。两种软件包已构建成功，尚待软路由实机验证。原生安装目录不变，下载和解压均在 /tmp 下完成。

## 1. 在线下载安装（24 / 25 自动识别）

当前仓库是私有仓库，GitHub Actions 下载需要认证。请在 GitHub Settings → Developer settings → Personal access tokens → Fine-grained tokens 创建短期令牌，仅授权本仓库 Actions: Read-only。不要将令牌提交到仓库、粘贴到聊天或保存到路由器文件。

通过 LAN SSH 登录测试软路由，整段复制执行。脚本会提示输入令牌（不回显），自动识别系统并下载对应实际构建产物，检查固定包摘要及 APK 公钥，使用原生包管理器安装。缺少 curl 或 unzip 时从当前官方软件源安装所需工具。不改网络配置、软件源或原版 LuCI 文件。

```sh
(
  set -e
  umask 077
  . /etc/openwrt_release

  case "$DISTRIB_RELEASE" in
    24.10.*)
      PM=opkg
      ARTIFACT=16488307003
      THEME=luci-theme-tgeek_1.0.0-1_all.ipk
      APP=luci-app-tgeek-ui_1.0.0-1_all.ipk
      THEME_SHA=6aba2a088dabba11a5fd87fb193c8e294e96169b1a4efe1a31d34d47d416cc1e
      APP_SHA=ca1d91407cbd51c1be20608d88640dabbb9dbe3beb1a33942d04bec96abbd250
      ;;
    25.12.*)
      PM=apk
      ARTIFACT=16488438709
      THEME=luci-theme-tgeek-1.0.0-r1.apk
      APP=luci-app-tgeek-ui-1.0.0-r1.apk
      THEME_SHA=0602d0157351a3ba2720e86a0b1ff17b3535a650d0a730845bfbda1b24764b34
      APP_SHA=71983e34af3904dea43bf7cdf270cd58a7647ee162d32c4e179dc5472ffb1268
      ;;
    *) echo "不支持此系统版本: $DISTRIB_RELEASE"; exit 1 ;;
  esac

  command -v "$PM" >/dev/null
  "$PM" update
  if ! command -v curl >/dev/null || ! command -v unzip >/dev/null; then
    if [ "$PM" = apk ]; then
      apk add curl unzip ca-bundle
    else
      opkg install curl unzip ca-bundle
    fi
  fi

  WORK=$(mktemp -d /tmp/tgeek-ui-1.0.0.XXXXXX)
  cd "$WORK"
  trap 'unset TGEEK_TOKEN' EXIT
  printf 'GitHub 临时令牌: '
  IFS= read -r -s TGEEK_TOKEN
  printf '\n'
  case "$TGEEK_TOKEN" in
    ''|*[!A-Za-z0-9_]*) echo "令牌格式无效"; exit 1 ;;
  esac

  printf 'header = "Authorization: Bearer %s"\n' "$TGEEK_TOKEN" |
    curl --config - --fail --silent --show-error --location \
      --proto '=https' --proto-redir '=https' \
      --connect-timeout 15 --max-time 180 \
      -H 'Accept: application/vnd.github+json' \
      -o tgeek-ui.zip \
      "https://api.github.com/repos/yuanyunxing-crypto/tgeek-openwrt-ui/actions/artifacts/$ARTIFACT/zip"
  unset TGEEK_TOKEN

  unzip -o tgeek-ui.zip "$THEME" "$APP"
  printf '%s  %s\n%s  %s\n' "$THEME_SHA" "$THEME" "$APP_SHA" "$APP" |
    sha256sum -c -

  if [ "$PM" = apk ]; then
    unzip -o tgeek-ui.zip tgeek-ui-preview.pem
    printf '%s\n' 'df97076506af953bdb324b2a1ebd4550d0fd42e9c6ba305b0b5b8f73b69dc5df  tgeek-ui-preview.pem' | sha256sum -c -
    mkdir -p /etc/apk/keys
    cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.0.0-preview.pem
    chmod 644 /etc/apk/keys/tgeek-ui-v1.0.0-preview.pem
    apk verify "./$THEME" "./$APP"
    apk add "./$THEME" "./$APP"
  else
    opkg install "./$THEME" "./$APP"
  fi

  echo "TGEEK UI 安装完成，临时文件位于 $WORK"
)
```

仅在信任此构建发布者后运行：APK 会导入经过固定 SHA256 校验的 Preview 公钥。不会绕过签名验证。GitHub Actions 产物存在保留期限；若过期需要重新构建并更新固定摘要。GitHub 私有仓库不支持匿名下载。若以后公开仓库，应使用正式公开的固定版本附件更新下载方式。

## 2. 启用主题

确认安装成功后执行：

```sh
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
```

浏览器强制刷新。应用中心入口：系统 → TGEEK Applications。主题安装不自动安装应用，第三方安装文件暂存 /tmp/tgeek-apps/。部分网络补丁、内核模块及未验证组合包仅下载暂存。

## 3. 恢复原版 / 卸载

```sh
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
```

刷新确认正常后，24 使用 opkg remove luci-app-tgeek-ui luci-theme-tgeek，25 使用 apk del luci-app-tgeek-ui luci-theme-tgeek。确认不再需要该签名后才删除 /etc/apk/keys/tgeek-ui-v1.0.0-preview.pem。无需重启路由器，不清理其他公钥或整个 /tmp。

旧 COMPLETE 方案曾可能覆盖原生文件，已安装旧方案的设备先核对原生文件状态，勿直接覆盖升级。

## 4. 浏览器备用下载

- [OpenWrt 24 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470/artifacts/16488307003)
- [OpenWrt 25 APK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470/artifacts/16488438709)
- [成功构建日志](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470)

两个 ZIP 已下载并核对包及公钥 SHA256。在线命令尚未在实机运行。