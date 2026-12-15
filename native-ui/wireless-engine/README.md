# TGEEK V1.3.0 independent wireless engine

Development branch based on stable UI V1.2.27. Independent core, scheduler, cache, state machine, recovery interface, vendor parsers, and read-only protocol provider modules are separate from Panel r50 topology code.

## Safety boundaries
- No changes to OpenWrt network configuration, firewall, DHCP, routing, hostapd, or kernel services.
- No writes to switch FDB or PVE topology records; switch physical ports and PVE remain independent evidence domains.
- Wireless association is not inferred from OUI, DHCP, FDB, or conntrack.
- DHCP/static leases identify devices but do not prove online state.
- Empty/partial API responses do not delete existing associations or refresh their timestamps.
- Only explicitly complete inventories may prune missing current rows.
- Only a newer explicit AP disconnect confirms offline; mere absence is not treated as disconnect.
- Locally administered unicast/randomized MACs are accepted.

## Status
Independent core, parser adapters, and protocol request-sequence modules are present. The injected transport implementation, bounded worker pool, atomic persistence service, topology projection, mutually exclusive legacy/new mode, package integration and rollback remain pending. Keep legacy wireless collection active until integration tests pass. No release package is produced by this branch.
