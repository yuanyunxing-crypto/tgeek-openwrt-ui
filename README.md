# TGEEK UI V1.1.6 Preview

当前测试版：V1.1.6。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.1.6-Install.md)
- [V1.1.6 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.1.6-preview)
- [OpenWrt 25 APK](release/v1.1.6/apk/)
- [OpenWrt 24 IPK](release/v1.1.6/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48985085659)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.1.6 更新

- 一级菜单「软件下载」改为「仓库」，「应用程序」改为「应用」，原系统子菜单及页面标题不变。
- 自定义软件源新增原生 IPK/APK 类型，支持分支、架构、多个地址、签名公钥、SHA256 及 {release}/{arch} 模板。
- 保存来源不启用；用户核对公钥后明确启用并更新，更新失败回滚新建源文件和新建公钥。停用仅移除独立 TGEEK 源文件，保留公钥。
- 自定义应用支持关联多个依赖源，原生源模式隐藏无关下载字段，安装前检查依赖源已启用；原 GitHub、HTTPS、源码暂存及登记来源保持兼容。
- 增加 PassWall 配套源快速填写，依据项目公开 README，仅配置 passwall_luci 和 passwall_packages。
- 原内置应用、监控、拓扑和其他功能不变。IPK/APK 构建及静态回归测试通过；未在路由器上验证第三方源启用及安装。公钥获取摘要不能独立证明发布者身份。

[软件源说明](native-ui/UI-FEATURE-1.1.6.md) · [上一版 V1.1.5](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.1.5)
