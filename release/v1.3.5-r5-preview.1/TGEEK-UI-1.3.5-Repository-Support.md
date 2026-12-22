# TGEEK UI 1.3.5：设备分流、Docker 防火墙和 OAF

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

[OAF 上游发布页](https://github.com/destan19/OpenAppFilter/releases)需要同时匹配 OpenWrt 版本、CPU 架构和内核模块 ABI。25.12.7 / x86_64 / 6.12.122 在已检查的上游 Release 中没有对应的现成包，不能直接拿 25.12.6 / 6.12.112 的内核模块安装。正在使用 25.12.7 官方 SDK 对上游源码进行构建与兼容性验证；构建完成也仍需真实设备验证模块加载及过滤行为。
