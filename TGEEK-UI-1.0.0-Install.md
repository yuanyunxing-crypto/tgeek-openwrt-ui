# TGEEK UI V1.0.0 Preview 安装文档

当前唯一维护版本。适用原版 OpenWrt 24.10.x / 25.12.x。两个软件包均已构建成功，25 APK 已通过原生签名和属主检查，尚未完成软路由实机测试。建议先在 PVE 测试。

## 1. 获取安装包

| 系统 | 实际下载 |
| --- | --- |
| 24.10.x | [IPK 压缩包](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470/artifacts/16488307003) |
| 25.12.x | [APK 压缩包（含公钥）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470/artifacts/16488438709) |

仓库目前为私有仓库。不能在路由器匿名 wget GitHub Actions Artifacts；它不是直接的 IPK/APK URL。以下提供电脑认证下载并上传 /tmp 的完整流程，不在路由器保存 GitHub token。Actions 产物有保留期限。

## 2. OpenWrt 25.12.x（APK）

### 方式 A：电脑终端下载并上传（推荐）

Mac 安装 GitHub CLI 后执行（已有 gh 不必重复安装）：

```sh
brew install gh
gh auth login
```

在 Mac 终端执行，修改 ROUTER 为测试路由器 LAN IP：

```sh
ROUTER=192.168.5.1
WORK=$(mktemp -d)
gh run download 48716458470 --repo yuanyunxing-crypto/tgeek-openwrt-ui --name TGEEK-UI-1.0.0-OpenWrt-25-APK --dir "$WORK" &&
ssh "root@$ROUTER" 'mkdir -p /tmp/tgeek-ui-1.0.0-apk' &&
scp -O "$WORK"/luci-theme-tgeek-1.0.0-r1.apk "$WORK"/luci-app-tgeek-ui-1.0.0-r1.apk "$WORK"/SHA256SUMS "$WORK"/tgeek-ui-preview.pem "root@$ROUTER:/tmp/tgeek-ui-1.0.0-apk/"
```

也可以登录 GitHub 浏览器下载上面的 APK ZIP，解压后使用 SCP/SFTP 上传同样四个文件到 /tmp/tgeek-ui-1.0.0-apk/。

### 路由器 SSH 安装

确认下载来自上述成功构建，明确接受该 Preview 公钥进入 APK 信任库后执行：

```sh
(
  set -e
  cd /tmp/tgeek-ui-1.0.0-apk
  . /etc/openwrt_release
  case "$DISTRIB_RELEASE" in 25.12.*) ;; *) echo "仅适用于 OpenWrt 25.12.x"; exit 1;; esac
  sha256sum -c SHA256SUMS
  printf '%s\n' 'df97076506af953bdb324b2a1ebd4550d0fd42e9c6ba305b0b5b8f73b69dc5df  tgeek-ui-preview.pem' | sha256sum -c -
  mkdir -p /etc/apk/keys
  cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-v1.0.0-preview.pem
  chmod 644 /etc/apk/keys/tgeek-ui-v1.0.0-preview.pem
  apk verify ./luci-theme-tgeek-1.0.0-r1.apk ./luci-app-tgeek-ui-1.0.0-r1.apk
  apk update
  apk add ./luci-theme-tgeek-1.0.0-r1.apk ./luci-app-tgeek-ui-1.0.0-r1.apk
  apk info -v luci-theme-tgeek luci-app-tgeek-ui
)
```

不使用 --allow-untrusted，不修改官方软件源。

## 3. OpenWrt 24.10.x（IPK）

Mac 终端执行（需已登录 gh）：

```sh
ROUTER=192.168.5.1
WORK=$(mktemp -d)
gh run download 48716458470 --repo yuanyunxing-crypto/tgeek-openwrt-ui --name TGEEK-UI-1.0.0-OpenWrt-24-IPK --dir "$WORK" &&
ssh "root@$ROUTER" 'mkdir -p /tmp/tgeek-ui-1.0.0-ipk' &&
scp -O "$WORK"/luci-theme-tgeek_1.0.0-1_all.ipk "$WORK"/luci-app-tgeek-ui_1.0.0-1_all.ipk "$WORK"/SHA256SUMS "root@$ROUTER:/tmp/tgeek-ui-1.0.0-ipk/"
```

也可浏览器下载 IPK ZIP 后手动上传三份文件至对应目录。

路由器 SSH 执行：

```sh
(
  set -e
  cd /tmp/tgeek-ui-1.0.0-ipk
  . /etc/openwrt_release
  case "$DISTRIB_RELEASE" in 24.10.*) ;; *) echo "仅适用于 OpenWrt 24.10.x"; exit 1;; esac
  sha256sum -c SHA256SUMS
  opkg update
  opkg install ./luci-theme-tgeek_1.0.0-1_all.ipk ./luci-app-tgeek-ui_1.0.0-1_all.ipk
  opkg list-installed | grep -E '^luci-(theme-tgeek|app-tgeek-ui) '
)
```

## 4. 启用主题（两个系统通用）

安装确认成功后，在 LuCI 系统 → 系统 → 语言与界面中选择 TGEEK，或 SSH：

```sh
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
```

强制刷新浏览器。应用中心入口：系统 → TGEEK Applications。安装主题不会自动安装应用。所有第三方安装文件只在 /tmp/tgeek-apps 下暂存；应用自身安装路径保持原版。部分高风险模块仅下载暂存。

## 5. 回退与卸载

先恢复原版界面：

```sh
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
```

刷新确认正常后，按对应系统选择卸载命令：

```sh
# OpenWrt 24
opkg remove luci-app-tgeek-ui luci-theme-tgeek
# OpenWrt 25（二选一，不要同时执行）
apk del luci-app-tgeek-ui luci-theme-tgeek
```

确认不再使用该构建签名后，可单独删除 /etc/apk/keys/tgeek-ui-v1.0.0-preview.pem。不要删除其他公钥。无需重启软路由。旧 COMPLETE 方案可能曾覆盖原版 LuCI 文件，已有该方案的路由器需先核对原生文件状态，不能直接覆盖升级。

## 6. 测试范围

登录、导航、原生插件、保存与应用、回退、深浅色、手机端、应用中心和网络连通性。当前是 Preview，不是实机验证后的稳定发行版。
