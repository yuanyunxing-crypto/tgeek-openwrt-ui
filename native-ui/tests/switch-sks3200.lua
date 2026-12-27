package.preload['luci.jsonc']=function()return {}end
local path='root/usr/share/tgeek-panel/'
local cfg=dofile(path..'switch-config.lua')
local snmp=dofile(path..'topology-snmp.lua')
local model=dofile(path..'topology-model.lua')
local function find(graph,id)
 for _,n in ipairs(graph.nodes)do if n.id==id then return n end end
end
local function target(fdb,version)
 return cfg.normalize({address='192.168.10.12',version='web',web_url='http://192.168.10.12',
  web_model=version or 'sks3200-8e1x',web_at=1000,web_fdb=fdb or ''})
end
local t=assert(target('MAC 地址  类型  端口  VLAN ID\n02:00:00:00:01:01 动态 9 1\n02:00:00:00:01:02 dynamic 2 3'))
assert(t.web_fdb=='02:00:00:00:01:01 1 9\n02:00:00:00:01:02 3 2')
assert(target(t.web_fdb).web_fdb==t.web_fdb,'editing canonical records must preserve them')
assert(target('02:00:00:00:01:02 3 2').web_fdb=='02:00:00:00:01:02 3 2')
assert(target('02:00:00:00:01:02 9').web_fdb=='02:00:00:00:01:02 9')
assert(not target('02:00:00:00:01:02 10'))
assert(not target('02:00:00:00:01:02 4 10'))
assert(not target('02:00:00:00:01:02 动态 10 1'))
assert(not target('02:00:00:00:01:02 动态 2 4095'))
assert(not target('02:00:00:00:01:02 静态 2 1'))
assert(not target('01:00:00:00:01:02 动态 2 1'))
assert(not target('00:00:00:00:00:00 动态 2 1'))
assert(not target('', 'unsupported'))
local generic=assert(cfg.normalize({address='192.168.10.12',version='web',web_url='http://192.168.10.12',
 web_at=1000,web_fdb='02:00:00:00:01:02 100'}),'unrelated generic Web profile remains valid')
local genericSwitch=snmp.decode_web(generic,1100)
assert(genericSwitch.available and genericSwitch.ports.web100.mapping=='web_reported')
assert(not genericSwitch.ports.web1 and not genericSwitch.sks3200_manual)
local many={};for i=1,81 do many[#many+1]=string.format('02:00:00:00:00:%02x 1',i)end
assert(not target(table.concat(many,'\n')),'an 81-row snapshot exceeds the existing cap')

local sw=snmp.decode_web(t,1100,{status='online',http_status=200})
assert(sw.available and sw.web_reachable and sw.ports.web2.mapping=='web_reported')
assert(sw.fdb_vlans['02:00:00:00:01:01']['1'].web9)
assert(sw.fdb_vlans['02:00:00:00:01:02']['3'].web2)
assert(sw.ports.web1.mapping=='model_inventory' and not sw.ports.web1.status and not sw.ports.web1.speed_mbps)
local count=0;for _ in pairs(sw.ports)do count=count+1 end;assert(count==9)
local snapshot={at=1100,links={{ifindex=2,ifname='eth0',address='02:00:00:00:00:01'}}}
local graph=snmp.merge(model.build(snapshot),{sw})
assert(find(graph,'switch:192.168.10.12').info.model:find('SKS3200',1,true))
local port=assert(find(graph,'switch:192.168.10.12:port:web1'))
assert(port.state=='unknown' and port.info.port_mapping=='model_inventory')
assert(not port.info.ifindex and not port.info.speed_mbps)
assert(port.evidence:find('预设',1,true) and port.info.sources[1]=='型号端口预设')
assert(not graph.capabilities.remote_snmp)
local fresh=assert(find(graph,'client:02:00:00:00:01:02'))
assert(fresh.info.connection_medium=='unresolved' and fresh.info.switch_vlans[1]=='3')
assert(fresh.state=='web_fdb_only' and fresh.link=='inference')
assert(fresh.evidence:find('不证明',1,true),'a snapshot must not assert live physical attachment')
local access=dofile(path..'topology-access.lua')
-- AP downstream protection can keep the FDB path as an inferred edge.
fresh.link='inference'
access.finalizeClients(graph,function()return false end)
assert(find(graph,fresh.id).state=='web_fdb_only','snapshot is visible without claiming the device is online')
graph.sampled_at=87400
access.finalizeClients(graph,function()return false end)
assert(not find(graph,fresh.id),'expired snapshots do not retain offline clients')

local shared=assert(target('02:00:00:00:02:01 动态 2 1\n02:00:00:00:02:02 动态 2 1'))
local sharedGraph=snmp.merge(model.build(snapshot),{snmp.decode_web(shared,1100)})
local first=assert(find(sharedGraph,'client:02:00:00:00:02:01'))
local second=assert(find(sharedGraph,'client:02:00:00:00:02:02'))
local group=assert(find(sharedGraph,first.parent))
assert(group.info.shared_downstream and second.parent==group.id)
assert(group.evidence:find('不证明在线',1,true))
assert(first.state=='web_fdb_only' and second.state=='web_fdb_only')
access.finalizeClients(sharedGraph,function()return false end)
assert(find(sharedGraph,first.id) and find(sharedGraph,second.id))

local expired=snmp.decode_web(t,87400)
assert(not expired.available and not next(expired.fdb))
assert(expired.ports.web1.mapping=='model_inventory' and expired.ports.web9.mapping=='model_inventory')
local empty=snmp.decode_web(assert(target('')),1100,{status='online',http_status=200})
assert(not empty.available and empty.web_reachable and not next(empty.fdb))
print('PASS: SKS3200 manual profile, bounded dynamic FDB, model inventory, expiry and graph evidence')

