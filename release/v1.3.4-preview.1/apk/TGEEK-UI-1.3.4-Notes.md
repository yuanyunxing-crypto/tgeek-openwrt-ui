# TGEEK UI V1.3.4 Preview 1

进入「软件下载 → 内置应用」，点击「检查更新」。该操作刷新当前软件源索引，不安装软件。发现新版后，对应行显示当前版本、目标版本和「更新」按钮。确认后执行单项预检及系统配置备份，服务可能短暂中断。检查结果有效 30 分钟。配置备份不包含容器数据和全部应用数据。

- 官方软件包、已配置订阅的 Nikki 和原版 MosDNS 按本机软件源检查。TGEEK 独立包和 DiskMan 按本版内置校验清单比对，不自动追踪未审核的 GitHub 新包。
- OAF 内核组件、脚本、自定义应用继续手动维护。没有候选版本不代表上游没有新版本。
- 保留原版 MosDNS。旧 TGEEK MosDNS 下载项替换为 [TGEEK DNS Engine Preview 3](https://github.com/yuanyunxing-crypto/tgeek-dns-engine/tree/release/v2.1.0-preview.3)（2.1.0-r4）。单独勾选安装，需预装 python3、bind-dig、luci-base、rpcd。安装不自动接管 DNS，不迁移旧补丁。已有生产事务时先核实状态。安装后若菜单未刷新，可在维护窗口重启 rpcd 并重新登录 LuCI。
