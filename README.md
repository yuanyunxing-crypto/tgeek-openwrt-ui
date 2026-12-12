# TGEEK UI V1.1.0 Preview

当前测试版：V1.1.0。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.1.0-Install.md)
- [V1.1.0 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.1.0-preview)
- [OpenWrt 25 APK](release/v1.1.0/apk/)
- [OpenWrt 24 IPK](release/v1.1.0/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48903652427)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.1.0 更新

- 新增自定义应用及软件源管理标签，原内置应用保留。
- 支持公共 GitHub Release 最新正式版、固定 tag、预发布查询，手动选择或替换多个资产；支持 HTTPS 下载目录及相对文件路径。
- IPK/APK 按系统、架构、内核及固定 SHA256 检查，原生包管理预检后安装；共享安装锁与日志。
- 源码、ZIP/TAR.GZ、脚本仅下载暂存；不自动执行、编译或更新。第三方源仅登记，原生源启用及签名公钥需手动配置。私有 GitHub 仓库查询暂不支持。
- 自定义记录保存在 /etc/tgeek-ui/custom-apps.json 和 custom-sources.json，不覆盖旧配置。继承 V1.0.19 拓扑、链路记忆、2 秒终端采样及 PVE 功能。实际路由器安装效果待验证。

[功能说明](native-ui/UI-FEATURE-1.1.0.md) · [上一版 V1.0.19](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.0.19)
