# TGEEK OpenWrt UI V1.0.3 COMPLETE r20

TGEEK LuCI 总览面板及配套登录页样式。安装包适用于**原版 OpenWrt 24.10.x 和 LuCI**，适合 x86 软路由。r20 登录页使用 TGEEK 设备线稿作为全屏壁纸，并随浏览器窗口调整；同时修复含登录壁纸文件时回滚清单拒绝恢复的问题。

当前安装包：[TGEEK_OpenWrt_UI_V1.0.3_COMPLETE_r20.tar.gz](release/TGEEK_OpenWrt_UI_V1.0.3_COMPLETE_r20.tar.gz)。完整安装与恢复步骤见下文。

## 功能

- LuCI 顶部「总览」入口、深墨绿主题、登录页全屏线稿壁纸和自适应登录卡片。
- 系统与硬件信息、CPU 每核心使用率、封装及核心温度、温度趋势。
- 本机温度优先读取 `coretemp` 等 hwmon 传感器；无本机温度时可使用已安装 TGEEK Panel 的 PVE 温度数据。两者均不可用时显示 `—`。
- NVMe 与 SATA 温度优先读取 hwmon，也可在设备已有 `smartctl` 和 `timeout` 时读取 SMART。PVE 环境可显示现有采集器提供的磁盘数据。
- Nikki 节点和策略组切换、测速记录、MosDNS 可用统计、WAN/LAN 与 PVE 网口信息。
- LAN 设备与 DHCP 租约、IPv4/IPv6 地址及约 5 秒周期的流量统计。

物理网口区域显示链路、协商速率、双工和累计 RX/TX，不显示实时物理口 RX/TX。PVE 的 nic0/nic1 信息依赖已有 `/usr/libexec/tgeek-panel-sensors` 的 `TGEEK_PVE.ports` 数据；没有该数据时退回本地接口信息。虚拟接口 `eth0/eth1` 不一定对应 PVE 实体口。

## 安装要求

- 原版 OpenWrt 24.10.x，已安装并可正常使用 LuCI。
- 以 root 登录。
- 安装脚本检查依赖：`curl`、`jsonfilter`、`uci`、`ubus`、`nft` 和 `tar`。缺失时先用固件对应的软件包管理器安装。
- 运行 `ubus list` 应能正常返回；系统 LuCI/rpcd 目录需存在。

本包不会修改 LuCI 登录认证模板或密码，也不会重启设备；安装完成会 reload rpcd。脚本不会直接重载 Nikki 或 MosDNS。切换 Nikki 设备代理规则可能影响网络连接。

## 下载并安装

把 `TGEEK_OpenWrt_UI_V1.0.3_COMPLETE_r20.tar.gz` 上传到路由器 `/tmp`。也可以在 Mac/Linux 终端用 SCP 上传（把地址替换为路由器实际地址）：

```sh
scp TGEEK_OpenWrt_UI_V1.0.3_COMPLETE_r20.tar.gz root@192.168.2.1:/tmp/
```

然后 SSH 登录路由器执行：

```sh
cd /tmp
tar -xzf TGEEK_OpenWrt_UI_V1.0.3_COMPLETE_r20.tar.gz
cd tgeek-openwrt-ui-v1.0.3-complete-r20
sh install.sh
sh verify.sh
```

安装成功后，在 LuCI 登录页按 **Ctrl+Shift+R** 强制刷新一次，清除浏览器旧样式缓存。登录后点击顶部「总览」。安装会在 `/root/tgeek-ui-backups/` 保存安装前备份，并记录最近备份位置到 `latest-full`。

## 覆盖升级

已由 TGEEK UI 登记安装过的版本可直接使用上面的 r20 安装步骤。新安装脚本会先备份当前版本和样式，再覆盖文件；升级后再次运行 `sh verify.sh`，最后强制刷新浏览器。

若安装提示发现**未登记的旧文件**并拒绝覆盖，请先检查残留文件和旧版本备份，不要直接删除或强行覆盖。确认处理旧补丁后再安装。

## 验证

`sh verify.sh` 会检查安装标记、必需文件、Shell 语法、LuCI 菜单、系统采集 JSON 和 LAN 计数状态。若系统没有 `stat`，验证脚本会改用 `ls` 检查首页文件权限。

CPU 温度可在路由器上查看：

```sh
/usr/libexec/tgeek-ui-temperature read
```

采集来源或缓存异常时可以清除临时温度来源状态，再读取一次：

```sh
/usr/libexec/tgeek-ui-temperature reset
/usr/libexec/tgeek-ui-temperature read
```

`source` 为 `local` 表示读取本机传感器，`pve` 表示使用 PVE 采集器。温度取决于设备实际传感器与当前负载。

## 回滚与卸载

从解压后的 r20 目录执行：

```sh
cd /tmp/tgeek-openwrt-ui-v1.0.3-complete-r20
sh rollback.sh
```

回滚会恢复最近一次安装前的 LuCI 文件和主题样式，且保留备份目录。`uninstall.sh` 使用相同快照恢复方式：

```sh
sh uninstall.sh
```

如果要长期保留恢复能力，请勿删除 `/root/tgeek-ui-backups/` 中对应的完整备份目录。回滚应使用创建该备份时对应安装包目录中的脚本。

## 常见问题

**安装后登录页或面板样式没变化**

先执行浏览器强制刷新（Ctrl+Shift+R）。确认访问的是刚安装该版本的路由器地址；多个路由器使用相同地址或书签时尤其要核对设备。

**`verify.sh` 显示 ubus 或依赖错误**

在设备上确认 `ubus list` 正常，并安装脚本提示缺少的依赖。修复后再执行 `sh verify.sh`。

**CPU 温度显示 `—` 或显示 PVE 温度**

运行上面的温度读取命令。若来源是 `pve`，表示系统未检测到可读的本机 CPU 传感器，已回退至 PVE 数据；若是 `none`，设备当前没有可用的本机或 PVE 温度数据。

**LAN 速率显示 `—` 或 LAN 计数不可用**

首次采样、计数器重置时会短暂显示 `—`。确认 LAN 接口和 nftables 正常；软件/硬件流量分载可能使部分流量绕过统计。

## 安装包文件

- `install.sh`：检查环境、备份并安装。
- `verify.sh`：只读检查安装结果。
- `rollback.sh`：恢复最近一次安装前快照。
- `uninstall.sh`：调用回滚逻辑恢复安装前状态。
- `payload/`：安装到 OpenWrt 的 LuCI 页面、样式、菜单、权限和采集程序文件。

安装和回滚均针对本包登记的路径。请保留安装目录及备份，以便后续恢复。
