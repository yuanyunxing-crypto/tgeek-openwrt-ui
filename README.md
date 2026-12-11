# TGEEK UI V1.0.19 Preview

当前测试版：V1.0.19。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.19-Install.md)
- [V1.0.19 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.19-preview)
- [OpenWrt 25 APK](release/v1.0.19/apk/)
- [OpenWrt 24 IPK](release/v1.0.19/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48901978733)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.19 更新

- 终端静默、无流量或离线但租约仍有效时，保留最后一次有证据的 AP/Mesh、交换机端口、共享下游或唯一交换机推断节点。
- 接入介质待辨不再阻止已定位链路的记忆；历史路径单独标记，不冒充当前在线、已确认有线或物理直连。
- 新的有效接入证据更新归属，较弱同网段推断不覆盖已确认 AP/端口；旧 Web MAC 快照不刷新历史链路时间。保留仍存在的逻辑 VLAN 投影。
- DHCP 采集失败时仅沿用未过期历史租约；租约过期且无静态绑定、无活动证据继续清理。原有 RAM 快照存储方式不变，重启后重新积累证据。
- 终端网速 2 秒目标采样、拓扑 60 秒、PVE、UI、应用中心、现有配置和其他功能不变，不增加后台进程或磁盘写入。
- 实际嵌入 Lua 模块的连续静默、AP 漫游、待辨端口、推断路径、弱证据与租约过期等回归测试通过；IPK/APK 构建及签名检查通过，实机效果仍待验证。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.19.md)
