# TGEEK UI V1.3.0 第四阶段：真实设备验证手册

## 1. 验证目标与边界

本阶段验证真实设备和真实链路，不把解析器 fixture 或 GitHub Actions 通过当成硬件兼容认证。

- 唯一开发分支：`develop/v1.3.0-wireless-engine-v1.2.28`。
- V1.2.28 正式发布分支不修改；完整 UI 回退使用 V1.2.28 的 IPK/APK。
- 新引擎安装后默认关闭；生产路由器默认仍由旧版无线采集。
- 不修改 OpenWrt 网络、防火墙、DHCP、路由、hostapd、交换机 FDB 或 PVE 配置。
- 只有在测试设备、维护窗口和 V1.2.28 完整回退包均准备好后，才启用 V1.3.0。
- 不在聊天、Issue 或测试记录中提交 AP 密码、Cookie、Token、SNMP community、SSH 私钥或完整密钥文件。

## 2. 品牌与型号验证清单

| 品牌 / 协议 | 本阶段目标 | 必须记录 | 当前硬件状态 |
|---|---|---|---|
| Linksys JNAP | MX5300 控制器、Mesh 节点、终端父级 | 型号、固件、JNAP 登录、节点 ID、客户端表、断开语义 | 待实机 |
| ASUS AiMesh | AiMesh 主路由及子节点 | 型号、固件、客户端父级、频段、BSSID、离线语义 | 待实机 |
| 小米 MiWiFi | 实际使用的路由/AP 型号 | 型号、固件、登录挑战、设备列表、在线字段 | 待实机 |
| TP-Link Omada | 控制器及受管 AP | 控制器版本、AP 型号、Site、客户端分页和漫游 | 待实机；仅覆盖 Omada API |
| H3C SNMP / SSH | NX54 优先，其次其他实际型号 | 型号、固件、SNMP OID 或只读 SSH 输出、状态字段 | NX54 尚无实机数据 |
| 锐捷 SSH | 实际 AC/AP 型号 | 型号、固件、只读命令输出、AP/客户端父级 | 待实机 |

注意：TP-Link 独立家用 AP 不属于当前 Omada Provider 的兼容承诺；同品牌不同型号、固件和控制器版本必须分别记录。不能因一个型号通过就标记整个品牌通过。

## 3. 启用前检查

建议先在非生产路由器或维护窗口验证。确认 AP 管理地址属于受支持的私网 IPv4，协议、只读账号及凭据已在路由器本地配置。不要把配置文件原文发出来。

在 OpenWrt 上执行只读检查：

```sh
date
ubus call system board
uname -r
/usr/libexec/tgeek-wireless-engine-mode status
ls -l /etc/tgeek-panel/access-points.json
ls -l /etc/init.d/tgeek-wireless-engine
```

`access-points.json` 可能包含认证信息，只检查文件是否存在，不要 cat、复制或上传其内容。

确认回退命令可用：

```sh
/usr/libexec/tgeek-wireless-engine-mode disable
/usr/libexec/tgeek-wireless-engine-mode status
```

确认状态为 `mode=legacy` 后，再按测试计划启用：

```sh
/usr/libexec/tgeek-wireless-engine-mode enable
/usr/libexec/tgeek-wireless-engine-mode status
```

## 4. AP 单独重启恢复

目的：验证 AP 重启期间 OpenWrt 和 V1.3.0 daemon 不重启，AP 恢复后重新读取当前客户端表。

1. 选一台可维护的 AP 和一台测试终端；不要同时重启全部 AP。
2. 记录重启前客户端的当前 AP、频段、SSID（可脱敏）和最后采集时间。
3. 只重启该 AP，保持 OpenWrt 不重启；不要手动重启无线采集服务。
4. 观察 AP 不可达期间状态：失败不能刷新 last_seen；不能把旧数据伪装成新数据；不能因空表直接清除历史关联。
5. AP 恢复后等待独立调度重试，检查客户端表是否自动重新读取。
6. 如果终端自动漫游到了另一台 AP，应该显示新 AP 父级；如果终端确实未重新关联，不得误报在线。
7. 记录 AP 恢复耗时、成功采集时间、终端状态和父级变化。

通过标准：无需重启 OpenWrt、无需人工重启 daemon；AP 恢复后由下一轮采集重新发现当前客户端。旧时间戳不得被失败请求或空响应刷新。

## 5. OpenWrt 单独重启恢复

目的：验证 AP 保持运行时，OpenWrt 重启后历史关系恢复并重新读取 AP 当前客户端表。

1. 先记录当前 AP 与终端关系。
2. 仅重启 OpenWrt，AP 保持供电和运行；此操作只在测试设备或已批准维护窗口进行。
3. OpenWrt 启动后确认模式标记仍在、procd 服务启动。
4. 历史记录应先以 historical / unknown 形式恢复，不能仅凭历史记录直接显示实时在线。
5. 后台重新轮询 AP；只有 AP 当前客户端表确认后，终端才回到 current / online。
6. 不要求终端重新连接 Wi-Fi，也不要求重启 AP。

通过标准：无需重启 AP 或重新连接终端，OpenWrt 能重新发现 AP 当前已连接终端；历史数据不会冒充实时数据。

## 6. 跨 AP 漫游

1. 准备两台已配置的 AP（AP-A、AP-B）和一台测试终端。
2. 终端先连接 AP-A，记录关联。
3. 在不关闭 Wi-Fi 的情况下移动到 AP-B 覆盖区域，等待终端自然漫游。
4. 检查终端父级是否从 AP-A 更新到 AP-B。
5. 检查 AP-A 后续上报的显式断开，不能覆盖 AP-B 的新鲜关联。
6. 若同一采样时刻两个 AP 都报告同一终端，系统应保留无线判断但将 AP 父级标记为 unresolved，不可随意猜测。
7. 测试随机 MAC：同一 SSID 下使用终端当前稳定的私有地址，不要求关闭系统隐私功能；记录 MAC 是否在测试期间变化。

通过标准：新 AP 的新鲜证据优先；旧 AP 的断开不能把仍连接新 AP 的终端标记离线；无充分证据时不猜父级。

## 7. 交换机物理端口定位回归

目的：验证 AP 节点挂到真实交换机物理端口，终端挂到 AP，而不是把无线终端误认成交换机有线端口设备。

记录以下真实信息：

- 交换机品牌、型号、固件。
- AP 上联的交换机端口号（例如现场确认的端口 4，必须以交换机当前状态为准）。
- AP 有线 MAC、管理 IP、交换机 FDB / LLDP 证据和采集时间。
- AP 下游无线终端的关联证据。

检查顺序：

1. 从交换机管理界面或只读 CLI 确认 AP 上联端口及链路状态。
2. 对比 TGEEK 物理拓扑：AP 应位于对应交换机端口下。
3. 无线终端应位于 AP 下游，不应被标记为直接插在交换机端口的有线终端。
4. AP 断开、恢复后重新检查端口定位；短暂 FDB 老化不能导致 AP 被移动到错误端口。
5. 终端离线后不能仅因旧 FDB 项被重新归类为在线有线设备。
6. 手动定位、自动定位、历史定位应明确区分，不能把推断结果标成实时物理证据。

OpenWrt 侧只读辅助命令：

```sh
ip -br link
bridge link
bridge fdb show
cat /var/run/tgeek-topology/sample
```

交换机 CLI 命令因品牌型号不同，不使用未经确认的通用写命令。

## 8. PVE 虚拟网络隔离回归

目的：确认无线引擎不污染 PVE 虚拟网络、OpenWrt 虚拟网卡和交换机物理端口关系。

在 PVE 主机只读采集：

```sh
qm config 100
ip -d link show vmbr0
ip -d link show vmbr1
bridge link
ip -br link
```

如实际 VM ID 或 bridge 名称不同，以现场配置为准。

通过标准：

- PVE VM、vmbr0/vmbr1、OpenWrt 虚拟 NIC 的关系保持原样。
- AP 不会仅因 IP/ARP/FDB 相邻而被错误挂到 PVE 虚拟网卡。
- 折叠 PVE VM 不应连带折叠 OpenWrt 或物理交换机。
- 无线引擎快照不包含 switch FDB 或 PVE 记录；拓扑桥只输出 AP 节点和当前无线终端。
- 原交换机端口采集和 PVE 采集模块哈希回归通过。

## 9. 证据采集

在 OpenWrt 上采集以下只读输出（按测试节点分别保存）：

```sh
date
ubus call system board
uname -r
/usr/libexec/tgeek-wireless-engine-mode status
ps w | grep -E '[t]geek-wireless-engine|[t]geek-topology'
[ -r /var/run/tgeek-wireless/engine.json ] && cat /var/run/tgeek-wireless/engine.json
[ -r /var/run/tgeek-topology/sample ] && cat /var/run/tgeek-topology/sample
logread | grep -Ei 'tgeek-wireless|tgeek-topology' | tail -n 100
ip -br link
bridge link
bridge fdb show
```

这些输出可能含 MAC、IP、设备名、SSID 和网络结构。分享前请一致性脱敏；需要比较漫游时，同一终端在不同快照中使用同一个替代标识即可。绝不提供密码、Token、Cookie、SNMP community 或私钥。

## 10. 测试记录模板

每个品牌型号单独填写：

| 字段 | 记录 |
|---|---|
| 品牌 / 型号 / 固件 |  |
| 控制器型号 / 版本 / Site（如适用） |  |
| 协议（JNAP / AiMesh HTTP / MiWiFi / Omada / SNMP / SSH） |  |
| 认证结果（只填成功/失败，不填凭据） |  |
| AP 节点识别与父级 |  |
| 客户端表、频段、BSSID 解析 |  |
| AP 单独重启恢复 |  |
| OpenWrt 单独重启恢复 |  |
| 跨 AP 漫游 |  |
| 显式断开与空响应处理 |  |
| 交换机物理端口定位 |  |
| PVE 隔离回归 |  |
| 连续运行时长 / 错误日志 |  |
| 结论（未测试 / 通过 / 失败 / 部分通过） |  |
| 证据文件名与采集时间 |  |

## 11. 回退与正式发布门槛

出现终端大量误报、AP 节点错挂、交换机端口漂移、PVE 拓扑变化、daemon 持续崩溃或资源异常时，立即执行：

```sh
/usr/libexec/tgeek-wireless-engine-mode disable
/usr/libexec/tgeek-wireless-engine-mode status
```

确认回到 `mode=legacy`。此操作停止新 daemon 并恢复旧版 AP 采集路径，不卸载 UI，也不修改交换机/PVE 配置。

正式发布前必须满足：

- 计划支持的每个具体型号/固件都有实机记录；未测试型号明确列为未认证。
- AP-only reboot 和 OpenWrt-only reboot 均通过。
- 跨 AP 漫游与显式断开竞态通过。
- 交换机真实物理端口定位通过。
- PVE 虚拟网络隔离通过。
- 24 小时连续运行无持续崩溃、快照损坏或状态时间戳异常。
- IPK/APK 构建、校验和、安装文档和回退说明全部通过。
- 只有经过实机验证的型号才能列入正式兼容清单。
