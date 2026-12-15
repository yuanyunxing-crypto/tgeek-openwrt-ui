# V1.2.27 PVE host CPU and physical OpenWrt detection

- Bare-metal OpenWrt: DMI vendor/product/board identity present, no VM marker and no hypervisor CPUID flag => `physical`. CPU flags `vmx/svm` only indicate virtualization capability and do not imply a VM.
- PVE OpenWrt VM: even with CPU type `host`, QEMU/KVM DMI or hypervisor CPUID flag yields `qemu_candidate`; authenticated PVE Exporter topology must uniquely match local DMI UUID or NIC MAC before pairing.
- Other hypervisors remain `other_virtual`. If DMI is absent and no hypervisor evidence exists, return `physical_or_unknown` rather than guessing.
- Physical mode hides PVE pairing and continues to use local TGEEK Panel hardware data, including local SATA/NVMe/USB disk and SMART/temperature where the disk and driver expose it. Disk inventory is not redirected to PVE Exporter.
- No remote scan or changes to the user's Ubuntu servers, PVE VM, CPU or network configuration.
