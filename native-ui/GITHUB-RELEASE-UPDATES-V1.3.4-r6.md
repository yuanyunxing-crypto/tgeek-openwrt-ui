# V1.3.4-r6：六个自研插件 GitHub Release 动态更新

## 范围（固定）

仅接入以下六个仓库的正式 GitHub Release：

| 应用 ID | 仓库 |
|---|---|
| login | yuanyunxing-crypto/luci-app-tgeek-login |
| mosdns-rules | yuanyunxing-crypto/tgeek-mosdns-rules |
| ddns | yuanyunxing-crypto/tgeek-ddns-openwrt |
| device-routing | yuanyunxing-crypto/tgeek-nikki-device-routing |
| wan-guard | yuanyunxing-crypto/TGEEK-WAN-Guard |
| firewall-fix | yuanyunxing-crypto/TGEEK-Firewall-Fix |

**明确排除：** tgeek-dns-engine。不得请求其 Release API、不得在统一动态更新列表展示、不得卸载或改动已安装版本。其现有独立安装状态保持不变。

## Release 发现原则

- 正式版与开发预览版均可更新，包括 Preview、Beta、RC；draft 永远排除。选择最新发布时间且具有当前系统唯一匹配资产的 Release。

- 从 GitHub Releases 列表读取已发布版本；只接受 draft=false、prerelease=false。
- 不使用静态 assets.tsv 作为“最新版本”依据；assets.tsv 只允许保留首次安装的兼容性/安装材料，不可覆盖 Release 检查结果。
- 按应用、OpenWrt 分支、架构、包格式匹配资产；必须唯一匹配。
- 优先使用 GitHub Release asset 的 digest（sha256）；没有 SHA256 时拒绝自动更新，不降级为无校验下载。
- Release API 超时、限流、404、无匹配资产、多个匹配资产均显示明确检查失败，不得显示“已是最新”。
- 检查、下载、校验、安装均按单个应用隔离；失败不影响其他应用。
- 更新前重新读取 Release 并校验 tag、资产名、摘要与本次计划一致；安装后读取包管理器实际版本验证。
- OpenWrt 24.10 使用 IPK/opkg；25.12 使用 APK/apk。第三方 APK 的签名例外必须是单次、单文件、仅在 SHA256 校验后使用，不修改全局签名策略。

## 当前仓库前置条件

- Nikki Device Routing 已加入动态 Release 检查配置，但当前仓库 Releases 列表为空；虽有 release/ 目录文件，含 IPK 与签名 APK，但目录文件不等于 GitHub Release。因此动态更新检查会明确报错，不会回退到旧静态资产。需要在该插件仓库发布正式或预览 Release 并上传 IPK/APK 与 SHA256，才能启用动态更新。当前目录中存在 unsigned APK，禁止选择。
- Firewall Fix 使用 tar.gz 安装脚本，不是普通 IPK/APK。r6 已按 OpenWrt 分支动态选择 Release 资产：24.10 选通用 V1.4.8 并仅暂存；25.12.6 x86_64 / kernel 6.12.112 选 Docker 专用 V1.1.3。下载前校验 SHA256，执行仍须用户单独选择并在 LAN 维护窗口进行；检查更新绝不执行脚本。
- Login 当前正式 Release 为 v1.3.0；MosDNS Rules 为 v1.0.4；DDNS 为 v0.3.2-1；WAN Guard 为 v1.3.0；Firewall Fix 已有 v1.1.3 Release。版本读取必须来自 Release API，而不是 README 或静态清单。

## 验收

1. 六个应用逐项显示安装版本、Release 最新正式版本、检查时间、检查失败原因。
2. DNS Engine 不出现在动态更新列表且不产生 Release 请求。
3. 每个应用单独更新，SHA256 不匹配、资产缺失、版本回退、Release 预发布均拒绝。
4. Release API 失败时保留上次已知状态并显示“检查失败/状态过期”，不能误报无更新。
5. OpenWrt 24.10.x 与 25.12.x 的包管理器路径分别通过测试。
6. 完成 CI、包构建与安装/更新模拟测试后，才允许合并到发布分支并创建 V1.3.4-r6 Release。
