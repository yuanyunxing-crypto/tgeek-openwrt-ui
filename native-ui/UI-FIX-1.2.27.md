# V1.2.27 PVE host CPU detection

修复 PVE 中 OpenWrt VM 的 CPU 类型选择 `host` 后，guest CPU 型号不再包含 `QEMU Virtual CPU`，旧检测误把 `/proc/cpuinfo` 的 `hypervisor` 标志归类为 `other_virtual`。现将其作为 `qemu_candidate`，仅开放配对入口；真正配对仍必须通过已认证 PVE Exporter topology，并以本机 DMI UUID 或网卡 MAC 唯一匹配 guest。明确识别的 VMware、VirtualBox、Hyper-V、Xen、Parallels、bhyve 仍标记为 other_virtual。物理机无 hypervisor 标志仍为 physical_or_unknown。未修改 PVE VM、CPU、网络或 Exporter 配置。


## 物理机部署与本机硬盘采集边界

OpenWrt 裸机 x86 有 DMI 厂商/产品/主板身份，且无虚拟化标志时识别为 `physical`；CPU 支持 VT-x/AMD-V（vmx/svm）不等于正在运行于虚拟机。PVE/KVM guest 即使 CPU 类型为 `host`，仍通过 QEMU/KVM DMI 或 hypervisor CPUID 标志识别为候选，并且必须经认证 PVE Exporter 的本机 UUID/MAC 唯一匹配才可配对。物理机环境不显示 PVE 配对入口，系统总览继续使用本机采集的数据，包括本机硬盘/SMART 信息；不转向 PVE Exporter。缺少 DMI 且无其他可靠证据时保留 unknown，不猜测。Ubuntu Server 不会被远程探测或修改。
