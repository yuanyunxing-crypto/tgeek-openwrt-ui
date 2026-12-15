#!/usr/bin/env python3
import pathlib,sys,hashlib
root=pathlib.Path(sys.argv[1])
collect=(root/"usr/libexec/tgeek-topology-collect").read_text()
normalize=(root/"usr/libexec/tgeek-topology-normalize.lua").read_text()
bridge=(root/"usr/share/tgeek-panel/topology-wireless-engine-bridge.lua").read_text()
mode=(root/"usr/libexec/tgeek-wireless-engine-mode").read_text()
init=(root/"etc/init.d/tgeek-wireless-engine").read_text()
assert 'wireless-engine-enabled' in collect
assert '/var/run/tgeek-wireless/engine.json' in collect
assert 'tgeek-topology-wireless.lua' in collect
assert 'topology-wireless-engine-bridge.lua' in normalize
assert "bridge.snapshot(engineProjection,s.at)" in normalize
assert "c.online=='online'and c.association=='current'" in bridge
assert 'switch' not in bridge.lower() and 'pve' not in bridge.lower() and 'fdb' not in bridge.lower()
assert 'enable|disable|status' in mode
assert 'ACTION="$1"' in mode
assert 'rm -f "$MARKER"' in mode
assert '[ -f /etc/tgeek-panel/wireless-engine-enabled ] || return 0' in init
assert (root/"usr/libexec/tgeek-wireless-engine-daemon.lua").is_file()
assert (root/"usr/share/tgeek-wireless-engine/collector.lua").is_file()
assert (root/"usr/libexec/tgeek-topology-switches.lua").is_file()
assert (root/"usr/libexec/tgeek-topology-pve.lua").is_file()
print("V1.3.0 topology integration, opt-in mode and switch/PVE preservation checks passed")

def git_blob_sha(path):
    data=path.read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
protected={
    "usr/libexec/tgeek-topology-switches.lua":"ec574e7d38161798e538d58d66098e2f36371603",
    "usr/libexec/tgeek-topology-pve.lua":"06139c271059a5ed27173b301d265100e9fd10c6",
    "usr/share/tgeek-panel/topology-access.lua":"3e329330e1154b9644bfe47fae7d795165f73699",
    "usr/share/tgeek-panel/topology-ap.lua":"55986ec0435b3899851c6aba7f0347f47db70de5",
    "usr/share/tgeek-panel/topology-pve.lua":"77eb7f1c07bac4c6040358122f0e86bc8f9e2b9d",
    "usr/share/tgeek-panel/topology-snmp.lua":"899bf337e3a489bf6de90faef804b46876922085",
    "usr/share/tgeek-panel/topology-wireless.lua":"4f93e199b005d1e64ded5edc0956321dd4199c18",
}
for rel,expected in protected.items():
    path=root/rel
    assert path.is_file(), rel
    assert git_blob_sha(path)==expected, "Protected Panel r50 file changed: "+rel
