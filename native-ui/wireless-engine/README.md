# TGEEK V1.3.0 independent wireless engine — development phase 1

Independent Lua modules, not patches to Panel r50. Stable baseline V1.2.27. No production wiring or packaging in phase 1. Existing network, SNMP/FDB, PVE, hardware, UI remain untouched.

Contracts: adapters provide validated current inventory and original observation timestamps. Per-target scheduler supplies due jobs and backoff; a future bounded worker pool executes those jobs independently. Normalizer never assumes complete inventories. Cache separates current and historical samples. State machine separates online activity, medium, AP identity and history. Recovery accepts a bounded 24h historical export; future host storage must atomically write root-only data. An empty inventory does not prove endpoint offline. No new protocol or device scanning.

Existing verified Linksys JNAP, ASUS, Xiaomi, Omada, H3C/CLI protocol code will be migrated into per-brand providers without changing requests. The legacy bridge is only an injection contract today, not a completed router adapter. H3C NX54 remains unverified. No vendor coverage claims before fixture and real-device tests.

Next integration: independent worker/service and persistent cache; explicit disconnect and authoritative absence policy; conflicting roaming reports and source clock validation; stable AP identity and VLAN scope; projection into topology without modifying physical/PVE nodes; mutually exclusive legacy/new mode; package and rollback tests. Default stays legacy until integration passes. No release branch or production installation in this phase.
