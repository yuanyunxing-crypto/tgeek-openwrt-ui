# V1.2.27 PVE host CPU detection

修复 PVE 中 OpenWrt VM 的 CPU 类型选择 `host` 后，guest CPU 型号不再包含 `QEMU Virtual CPU`，旧检测误把 `/proc/cpuinfo` 的 `hypervisor` 标志归类为 `other_virtual`。现将其作为 `qemu_candidate`，仅开放配对入口；真正配对仍必须通过已认证 PVE Exporter topology，并以本机 DMI UUID 或网卡 MAC 唯一匹配 guest。明确识别的 VMware、VirtualBox、Hyper-V、Xen、Parallels、bhyve 仍标记为 other_virtual。物理机无 hypervisor 标志仍为 physical_or_unknown。未修改 PVE VM、CPU、网络或 Exporter 配置。
