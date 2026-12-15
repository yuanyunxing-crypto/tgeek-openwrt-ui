# V1.2.23 自动 SNMP 终端速率与 AP 接入边界

复用已启用 SNMP 配置，人工端口不再必填；自动候选需本机邻居 MAC 与完整 FDB 唯一映射及 Counter64 两次有效样本，明确标注候选端口关联而非独立终端流量。排除已知 AP、无线历史、共享口、上联、PVE 和冲突；无线计数优先。普通 snmpwalk 单次上限 3 秒、批量 1.8 秒，原 10 秒尝试及独立后台、单实例、快照过期不变；失败阶段记录至 /tmp/tgeek-panel/traffic/switch-diagnostics.json，无认证信息。仍要求完整 FDB/Q-FDB 与不连续计数；不支持时保留原估算。已知 AP 上联下无关联终端归入接入待辨组，不推定无线或有线；历史无线保留，当前明确关联优先。不改变拓扑布局、PVE、网卡、其他采集周期与应用。保留 V1.2.22、V1.2.21 回退。实机待验证。

## 领势 MX5300 及 H3C Magic

GetDevices3 连接字段和 MAC 格式归一化；缺少父级但明确无线时保留无线待定位；未知类型仅保留诊断，不写死设备。已有 Linksys 缓存周期内增加一次只读 GetNodesWirelessNetworkConnections 查询，仅接受带有效近90秒 epoch 或 ISO 8601 UTC/时区时间戳的站点记录，不执行 Refresh/Set。依据：https://github.com/uvjim/pyvelop/blob/main/pyvelop/action_registry.py 。未验证时间戳或固件不支持则保留原路径。缓存新增 linksys_diagnostics 和 linksys_pending_clients。共享 FDB 中间组同样纳入 AP 边界，交换机完整 uplink_port ID 纳入速率排除。

H3C Magic NX54 增加显式实验性管理可达性诊断，依据官方用户手册 https://wwwsg.h3c.com/cn/d_202206/1628899_30005_0.htm 。官方文档未确认原厂固件可公开读取无线客户端的 API；未实现原厂 NX54 自动无线客户端采集，不发送密码、不使用猜测的 CGI、不启用服务；企业 H3C SNMP/SSH 路径不变。实机未验证。其他品牌不改。

公开 pyvelop 代码使用 ISO 8601 站点时间戳；新增严格时区/日期解析，保留数值 epoch 兼容，旧记录不生成新关联。未调用刷新或配置写入接口。
