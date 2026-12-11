# TGEEK UI V1.0.0 Preview

独立原生 OpenWrt LuCI 极简主题及应用中心。当前唯一维护版本为 V1.0.0 Preview，旧 COMPLETE 方案不再使用。

## 下载与安装
- [OpenWrt 24.10 IPK](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470/artifacts/16488307003)
- [OpenWrt 25.12 APK（含公钥）](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470/artifacts/16488438709)
- [完整安装文档](TGEEK-UI-1.0.0-Install.md)
- [成功构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48716458470)

私有仓库需登录下载。两个系统的安装包已构建成功；实机测试尚未完成。下载文件放在 /tmp，保持原生安装路径及软件包管理机制。

## 源码
- [独立主题与应用中心](native-ui/)
- [开发规范](design/TGEEK-UI-V1.0-SPEC.md)

不绑定 TGEEK Panel，不覆盖原生 LuCI，不新增常驻采集。第三方高风险安装脚本仅校验暂存。以安装文档为准。
