# TGEEK V1.3.0 independent wireless engine

Development branch based on stable UI V1.2.27. Independent core, scheduler, cache, state machine, recovery interface, vendor parsers, protocol providers and an injected transport implementation are separate from Panel r50 topology code.

## Safety boundaries
- No changes to OpenWrt network configuration, firewall, DHCP, routing, hostapd, or kernel services.
- No writes to switch FDB or PVE topology records; switch physical ports and PVE remain independent evidence domains.
- Wireless association is not inferred from OUI, DHCP, FDB, or conntrack.
- DHCP/static leases identify devices but do not prove online state.
- Empty/partial API responses do not delete existing associations or refresh their timestamps.
- Only explicitly complete inventories may prune missing current rows.
- Only a newer explicit AP disconnect confirms offline; mere absence is not treated as disconnect.
- Locally administered unicast/randomized MACs are accepted.
- Transport restricts HTTP to private IPv4 targets, fixed schemes/ports, bounded response sizes, no redirects, no proxy inheritance, and read-only GET/POST request paths; SSH commands and H3C SNMP OID are allowlisted.

## Status
Independent core, parser adapters, protocol request sequences, and a bounded read-only transport module are present. A boot-time service, per-target worker scheduling/concurrency, atomic persistent history, topology projection, mutually exclusive legacy/new mode, package integration and rollback remain pending. Keep legacy wireless collection active until integration tests pass. No release package is produced by this branch.
