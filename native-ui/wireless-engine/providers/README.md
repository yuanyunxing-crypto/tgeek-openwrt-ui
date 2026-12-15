# Protocol providers and transport contract

The V1.3 engine does not inherit the Panel r50 collector process. Providers are independent, read-only protocol request sequences and return standardized snapshots through an injected transport.

## Implemented protocol paths
- Linksys: JNAP GetDevices3 and GetBackhaulInfo; ASUS/Linksys HTTP auto-detection follows the existing login-page check.
- ASUS: login.cgi, appGet.cgi get_cfg_clientlist and get_allclientlist. Current station parents promote matching AP nodes from hint to observed.
- Xiaomi MiWiFi: init_info, web challenge, xqsystem/login, misystem/devicelist and status.
- TP-Link Omada: Open API authorize/token and current site clients pagination. This is Omada-controller support, not a claim for all TP-Link standalone APs.
- H3C: SNMP station OID or SSH display wlan client. NX54 is not hardware-verified.
- Ruijie: SSH show ac-config client. Model/firmware output variations remain to be verified.
- Auto mode: HTTP detects ASUS, otherwise uses Linksys JNAP; SNMP uses the H3C station table; SSH tries Ruijie then H3C.

## Injected transport contract
- 'http(target, method, path, headers, body, max_bytes)' returns a decoded JSON object.
- 'http_raw(target, method, path, headers, body, max_bytes)' returns a bounded string.
- 'digest(algorithm, value)' returns a hex digest without shell interpolation.
- 'snmp_walk(target, oid, timeout)' returns {ok:boolean, body:string, authoritative?:boolean}.
- 'ssh_exec(target, fixed_command, timeout)' returns {ok:boolean, body:string}.

The transport pins RFC1918 IPv4 targets, configured port and scheme, bounds request/response sizes, disables proxy inheritance and redirects, and never accepts arbitrary commands. SSH requires a dedicated key and strict host-key checking. The only SNMP OID and SSH commands are allowlisted.

## Remaining validation
No physical AP has yet been used to validate these new provider modules. Confirm each brand/model's authentication, exact response shape, radio/BSSID fields, AP parent mapping and disconnect semantics before enabling it. H3C NX54 remains specifically pending real-device data. Per-target collection is sequential and bounded, not parallel. Package installation is opt-in and the legacy collector remains the default.
