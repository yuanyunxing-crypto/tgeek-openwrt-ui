# TGEEK UI V1.1.2 Preview

当前测试版：V1.1.2。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.1.2-Install.md)
- [V1.1.2 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.1.2-preview)
- [OpenWrt 25 APK](release/v1.1.2/apk/)
- [OpenWrt 24 IPK](release/v1.1.2/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48963570772)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.1.2 更新

- 系统总览固态与磁盘硬件区域合并型号、容量及对应温度，减少重复展示。
- 设备路径、总线类型、温度测点及来源收起至详情或悬停提示，保留原数据与过期标识。
- 按实际设备名匹配本机温度；NVMe 控制器只有唯一命名空间时合并，未匹配温度独立展示，PVE 宿主温度不混入来宾磁盘。
- 其他 V1.1.1 功能、逻辑接口预览、硬件采集、数据计算及刷新周期保持不变。无新增采集请求。
- 已修复首次构建源码转义错误，静态检查、回归测试、IPK/APK 构建和签名验证通过；实际设备显示及多盘匹配仍待实机验证。

[修复说明](native-ui/UI-FIX-1.1.2.md) · [上一版 V1.1.1](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/tree/release/v1.1.1)
