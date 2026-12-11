# TGEEK UI V1.0.7 Preview

当前测试版：V1.0.7。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.7-Install.md)
- [V1.0.7 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.7-preview)
- [OpenWrt 25 APK](release/v1.0.7/apk/)
- [OpenWrt 24 IPK](release/v1.0.7/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48731132063)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## 更新
应用中心所有分组列宽统一；新增 DiskMan；Nikki、设备分流、OAF、原版 MosDNS 组合包及 TGEEK Login、DDNS、WAN Guard 直接安装。第三方 APK 本次安装默认免签名，保留固定 SHA256 和依赖校验；官方软件源保持原生验证。OAF 严格检查完整内核 ABI，DiskMan 仅支持 25.12 x86_64。TGEEK MosDNS 自定义补丁与 Firewall Fix 脚本仍暂存。所有下载放在 /tmp，安装路径沿用原版。已通过 UI 包构建，第三方应用实际安装和页面显示仍待软路由测试。

[源码](native-ui/) · [设计规范](design/TGEEK-UI-V1.0-SPEC.md)
