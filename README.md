# TGEEK UI V1.1.1 Preview

当前测试版：V1.1.1。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.1.1-Install.md)
- [V1.1.1 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.1.1-preview)
- [OpenWrt 25 APK](release/v1.1.1/apk/)
- [OpenWrt 24 IPK](release/v1.1.1/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48961287516)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.1.1 更新

- 系统总览统一主题字体、字重、字号、间距和卡片样式，适配深浅色及窄屏。
- 逻辑 LAN/WAN 接口采用紧凑图标卡片，IPv4 独立预览；累计流量、协商链路等详情默认折叠。
- 固态与磁盘硬件下新增逻辑接口实时预览，复用现有数据，每 2 秒同步，不增加采集请求。
- 访问与应用监控采用局部 DOM 更新，尽量保留阅读锚点、滚动位置、筛选及折叠状态；交互期间延后绘制。来源、统计范围、接口清单等说明默认折叠。
- 硬件采集、数据计算、采样频率、WAN 去重、拓扑、链路记忆、PVE、自定义应用中心及原有配置保持不变。实际桌面及手机布局、滚动表现仍待实机验证。

[修复说明](native-ui/UI-FIX-1.1.1.md) · [上一版 V1.1.0](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.1.0)
