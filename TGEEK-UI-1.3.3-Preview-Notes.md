# TGEEK UI V1.3.3 r8 预览版

逻辑接入图中，PVE 每个 WAN 接口直接连接自己的互联网节点，保留 net1 · eth1 等网卡映射。公网 IP、运营商及拨号状态只在互联网卡片显示。物理接口图保持原样。

构建流程包含 62 组模拟布局测试。实机验证时，请检查 PVE 展开与折叠时的走线、WAN 上联、相邻 AP、Docker bridge 与 host 各自下属容器的连线和换行位置。H3C Magic NX54 仍仅支持只读 Web 探测。

[安装及回退说明](./TGEEK-UI-1.3.3-r8-Preview-Install.md)。生产环境建议继续使用 V1.3.2。
