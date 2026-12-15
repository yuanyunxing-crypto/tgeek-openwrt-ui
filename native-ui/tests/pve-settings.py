from pathlib import Path
import subprocess,json
root=Path(__file__).resolve().parents[2]
assert (root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/rpcd/tgeek-pve-pair").stat().st_mode & 0o111
env_script=(root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/tgeek-pve-environment").read_text()
assert 'QEMU Virtual CPU' in env_script
assert 'if grep -qw hypervisor "$CPUINFO" 2>/dev/null; then echo qemu_candidate;' in env_script
assert 'if [ -n "$vendor$product$board" ]; then echo physical;' in env_script
assert 'vmx/svm' in env_script
assert '*proxmox*|*qemu*|*kvm*) echo qemu_candidate;' in env_script
pair=(root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/rpcd/tgeek-pve-pair").read_text()
assert 'if environment()=="qemu_candidate":' in pair
assert 'topology.get("available") is not True' in pair
assert 'if len(matches)!=1:' in pair
assert 'f.name in ("tgeek-ui-apps","tgeek-pve-pair")' in (root/"native-ui/tools/build-native.py").read_text()
assert 'nf_conntrack_count' in (root/"native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/hardware.js").read_text()
assert 'nf_conntrack_max' in (root/"native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/hardware.js").read_text()
assert 'TGEEK UI 设置' in (root/"native-ui/packages/luci-app-tgeek-ui/root/usr/share/luci/menu.d/luci-app-tgeek-ui.json").read_text()
assert 'access(\'ubus\',\'tgeek-pve-pair\',\'pair\')' in (root/"native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/tgeek-ui/pve-settings.js").read_text()
assert (root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/rpcd/tgeek-pve-pair").read_bytes()==subprocess.check_output(['git','show','5c55ed2094586a4be170c2ac5f05f466ff22011e:native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/rpcd/tgeek-pve-pair'],cwd=root)
print('PVE settings, executable RPC and counter checks passed')
