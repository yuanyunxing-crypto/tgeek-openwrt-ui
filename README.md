# TGEEK UI V1.0.15 Preview

当前测试版：V1.0.15。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.15-Install.md)
- [V1.0.15 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.15-preview)
- [OpenWrt 25 APK](release/v1.0.15/apk/)
- [OpenWrt 24 IPK](release/v1.0.15/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48801304314)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.15 更新

- 桌面页脚使用连续行内布局，TGEEK 品牌、UI 版本及原版 LuCI/OpenWrt 签名同行显示；窄屏允许换行。
- Web 在线交换机与已有无管理交换机推断节点参与唯一 LAN 候选归组。复用完整、新鲜、非零的终端流量快照及近期邻居应答作为活动证据。
- 已确认的 AP、FDB、历史链路及 PVE 归属优先；多个候选不猜测，不凭流量确认物理端口或无线介质，推断关系明确标注。
- 不新增后台扫描或采集频率，不强制安装 SNMP；保留 V1.0.14 网口实时预览、点击详情及原有配置。
- 两种包构建及 APK 签名检查通过；实机归组、电视无线关联与页脚显示仍待验证。24.10 Firewall Fix 仍仅暂存，25.12.6 特定环境沿用原单选安装限制。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.15.md)
