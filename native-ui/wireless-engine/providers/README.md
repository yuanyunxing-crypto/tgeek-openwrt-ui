# Protocol provider boundary

The V1.3 engine does not inherit the Panel r50 collector process. Each provider is a separate read-only protocol adapter and uses an injected transport.

Implemented request sequences:
- Linksys: JNAP GetDevices3 and GetBackhaulInfo.
- ASUS: login.cgi and appGet.cgi get_cfg_clientlist/get_allclientlist.
- Xiaomi: init_info, web challenge, xqsystem/login, misystem/devicelist and status.
- Omada: Open API authorize/token and current site clients pagination.
- H3C: SNMP station OID or SSH display wlan client.
- Ruijie: SSH show ac-config client.

Transport contract:
- http(target, method, path, headers, body, max_bytes) returns a decoded JSON object.
- http_raw(target, method, path, headers, body, max_bytes) returns a bounded string.
- digest(algorithm, value) returns a hex digest without shell interpolation.
- snmp_walk(target, oid, timeout) returns {ok:boolean, body:string, authoritative?:boolean}.
- ssh_exec(target, fixed_command, timeout) returns {ok:boolean, body:string}.

The service must validate private-LAN targets, pin scheme/port, enforce timeouts and response limits, disable proxy inheritance, use verified SSH host keys, restrict SSH commands to this allowlist, and never log credentials. These providers are not yet connected to a production transport or service. H3C NX54 remains unverified on hardware. Parser availability does not mean a model is confirmed compatible.
