#!/usr/bin/env python3
from pathlib import Path
import os, subprocess, tempfile
root=Path(__file__).resolve().parents[1]
script=root/"packages/luci-app-tgeek-ui/root/usr/libexec/tgeek-pve-environment"
def detect(dmi,cpu):
    with tempfile.TemporaryDirectory() as td:
        base=Path(td); ident=base/"sys/class/dmi/id";ident.mkdir(parents=True)
        for key,value in dmi.items():(ident/key).write_text(value)
        ci=base/"cpuinfo";ci.write_text(cpu)
        env=dict(os.environ,TGEEK_PVE_SYSROOT=str(base/"sys"),TGEEK_PVE_CPUINFO=str(ci))
        return subprocess.check_output(["sh",str(script)],env=env,text=True).strip()
assert detect({"sys_vendor":"ASUSTeK","product_name":"Mini PC","board_name":"PRIME"},"flags : vmx svm\n")=="physical"
assert detect({"sys_vendor":"QEMU","product_name":"Standard PC"},"model name : Intel Xeon\n")=="qemu_candidate"
assert detect({"sys_vendor":"Dell","product_name":"PowerEdge"},"flags : fpu hypervisor vmx\n")=="qemu_candidate"
assert detect({"sys_vendor":"VMware, Inc.","product_name":"VMware Virtual Platform"},"flags : vmx\n")=="other_virtual"
assert detect({},"flags : vmx svm\n")=="physical_or_unknown"
assert detect({"sys_vendor":"Proxmox","product_name":"Virtual Machine"},"flags : vmx\n")=="qemu_candidate"
print("Bare-metal OpenWrt, PVE host CPU, other VM and unknown detection passed")
