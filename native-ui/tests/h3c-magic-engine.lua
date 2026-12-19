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
