# TGEEK UI 1.0.0 — 独立原生主题与应用中心（开发预览）

这是新版独立源码，不是根目录历史 COMPLETE 安装包的覆盖升级。
设计：极简浅色主界面、深墨蓝深色模式、48px 图标栏、190px 可折叠原生菜单、44px 顶栏。颜色 #2D5092 / #101B30 / #F58025。Logo 暂为简化占位图，最终品牌矢量资产需替换。所有前端资源本地加载。

## 原生架构
- luci-theme-tgeek 依赖原版 Bootstrap，直接 include 已安装的原生 header/footer，保留登录、权限、UCI 和回滚逻辑。仅自有 CSS/JS；不修改原生 LuCI 文件。
- luci-app-tgeek-ui 可单独安装，依赖原生 luci-app-package-manager。仅通过已有 LuCI CGI 执行受限脚本，任务仅按用户确认启动。
- 不安装额外常驻采集进程、cron 或网络配置补丁。
- 主题安装后只注册在 LuCI 样式列表，不自动切换，方便安全试用。

## 构建
在 Linux 非 root 构建机运行（需官方 SDK 所要求的编译依赖、Node.js、Python3、curl、zstd）：

    python3 native-ui/tests/check.py
    bash native-ui/tools/build-sdk.sh 24.10.5
    bash native-ui/tools/build-sdk.sh 25.12.6

SDK 文件及 SHA256 锁定官方发行目录。输出 native-ui/dist/<版本>/，IPK 或 APK 与 SHA256SUMS。APK 必须由可信签名密钥签名或使用设备已信任的发行方公钥；不可绕过签名校验。构建机若生成公钥，仅可分发公钥，不得发布私钥。源码为架构无关，其他架构和不同小版本仍需测试。

## 试用（完成构建并验证后）
将所需两个软件包下载至电脑并 SCP 到路由器 /tmp，或者使用原生「系统 → 软件包 → 上传软件包」安装。
24.10：opkg install /tmp/实际文件名.ipk。
25.12：apk add /tmp/实际文件名.apk（先确认信任的签名）。
安装后在「系统 → 系统 → 语言与界面」选择 TGEEK，浏览器强制刷新；应用中心位于「系统 → TGEEK Applications」。
私有仓库不能在路由器匿名 curl 下载，使用已登录 GitHub 的浏览器下载；不在路由器保存 GitHub token。

## 应用中心
16 个应用：Panel、Login、Nikki、Nikki 设备分流、MosDNS 基础版、TGEEK MosDNS、DDNS、Firewall Fix、WAN Guard、OAF、Docker、Aria2、Samba、Transmission、SQM、TTYD。另保留原生软件包管理入口。

- 官方源应用可直接安装。安装前刷新原生索引、检查可用包和可选语言包，调用原生依赖/签名预检，再调用原生安装 helper。不会改动原生源、缓存或应用安装路径。
- Panel、DDNS 和 24.10 设备分流采用锁定 SHA256 的公开附件，现有版本跳过，APK 必须通过设备原生信任检查。设备分流 IPK 要求 Nikki 已装。
- Login、Nikki、MosDNS 基础版、TGEEK MosDNS、Firewall Fix、WAN Guard、OAF，以及明确标记 unsigned 的设备分流 APK 只下载并校验暂存。不会自动执行 tar 包脚本、启用服务、安装内核模块或放宽签名验证。OAF 暂存要求固件 release、target 和 uname -r 全部精确匹配；未验证完整 ABI 前不自动装。
- 所有自定义任务文件放在 /tmp/tgeek-apps/job.*，目录 root:0700；下载成功后校验 SHA256。一次只运行一个 TGEEK 安装任务；已有安装版本不强制更新或降级。任务结束后停止前端轮询；失败日志及暂存附件保留在 /tmp。原生包管理器可能使用自身 /tmp 子目录。
- 官方或第三方软件包的安装钩子可能启动服务；请先在 LAN 管理连接确认。不要同时使用原生包管理器安装其他软件。当前批量操作不是原子事务，失败后需核对部分已安装软件。应用业务数据目录不由 UI 修改。

## 回退
在 LuCI 原生设置选 Bootstrap。若页面异常，可在 LAN SSH 执行：

    uci set luci.main.mediaurlbase=/luci-static/bootstrap
    uci commit luci

然后浏览器刷新；确认回退后再通过原生包管理器卸载 luci-theme-tgeek 或 luci-app-tgeek-ui。独立 UI 无需重启设备。不要直接覆盖或卸载历史 COMPLETE 安装包，先检查其备份与原生文件状态。

## 验证状态
当前为开发预览；源码、固定清单与构建配置不等于正式实机认证。必须分别验证 24.10.5、25.12.6、PVE 与物理机，原生保存/应用/回滚、移动端、深浅色、原生插件菜单、任务中断与空间不足。原生 sysupgrade 可能不保留第三方软件包，系统升级后按需重新安装 UI。
