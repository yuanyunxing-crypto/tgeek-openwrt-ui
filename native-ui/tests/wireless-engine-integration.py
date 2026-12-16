#!/usr/bin/env python3
import pathlib,sys,hashlib
root=pathlib.Path(sys.argv[1])
collect=(root/"usr/libexec/tgeek-topology-collect").read_text()
normalize=(root/"usr/libexec/tgeek-topology-normalize.lua").read_text()
bridge=(root/"usr/share/tgeek-panel/topology-wireless-engine-bridge.lua").read_text()
apmerge=(root/"usr/share/tgeek-panel/topology-ap.lua").read_text()
mode=(root/"usr/libexec/tgeek-wireless-engine-mode").read_text()
init=(root/"etc/init.d/tgeek-wireless-engine").read_text()
assert 'wireless-engine-enabled' in collect
assert '/var/run/tgeek-wireless/engine.json' in collect
assert 'tgeek-topology-wireless.lua' in collect
assert 'topology-wireless-engine-bridge.lua' in normalize
assert 'a.controller_protocol and a.controller_protocol~=\'linksys\'' in apmerge
assert '领势 JNAP 登录成功' in apmerge
assert "bridge.snapshot(engineProjection,s.at)" in normalize
assert "c.online=='online'and c.association=='current'" in bridge
# Association conversion remains independent of physical topology. The r4
# endpoint handoff may read existing LAN evidence but must never collect or
# modify infrastructure nodes. Behavioral checks run in the Lua suite.
snapshot,sep,media=bridge.partition("function M.applyMedia")
assert sep and 'switch' not in snapshot.lower().split('-- Apply endpoint medium')[0] and 'pve' not in snapshot.lower().split('-- Apply endpoint medium')[0] and 'fdb' not in snapshot.lower().split('-- Apply endpoint medium')[0]
assert "n.kind=='client'" in media and "not i.pve_vm" in media and "not i.pve_ambiguous" in media
assert "not i.manual_parent" in media
assert "io.popen" not in media and "os.execute" not in media
assert "applyMedia(result,engineProjection)" in normalize
assert 'enable|disable|status' in mode
assert 'ACTION="$1"' in mode
assert 'rm -f "$MARKER"' in mode
assert '[ -f /etc/tgeek-panel/wireless-engine-enabled ] || return 0' in init
assert (root/"usr/libexec/tgeek-wireless-engine-daemon.lua").is_file()
assert (root/"usr/share/tgeek-wireless-engine/collector.lua").is_file()
assert (root/"usr/libexec/tgeek-topology-switches.lua").is_file()
assert (root/"usr/libexec/tgeek-topology-pve.lua").is_file()
print("V1.3.0 topology integration, opt-in mode and switch/PVE preservation checks passed")


manifest=root/"usr/share/tgeek-panel/wireless-engine-protected.sha256"
assert manifest.is_file()
for line in manifest.read_text().splitlines():
    digest,rel=line.split(None,1)
    path=root/rel.lstrip("/")
    assert path.is_file(), rel
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest, "Protected topology file changed during wireless integration: "+rel
