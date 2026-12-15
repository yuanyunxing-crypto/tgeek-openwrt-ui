local M=dofile(arg[1])
local function dev(id,conn,known)return {deviceID=id,connections={conn},knownInterfaces=known or {}}end
local ap={nodeType='Master',deviceID='ap1',connections={{macAddress='00:11:22:33:44:55',ipAddress='192.168.2.3'}}}
local rows={ap,
 dev('a',{macAddress='02-00-00-00-00-01',connectionType='Wireless'}),
 dev('b',{macAddress='02:00:00:00:00:02',parentDeviceID='ap1',interfaceType='WiFi'},{{macAddress='02:00:00:00:00:02',interfaceType='Wired'}}),
 dev('c',{macAddress='02:00:00:00:00:03',parentDeviceID='ap1'}),
 dev('d',{macAddress='02:00:00:00:00:04',parentDeviceID='ap1',wireless=true,interfaceType='Ethernet'}),
 dev('e',{macAddress='02:00:00:00:00:05',parentDeviceID='ap1'},{{macAddress='0200.0000.0005',interfaceType='Wireless'}}),
 dev('f',{macAddress='02:00:00:00:00:06',parentDeviceID='ap1',interfaceType='Ethernet'})}
local extra={result='OK',output={nodeWirelessConnections={{deviceID='ap1',connections={
 {macAddress='02:00:00:00:00:03',timestamp='2026-12-15T02:10:00Z',wireless={band='5GHz'}},
 {macAddress='02:00:00:00:00:07',timestamp='2026-12-15T01:55:00Z',wireless={band='5GHz'}}
}}}}}
local s=M.linksys({result='OK',output={devices=rows}},{},1797300620,'192.168.2.3',extra)
assert(#s.clients==5)
assert(s.clients[1].wireless and s.clients[1].parent==nil)
assert(s.clients[2].wireless and s.clients[2].parent=='ap1')
assert(s.clients[3].wireless and s.clients[3].mac=='02:00:00:00:00:05')
assert(s.clients[4].wireless==false)
assert(s.clients[5].mac=='02:00:00:00:00:03' and s.clients[5].wireless)
assert(#s.linksys_pending_clients==2 and not s.pending_clients)
assert(s.linksys_diagnostics.missing_medium==1 and s.linksys_diagnostics.medium_conflict==1)
assert(s.linksys_diagnostics.station_accepted==1 and s.linksys_diagnostics.station_stale==1)
print('Linksys current JNAP evidence, missing parent, fresh station table and conflicts passed')
