# TGEEK UI V1.0.18 Preview

当前测试版：V1.0.18。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.18-Install.md)
- [V1.0.18 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.18-preview)
- [OpenWrt 25 APK](release/v1.0.18/apk/)
- [OpenWrt 24 IPK](release/v1.0.18/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48857284467)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.18 更新

- 终端设备上传、下载速率后台采样由 5 秒调整为 2 秒目标周期，复用原有按需流量 worker；前端维持 2 秒读取。
- 使用实际经过时间计算速率，不固定除以 2；允许 0.2 秒调度误差以减少跳过整轮采样。
- conntrack 达 50000 条或容量 60% 时仍采用 10 秒保护；单实例锁避免重叠扫描，页面停止读取后沿用 6 秒退出机制。
- 物理网卡、CPU/温度、网络拓扑、PVE、Web/SNMP 交换机识别及其他功能保持不变。
- conntrack 为路由器可见流量估算，不覆盖全部硬件卸载或交换机内部直转流量。实际采样间隔受设备负载、扫描耗时和浏览器调度影响，实机精度与性能待验证。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.18.md)
