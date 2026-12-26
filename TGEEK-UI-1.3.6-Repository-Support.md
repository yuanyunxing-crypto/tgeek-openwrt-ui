# TGEEK UI 1.3.6：设备分流、Docker 防火墙和 OAF

本文记录仓库支持改动和测试边界。设备分流和 Docker 修复不会修改现有的主题、无线引擎或流量统计功能。

## Nikki 设备分流

- 仓库：[TGEEK Nikki 设备分流](https://github.com/yuanyunxing-crypto/tgeek-nikki-device-routing)。
- 在软件中心勾选「Nikki 设备分流」并安装。缺少 Nikki 时，任务会通过 Nikki 官方软件源一并安装前置应用；已安装时保留现有 Nikki 配置。
- 当前仓库没有 GitHub Release，因此暂用仓库固定提交中的 0.1.8 软件包，界面显示「仓库固定版本」，不将它称为最新版本。
- OpenWrt 25.12 使用仓库现有的签名 APK；安装前校验文件摘要和包签名。OpenWrt 24.10 使用仓库固定的 IPK 并校验文件摘要。
- 后续优先识别项目 GitHub Release。新 APK 应由该版本支持的可信公钥签名；更换公钥时，需要同时更新 UI 内置公钥并重新验证。
- 独立验证范围：OpenWrt 24.10.8 和 25.12.7 官方 x86/64 用户空间中完成依赖安装和软件包安装；不代表其他架构或实际分流规则已经实机验证。

## Docker 防火墙修复

仓库：[TGEEK Docker Firewall Fix](https://github.com/yuanyunxing-crypto/TGEEK-Firewall-Fix/tree/main/docker-firewall-fix-v1.1.3)。这是 Docker 防火墙修复，不是 OAF 增强补丁。

OpenWrt 25.12.7、x86/64、6.12.122 的「Firewall Fix」入口可下载并校验 V1.1.3，暂存位置会显示在任务日志中。当前只暂存，不自动执行修复脚本。上游 README 标注的验证环境是 OpenWrt 25.12.6 / x86_64 / Docker 29.6.1，尚不能据此确认 25.12.7 实机兼容。

从日志中找到文件路径后，先查看压缩包内容及上游 README；如需进一步排查，在本地维护时运行上游的只读预检 `sh install.sh` 并保存输出。预检通过不等同于证明该版本在所有固件和 Docker 配置上可用；执行上游 `--apply` 会修改 Docker / FW4 设置，可能影响网络或容器。

## OAF

[OAF 上游发布页](https://github.com/destan19/OpenAppFilter/releases)的内核模块必须与 OpenWrt 版本、目标架构及完整内核 ABI 相匹配。软件中心对 OpenWrt 25.12 x86_64 使用对应的已发布签名包，找不到匹配项时停止安装。

| OpenWrt | 内核 | 已验证的软件包依赖 ABI |
| --- | --- | --- |
| 25.12.6 x86_64 | 6.12.112 | `6.12.112~b4125196ecec75391093e1e2edeba490-r1` |
| 25.12.7 x86_64 | 6.12.122 | `6.12.122~4ccadfe0a10b67abfe7925d582844108-r1` |

25.12.6 包来自上游的对应发行包并由 TGEEK 重新签名；25.12.7 包使用 OpenWrt 官方 SDK 和 OAF 固定源码编译、签名。两个软件包均在对应官方用户环境通过了软件中心下载、SHA256、签名和依赖安装检查；检查时禁用了安装脚本，没有在真实路由器加载模块或验证过滤效果。

GitHub Release API 可用时，软件中心按完整 ABI 选择符合规范的发布包；API 不可用时，上述两个版本可使用固定摘要回退。将来新的官方 25.12.x x86_64 内核，必须先有匹配其完整 ABI 并按相同格式发布的包，才能自动选择；UI 不会自动编译尚不存在的包。定制内核、其他系统版本及 CPU 架构需要对应软件包与验证。

在「软件下载」检查更新、勾选 OAF 并安装。安装可能启动 OAF 服务并调整流量卸载，请在维护时间内进行；实际过滤、吞吐量和对现有网络的影响需要在设备上验证。
