# V1.2.27 PVE CPU Host 与 OpenWrt 物理机识别

- OpenWrt 裸机：本机 DMI 厂商/产品/主板身份存在，且无虚拟机标志和 hypervisor CPUID 标志时识别为 `physical`。CPU 的 `vmx/svm` 仅表示虚拟化能力，不作为虚拟机判据。
- PVE OpenWrt VM：即使 CPU 类型设为 `host`，仍通过 QEMU/KVM DMI 或 hypervisor CPUID 标志识别为 `qemu_candidate`；配对仍需认证 PVE Exporter 拓扑唯一匹配本机 UUID 或网卡 MAC。
- VMware、VirtualBox、Hyper-V、Xen 等其他虚拟化环境不开放 PVE 配对。DMI 不可用且缺少虚拟化证据时返回 `physical_or_unknown`，不猜测。
- 物理机模式隐藏 PVE 配对入口，继续使用内嵌 TGEEK Panel 本机硬件采集，包括 SATA/NVMe/USB 块设备信息，以及硬盘/控制器提供的 SMART 和温度数据。
- 不扫描或修改 Ubuntu/PVE 宿主机，不修改 CPU、网络、磁盘配置。实体机温度读取能力取决于硬件、驱动和 USB 硬盘盒 SMART 透传。
- 自动环境识别测试及 OpenWrt 24 IPK、25 APK 构建通过；物理设备实机显示仍待验证。
