# TGEEK UI V1.0.16 Preview

当前测试版：V1.0.16。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.16-Install.md)
- [V1.0.16 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.16-preview)
- [OpenWrt 25 APK](release/v1.0.16/apk/)
- [OpenWrt 24 IPK](release/v1.0.16/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48803479795)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.16 更新

- 实体机、未知环境及明确其他虚拟化平台隐藏 PVE 配对和宿主网卡，停止 PVE metrics、拓扑请求与宿主轮询；保留原有 UCI 配置。
- Proxmox DMI 可配对；普通 QEMU/KVM 作为候选显示验证入口，新配对需通过认证 exporter 拓扑唯一匹配本机 UUID/MAC。既有配对继续沿用，原拓扑身份校验保留。
- 删除总览重复品牌署名，仅保留主题统一底部签名。
- 网络拓扑标题、缩放、适应、全屏、刷新、更多与简短采样状态合并一行；统计、图例、来源及高级操作默认隐藏，按需展开；窄屏工具栏可横向滑动。
- 保留 V1.0.15 拓扑识别、网卡预览、采集频率、设备配置及原有应用中心。普通 KVM 无法仅凭 DMI 区分 PVE，旧 exporter 缺少拓扑时首次配对可能被拒绝；实机显示和识别仍待验证。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.16.md)
