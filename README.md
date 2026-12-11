# TGEEK UI V1.0.17 Preview

当前测试版：V1.0.17。原生 LuCI 极简主题，内嵌 Panel r50 监控与应用中心，无需单独安装 Panel。

## 下载与安装
- [在线安装及升级文档](TGEEK-UI-1.0.17-Install.md)
- [V1.0.17 Release](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/releases/tag/v1.0.17-preview)
- [OpenWrt 25 APK](release/v1.0.17/apk/)
- [OpenWrt 24 IPK](release/v1.0.17/ipk/)
- [构建记录](https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/actions/runs/48850492492)
- [应用下载及原版安装教程](native-ui/APP-INSTALL-1.0.7.md)
- [PVE 配对](TGEEK-UI-PVE-Install.md)

## V1.0.17 更新

- Web 交换机新增用户名、密码及可选 HTTP Basic / Digest 自动认证，管理地址可按 IPv4 补全，MAC 表可选。
- 密码不回显，编辑留空保留已保存密码；切换无认证时删除 Web 凭据。认证请求限内网管理地址，不跳转、不走代理，HTTPS 校验证书。
- 修改其他设置不延长原 MAC 表快照有效期；保留 SNMP、无管理交换机推断及原采集周期。
- 继承 V1.0.16 PVE 环境识别、紧凑拓扑工具栏和统一底部签名。
- 普通厂商网页表单登录及自动读取 MAC 表仍需型号适配；HTTP 认证不代表已获取端口数据。实机认证与显示效果待验证。

[源码](native-ui/) · [修复记录](native-ui/UI-FIX-1.0.17.md)
