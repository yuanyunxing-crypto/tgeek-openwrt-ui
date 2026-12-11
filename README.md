# TGEEK UI V1.0.12 Preview

当前测试版：V1.0.12。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.12-Install.md)
- [V1.0.12 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.12-preview)
- [OpenWrt 25 APK](release/v1.0.12/apk/)
- [OpenWrt 24 IPK](release/v1.0.12/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48784108816)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.12 更新

- 手机和平板（≤900px）：双层抽屉导航、触控按钮、监控卡片、端口换行、应用中心纵向卡片及 PVE 表单适配。
- 拓扑默认收起高级工具，按真实连接深度同层排列，终端叶子集中底部；保留缩放、折叠、全屏及动态线路。
- UniFi 风格端口可视化，按真实协商速率着色，点击查看端口详情和关联逻辑接口流量；PVE 宿主单独分组，不将逻辑计数冒充物理端口计数。
- 首屏避免原版菜单闪现，异常时保留原生菜单回退；自定义 Logo 保留橙色分隔线。
- 页脚增加 TGEEK · 钛极生活及当前 UI 构建版本，保留原生 LuCI/OpenWrt 版本信息。
- 继承 V1.0.11 防火墙安装及 PVE 功能：25.12.6 x86_64 / 6.12.112 / Docker 29.6.1 的 Firewall Fix 支持单选安装，可能重载防火墙或重启 Docker；24 仍暂存。未新增采集进程。尚未实机验证手机浏览器、拓扑渲染及端口刷新；SNMP 交换机端口面板及历史曲线未加入。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.12.md)
