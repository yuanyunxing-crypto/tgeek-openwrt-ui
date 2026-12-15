# TGEEK V1.3.0 independent wireless engine

Development branch based on the published TGEEK UI V1.2.28 baseline (`release/v1.2.28`). V1.2.28 is the full UI downgrade target for every V1.3.0 preview build. The wireless engine is a separate Lua subsystem; it does not patch the Panel r50 wireless decision code in place. The canonical development branch is `develop/v1.3.0-wireless-engine-v1.2.28`.

## Architecture
- 'collector.lua': injected provider registry and per-target collection lifecycle.
- 'scheduler.lua': independent target intervals and exponential retry backoff.
- 'normalizer.lua': canonical unicast MAC, IP, AP, SSID, BSSID and radio records.
- 'cache.lua': current associations, explicit disconnects and historical records are separate.
- 'state-machine.lua': online state, medium, AP parent and history are resolved independently.
- 'recovery.lua': bounded 24-hour association history export/restore.
- 'transport.lua': private IPv4 HTTP, SNMP and strict-host-key SSH transport.
- 'daemon.lua': boot-time collector, atomic history persistence and runtime snapshot.
- 'topology-bridge.lua': projects only current wireless rows into the legacy topology input shape.

## Adapter scope
| Family | Current adapter path | Validation |
|---|---|---|
| Linksys | JNAP GetDevices3 / GetBackhaulInfo | Parser/provider fixtures; real controller pending |
| ASUS | AiMesh get_cfg_clientlist / get_allclientlist | Parser/provider fixtures; real router pending |
| Xiaomi | MiWiFi init/login/devicelist/status | Parser/provider fixtures; real router pending |
| TP-Link | Omada Open API only | Parser fixtures; controller/model pending |
| H3C | H3C station SNMP OID / display wlan client | Parser fixtures; NX54 explicitly pending real-device validation |
| Ruijie | show ac-config client | Parser fixtures; real controller/model pending |
| Other vendors | Adapter contract and registry extension point | Not implemented |

Do not interpret parser presence as verified compatibility with every model in a brand family. Generic TP-Link local-router APIs and additional vendor adapters remain future work.

## State rules
- AP current station records are the strongest wireless-online evidence.
- DHCP/static leases identify devices but do not prove online.
- ARP/neighbor or recent traffic may prove reachability, never wireless association.
- Switch FDB is not an input to wireless association and cannot overwrite Wi-Fi evidence.
- Empty or partial API responses do not delete existing associations or refresh their timestamps.
- An explicit disconnect is scoped to the reporting AP; another AP's fresh association wins during roaming.
- Absence from a table is not an explicit disconnect.
- Randomized locally administered unicast MAC addresses are accepted; OUI is not used for matching.
- Current, stale, pending-confirmation, historical and explicitly disconnected states remain distinct. A single timeout retains a still-fresh last-known online state; repeated failures progress through stale to pending, not offline.

## Runtime and safety
The independent daemon polls up to four configured sources sequentially outside the topology request path. Each source can set its own interval, retry, fresh and grace windows in access-points.json; bounded defaults are applied when omitted. Each network operation is bounded by transport timeouts and each source has its own retry schedule. It does not run an unbounded parallel worker pool.

The topology bridge is opt-in. The package preparation script installs the service and bridge but does not enable them. The explicit mode helper switches only remote AP polling:
- '/usr/libexec/tgeek-wireless-engine-mode enable' enables the new service and skips the legacy remote-AP jobs.
- '/usr/libexec/tgeek-wireless-engine-mode disable' stops the service and restores legacy remote-AP polling on the next topology sample.
- '/usr/libexec/tgeek-wireless-engine-mode status' reports the selected mode.

No changes are made to OpenWrt network/firewall/DHCP/routing/hostapd settings. The bridge does not write switch FDB or PVE records. Switch physical-port and PVE topology collectors are not modified. The legacy wireless path remains the default after package installation.

History is limited to 192 MAC/AP relationships, expires after 24 hours, is written atomically beneath a root-only directory and never contains AP credentials. HTTP is restricted to private IPv4 targets, fixed configured ports/schemes, bounded bodies, no redirects and no proxy inheritance. SSH uses a fixed command allowlist, a dedicated key and strict known_hosts validation. H3C SNMP is restricted to the station-table OID.

## Current development status
Core, parser/provider fixtures, transport/config checks, daemon, history persistence, topology bridge, opt-in switch and Panel r50 integration are implemented. GitHub Actions runs both Lua fixture tests and a generated Panel r50 integration test. No production package has been released or installed. Real-device validation is still required before enabling V1.3.0 on a production router.


## Phase 4: real-device verification

The branch now includes a hardware-validation runbook and a dedicated automated recovery fixture for AP-only reboot, OpenWrt-only restart, cross-AP roaming and topology bridge isolation. These fixtures are CI evidence only. Physical compatibility remains unverified for Linksys MX5300, ASUS AiMesh, Xiaomi MiWiFi, Omada, H3C NX54 and Ruijie until model/firmware-specific field records are supplied. Switch physical-port mapping and PVE isolation also require actual topology evidence. See [HARDWARE-VALIDATION.md](HARDWARE-VALIDATION.md). No production enablement or stable release is authorized by this documentation commit.
