# TGEEK UI V1.0.14 Preview

当前测试版：V1.0.14。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.14-Install.md)
- [V1.0.14 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.14-preview)
- [OpenWrt 25 APK](release/v1.0.14/apk/)
- [OpenWrt 24 IPK](release/v1.0.14/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48792931527)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.14 更新

- 物理网卡与 PVE 宿主网卡使用紧凑 SVG 网口卡片，默认显示链路、协商速率、下载和上传速度及数据来源，无需逐个点击。
- 默认隐藏双工、MAC、驱动、累计流量等详情；点击网口展开，再次点击收起，实时刷新保留状态及外层组件。
- 流量仅使用唯一可关联的逻辑接口现有采样，明确来源；多接口或缺少可靠采样时显示 —，不把逻辑计数冒充物理口独立计数。
- TGEEK 品牌、UI 版本与原版 LuCI/OpenWrt 签名同行显示，由模板直接输出；窄屏自动换行。
- 保留 V1.0.13 直接导航渲染、拓扑分支布局、手机适配、原 PVE 配对、应用中心、配置及采集周期。
- 两种包构建及签名检查通过，实机显示和交互待验证。24.10 Firewall Fix 仍仅暂存，25.12.6 特定环境沿用 V1.0.11 单选安装限制。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.14.md)
