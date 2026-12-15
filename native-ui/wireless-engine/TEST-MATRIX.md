# V1.3.0 wireless engine test matrix

## Automated fixture coverage
| Scenario | Expected invariant | Fixture |
|---|---|---|
| OpenWrt process restart while AP remains up | Restore history as historical, then re-poll current stations to restore online | Pass |
| AP-only reboot while OpenWrt stays up | AP API recovers and current station table is re-read without restarting OpenWrt or reconnecting clients | Pass |
| AP request timeout | Keep prior evidence without refreshing its timestamp; a still-fresh row stays online, then moves stale/pending | Pass |
| AP returns empty/partial list | Do not clear existing association or infer offline | Pass |
| AP explicit disconnect | Mark offline only when no other AP has a fresh association | Pass |
| Multi-AP roaming | New AP parent wins; one AP's disconnect cannot erase another AP's fresh row | Pass |
| Randomized MAC | Accept locally administered unicast MAC; no OUI dependency | Pass |
| Static-IP device | Static binding alone does not prove online; AP station row can | Pass |
| AP evidence expires | Move current to stale/historical, not immediate offline | Pass |
| AP node freshness | Stale AP no longer reports online/controller status | Pass |
| Linksys controller identity | Preserve controller and mesh node IDs for topology mapping | Pass |
| ASUS station parent | Current station record promotes matching AP hint to observed | Pass |
| H3C SNMP/SSH parsing | Parse station rows and explicit offline state | Pass |
| Switch/PVE isolation | Bridge emits only AP nodes and current wireless clients; switch/PVE files remain present and untouched by integration patch | Pass (pre-integration SHA-256 manifest verified for switch/PVE/access/AP/physical topology modules) |
| Mode rollback | Disable new daemon and resume legacy remote AP polling | Shell/integration checks pass |

## Not yet hardware-verified
- Linksys JNAP controllers and Mesh nodes.
- ASUS AiMesh variants and firmware versions.
- Xiaomi MiWiFi variants and firmware versions.
- TP-Link Omada controller versions; standalone TP-Link APs are not covered.
- H3C models including NX54 (no local test data).
- Ruijie controller/AP firmware variations.
- Mixed-vendor roaming and real AP reboot timing.

Automated fixtures validate parsers and state transitions, not vendor firmware compatibility. Do not enable V1.3.0 in production until the target model is verified and the topology/switch/PVE regression is checked on the actual router.
