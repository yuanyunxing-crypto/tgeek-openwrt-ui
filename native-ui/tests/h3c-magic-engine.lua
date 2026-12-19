package.preload['luci.jsonc']=function()return {}end
local M=dofile(arg[1])
local rows=assert(M.normalize({{address='192.168.1.2',kind='http',vendor='h3c-magic',port=80,password='must-not-save',interval=5}}))
local c=assert(rows[1])
assert(c.vendor=='h3c-magic' and not c.password and not c.username and c.interval>=60)
assert(not M.normalize({{address='8.8.8.8',kind='http',vendor='h3c-magic'}}))
assert(not M.normalize({{address='192.168.1.2',kind='http',vendor='linksys',port=80}}))
assert(M.normalize({{address='192.168.1.2',kind='snmp',community='public'}}))
local root=assert(arg[1]:match('^(.*)/config%.lua$'))
local provider=dofile(root..'/providers/h3c-magic.lua')(root)
local calls=0
local result=provider(c,100,{http_raw=function(target,method,path,headers,body,max)
 calls=calls+1;assert(target==c and method=='GET' and path=='/' and #headers==0 and body==nil and max==65536)
 return '<html>login</html>'
end})
assert(calls==1 and result.diagnostics.web_reachable and not result.valid and not result.authoritative and #result.clients==0 and #result.disconnects==0)
print('H3C Magic diagnostic-only configuration, transport and existing SNMP boundaries passed')

local parse=dofile(root..'/adapters/h3c-magic.lua')(root)
local a={'1','02:00:...','未知','02:00:00:00:00:11','example_5G','5G-36','35','864'}
local b={'2','example','192.168.1.35','02:00:00:00:00:12','example','2.4G-11','51','172'}
local page=parse({a,b,a,{'3','bad','未知','02:00:...','example','5G-36'}},100)
assert(page.valid and page.partial and not page.authoritative and #page.clients==2)
local x,y=page.clients[1],page.clients[2]
assert(x.channel==36 and x.band=='5G' and x.link_mbps==864 and x.rssi_raw==35 and not x.address and not x.parent and not x.name)
assert(y.channel==11 and y.band=='2.4G' and y.link_mbps==172 and y.address=='192.168.1.35')
assert(not parse({},101).valid and #parse({},101).disconnects==0)

local merge=dofile(root..'/adapters/h3c-mesh.lua')(root)
local n1,n2='02:00:00:00:aa:01','02:00:00:00:aa:02'
local function detail(node,mac,cycle)
 return {kind='detail',cycle=cycle or 'current',node_mac=node,devices={{mac=mac,wireless=true},{mac=n1,wireless=true},{mac='02:00:00:00:00:44',wireless=false}}}
end
local station={kind='stations',cycle='current',local_node_verified=true,node_mac=n1,rows={a}}
local pages={detail(n1,a[4]),detail(n2,b[4]),station,detail(n2,a[4],'old')}
local snapshot=merge(pages,'current',101)
assert(#snapshot.clients==2 and snapshot.clients[1].node_mac==n1 and snapshot.clients[1].link_mbps==864)
assert(snapshot.clients[2].node_mac==n2 and not snapshot.clients[2].band)
pages[#pages+1]=detail(n2,a[4])
local clash=merge(pages,'current',101)
assert(clash.conflicts[x.mac] and #clash.clients==1 and #clash.disconnects==0 and not clash.authoritative)
station.local_node_verified=false
assert(not merge({station},'current',101).valid)
assert(not merge({detail('NX54_0001',a[4])},'current',101).valid)
print('NX54 Mesh identity, cycle, medium and conflicts passed')

-- Three devices: settings pages are served by the controller for two children.
local function child(mac,ip)
 return {kind='child_settings',cycle='current',node_mac=mac,display_mac=mac,
  controller_ip='192.168.1.1',node_ip=ip,name='NX54_0009',firmware='NX54V100R013'}
end
local first,second=child(n1,'192.168.1.2'),child(n2,'192.168.1.3')
local three=merge({first,second,detail(n1,a[4]),detail(n2,b[4])},'current',102)
assert(three.nodes[n1].ip=='192.168.1.2' and three.nodes[n2].ip=='192.168.1.3')
assert(three.nodes[n1].role=='child' and three.nodes[n1].firmware=='NX54V100R013')
assert(#three.clients==2 and not three.clients[1].parent)
second.display_mac=n1
assert(not merge({second},'current',103).nodes[n2])
local dup=merge({first,child(n2,first.node_ip),detail(n1,a[4])},'current',104)
assert(not next(dup.nodes) and #dup.clients==0 and #dup.disconnects==0)
print('NX54 controller and child identity checks passed')

local req={kind='getAgentUserList',cycle='current',node_mac=n2,payload={mac=n1:upper()},
 response={retCode=0,data={list={
 {StaMac=a[4],StaName=a[4],StaIP='',AccessMode=1},
 {StaMac=b[4],StaName='tablet',StaIP='192.168.1.18',AccessMode=1},
 {StaMac='02:00:00:00:00:55',AccessMode=99}}}}}
local topo={kind='getEasyMeshInfo',cycle='current',response={retCode=0,data={EasyMeshEnable=1,EasyMeshOpenNet=0,topo={}}}}
local captured=merge({first,child(n2,'192.168.1.3'),topo,req},'current',105)
assert(captured.mesh_topology_present and #captured.clients==2)
assert(captured.clients[1].node_mac==n1 and not captured.clients[1].address and not captured.clients[1].name)
assert(captured.clients[2].node_mac==n1 and captured.clients[2].address=='192.168.1.18')
assert(merge({req,detail(n2,a[4])},'current',105).conflicts[x.mac])
req.response.retCode=1
assert(not merge({req},'current',106).valid)
req.response.retCode=0
req.payload=nil
assert(not merge({req},'current',106).valid)
print('NX54 request binding and response checks passed')

local cycle=dofile(root..'/adapters/h3c-cycle.lua')(root)
local function agent(mac)
 return {DevName='ap',DevMac=mac,StaFlag=1,UplinkType=0,UplinkRssi=0}
end
local function read(kind,mac)
 if kind=='getEasyMeshInfo' then return {retCode=0,data={EasyMeshEnable=1,EasyMeshOpenNet=0,
  topo={one=agent(n1),two={agent(n2)},three={}}}} end
 if kind=='getAgentInfo' then return {retCode=0,data={DevMac=mac,DevName='child',DevIP=mac==n1 and '192.168.1.2' or '192.168.1.3',
  PdtName='H3C NX54',RelVer='NX54V100R013',Power2g='classic',Power5g='classic'}} end
 assert(kind=='getAgentUserList')
 local start=mac==n1 and 20 or 30
 local function sta(i) return {StaMac='02:00:00:00:00:'..i,StaIP=i==20 and '' or '192.168.1.'..i,AccessMode=1} end
 return {retCode=0,data={list={sta(start),sta(start+1)},ShowSettings=1}}
end
local snap=cycle(read,'round',110)
assert(#snap.clients==4 and snap.clients[1].node_mac==n1 and snap.clients[4].node_mac==n2)
assert(not snap.clients[1].address and snap.clients[4].address=='192.168.1.31')
assert(snap.nodes[n1].mesh_group=='one' and snap.nodes[n1].role=='child')
assert(snap.nodes[n2].mesh_group=='two' and snap.nodes[n2].ip=='192.168.1.3')
assert(snap.nodes[n2].uplink_type_raw==0 and not snap.nodes[n2].parent and snap.nodes[n2].firmware=='NX54V100R013')
local partial=cycle(function(k,m) if m==n1 then error('timeout') end return read(k,m) end,'next',111)
assert(#partial.clients==2 and not partial.authoritative and #partial.disconnects==0)
assert(not cycle(function()return {retCode=1}end,'bad',112).valid)
print('NX54 multi-agent decoded response cycle passed')

local function mock(target,method,path,headers,body,max)
 assert(target==c and max==131072)
 local kind=assert(path:match('^/h3c/local/(%w+)$'))
 if kind=='getEasyMeshInfo' then
  assert(method=='GET' and body==nil)
  return read(kind)
 end
 assert(method=='POST' and headers[2]=='Content-Type: application/json')
 local mac=assert(body:match('^{"mac":"([0-9A-F:]+)"}$')):lower()
 assert(mac==n1 or mac==n2)
 return read(kind,mac)
end
local live=provider(c,120,{http=mock})
assert(live.diagnostics.requests==5 and live.diagnostics.failed==0)
assert(#live.clients==2 and live.clients[1].parent==n2 and #live.mesh.clients==4 and live.diagnostics.mesh_nodes==2)
assert(live.mesh.clients[1].node_mac==n1 and live.mesh.clients[4].node_mac==n2)
for _,reason in ipairs({'invalid JSON response','authorization required'}) do
 local denied=provider(c,121,{http=function(t,m,p,h,b,z)
  if b then return nil,reason end
  return mock(t,m,p,h,b,z)
 end})
 assert(denied.diagnostics.requests==2 and not denied.mesh.valid and #denied.disconnects==0)
end
local slow=provider(c,122,{http=function(t,m,p,h,b,z)
 if b and b:find(n1:upper(),1,true) then error('timeout') end
 return mock(t,m,p,h,b,z)
end})
assert(slow.diagnostics.failed==2 and #slow.mesh.clients==2 and slow.mesh.clients[1].node_mac==n2)
print('NX54 HTTP request binding, session rejection and timeout isolation passed')

local collector=dofile(root..'/collector.lua')
local projection=dofile(root..'/projection.lua')
local target={id='nx',address='192.168.1.1',kind='http',vendor='h3c-magic',interval=60}
local engine=collector.new(root,{target},{['h3c-magic']=provider})
local function transport(t,...)
 assert(t==target)
 return mock(c,...)
end
assert(engine:collect('nx',200,{http=transport}))
local function snapshot(at)
 local devices,aps=engine:resolve({},at)
 return projection.build(devices,at,engine:diagnostics(),aps)
end
local view=snapshot(200)
assert(#view.aps==2 and #view.clients==4)
assert(view.aps[1].addresses[1]=='192.168.1.2' and view.aps[2].addresses[1]=='192.168.1.3')
assert(view.clients[1].parent==n1 and view.clients[4].parent==n2 and not view.clients[1].ip)
assert(not view.aps[1].parent and not view.aps[2].backhaul_current)
assert(not engine:collect('nx',210,{http=function()return nil,'authorization required'end}))
assert(engine:evidence().nx.stopped=='login-required' and #engine:due(269)==0)
assert(#snapshot(210).clients==4 and snapshot(210).clients[1].last_seen==200)
assert(engine:collect('nx',270,{http=transport}))
assert(snapshot(270).clients[1].last_seen==270)
print('NX54 collector to projection and session recovery passed')
local filled=provider(target,300,{http=transport,lease_ips=function()
 return {[view.clients[1].mac]='192.168.1.90',[view.clients[2].mac]='192.168.1.91'}
end})
assert(filled.clients[1].address=='192.168.1.90' and filled.clients[2].address=='192.168.1.21')
assert(loadfile(root..'/transport.lua'))
print('NX54 missing station IP fallback passed')
