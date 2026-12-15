#!/usr/bin/env python3
import pathlib,sys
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
