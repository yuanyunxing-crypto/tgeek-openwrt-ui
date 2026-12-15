# TGEEK V1.3.0 independent wireless engine

Development branch based on stable UI V1.2.27. The independent core, normalizer, per-target scheduler, association cache, state machine, history recovery interface, and vendor parser adapters are separated from the Panel r50 topology implementation.

## Separation guarantees
- No changes to original OpenWrt network configuration, firewall, DHCP, routing, hostapd, or kernel services.
- No writes to switch FDB or PVE topology records; switch physical ports and PVE remain independent evidence domains.
- Wireless association has priority for wireless medium; FDB is never an AP association source.
- DHCP/static leases identify devices but do not prove online state.
- Current associations, stale associations, historical relationships, and explicit disconnects are distinct.
- Empty/partial API responses do not delete existing associations or refresh their timestamps.
- Only a provider explicitly declaring a complete inventory can prune missing current rows; absence alone is not declared offline.
- Only a newer explicit AP disconnect record confirms offline.
- Randomized locally administered unicast MACs are accepted; multicast/invalid MACs are rejected.

## Current stage
Independent core and parser adapters are implemented and unit-tested. Protocol transports are not yet migrated; the registry accepts decoded protocol responses through an injected transport boundary. Production integration, bounded worker scheduling, atomic persistent storage, topology projection, mutually exclusive legacy/new mode, and package rollback are still pending. Keep legacy wireless collection active until those stages pass.
