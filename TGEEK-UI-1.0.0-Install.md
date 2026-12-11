# TGEEK UI V1.0.0 Preview 安装说明

适用于原版 OpenWrt 24.10.x (IPK) / 25.12.x (APK)，优先在 x86/64 测试路由或 PVE 验证。软件包为架构无关的 UI、脚本，其他架构未实测。无需刷机，不修改原生网络配置或覆盖原版 LuCI 文件。

## 下载
- [OpenWrt 24 IPK 安装包（构建成功）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470/artifacts/16488307003)
- [新版 IPK / APK 构建及 Artifacts](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470)
- [OpenWrt 25 APK 安装包（构建、签名、属主校验均通过）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470/artifacts/16488438709)
- 仓库为私有仓库，需在登录 GitHub 的浏览器下载。不要把 GitHub token 保存到路由器。解压相应 Artifacts，将文件 SCP 上传至 /tmp。不要混用不同构建的 APK 与公钥。

## 安装前
通过 LAN SSH 登录测试设备，保持原生 Bootstrap 可用。若已安装历史 COMPLETE 版本，先确认原版文件是否被修改，不覆盖安装。应用中心不会自动安装全部插件。

## OpenWrt 24.10.x
```sh
cd /tmp
sha256sum -c SHA256SUMS
opkg update
opkg install ./luci-theme-tgeek_1.0.0-1_all.ipk ./luci-app-tgeek-ui_1.0.0-1_all.ipk
```

## OpenWrt 25.12.x
确认同一 GitHub 构建下载的公钥来源可信。本预览版使用每次构建独立签名密钥，只发布公钥；不要使用 --allow-untrusted。下列命令先验证摘要并导入该构建的公钥，再验证 APK。
```sh
cd /tmp
(
  set -e
  sha256sum -c SHA256SUMS
  test -s tgeek-ui-preview.pem
  mkdir -p /etc/apk/keys
  cp tgeek-ui-preview.pem /etc/apk/keys/tgeek-ui-preview.pem
  chmod 644 /etc/apk/keys/tgeek-ui-preview.pem
  apk verify ./luci-theme-tgeek-1.0.0-r1.apk ./luci-app-tgeek-ui-1.0.0-r1.apk
  apk update
  apk add ./luci-theme-tgeek-1.0.0-r1.apk ./luci-app-tgeek-ui-1.0.0-r1.apk
)
```
公钥导入仅在信任该构建发布者后操作；此操作修改 APK 信任库。后续预览构建需核对新的公钥。签名通过不代表实机兼容性已经验证。

## 启用 UI
安装成功后：
```sh
uci set luci.main.mediaurlbase='/luci-static/tgeek'
uci commit luci
```
浏览器强制刷新，无需重启路由器。应用中心入口：系统 → TGEEK Applications。主题可独立安装。第三方应用下载暂存于 /tmp/tgeek-apps/，应用安装路径保留原版。官方插件走原生软件包管理器；高风险脚本及未验证附件仅暂存。

## 回退
```sh
uci set luci.main.mediaurlbase='/luci-static/bootstrap'
uci commit luci
```
刷新确认原版正常后，可使用 opkg remove luci-app-tgeek-ui luci-theme-tgeek 或 apk del luci-app-tgeek-ui luci-theme-tgeek 卸载。确认不再需要该预览签名后可删除 /etc/apk/keys/tgeek-ui-preview.pem。不要清理其他公钥或整个 /tmp。

## 测试重点
原生登录、导航、深浅色、移动端、保存/应用/回滚、已有插件、应用中心下载及安装、性能和网络连通性。当前为 Preview，未完成实机认证。
