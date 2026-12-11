# TGEEK UI V1.0.13 Preview

当前测试版：V1.0.13。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.13-Install.md)
- [V1.0.13 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.13-preview)
- [OpenWrt 25 APK](release/v1.0.13/apk/)
- [OpenWrt 24 IPK](release/v1.0.13/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48788798319)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.13 更新

- 恢复 V1.0.11 树形拓扑及真实链路判断，保留简洁工具栏；同层节点间距增加，按父节点独立划分下挂区域，少量终端一排，较多优先两排，空间不足继续换行。
- 物理网卡端口改用内联 SVG 和组件独立样式，标题简化为「物理网卡」；PVE 宿主及虚拟网卡独立分类。
- 物理端口与流量卡片按内容自然撑开，取消内部固定高度和滚动限制；实时刷新保留选中端口和外层组件，仅在网卡清单变化时重建对应面板。
- TGEEK 自有头尾模板直接读取 LuCI 授权菜单树，避免先绘制原版菜单再转换；CSS 版本化，异常才回退原生菜单。保留原生 LuCI/OpenWrt 版本、权限和警告。
- 继承手机适配、品牌 Logo、橙色分隔线、TGEEK · 钛极生活页脚及原 PVE 配对、应用中心、采集周期。未覆盖原版 LuCI 文件。
- 构建及签名校验通过；首屏模板兼容性、实机拓扑、端口显示及滚动稳定性待验证。24.10 的 Firewall Fix 仍仅暂存，25.12.6 特定环境沿用 V1.0.11 单选安装限制。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.13.md)
