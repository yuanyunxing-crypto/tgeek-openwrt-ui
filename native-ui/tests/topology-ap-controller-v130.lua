local root=arg[1]
assert(type(root)=='string')
local AP=dofile(root..'/usr/share/tgeek-panel/topology-ap.lua')
local function out()
 return {sampled_at=100,nodes={{id='router',kind='router',parent=nil,info={addresses={'192.168.2.1'}}}},counts={nodes=1,clients=0},capabilities={},warnings={}}
end
local x=out()
AP.merge(x,{{at=100,valid=true,source='TGEEK V1.3.0 Xiaomi',controller_address='192.168.2.3',controller_online=false,nodes={{id='xiaomi-controller:192.168.2.3',addresses={'192.168.2.3'},controller=true,controller_protocol='xiaomi',discovered=true,online=true}},clients={}}},function()return false end)
assert(x.nodes[1].info.ap_controller and x.nodes[1].info.ap_controller.vendor=='xiaomi')
assert(x.nodes[1].info.linksys_controller==nil)
local y=out()
AP.merge(y,{{at=100,valid=true,source='legacy Linksys',controller_address='192.168.2.3',controller_online=true,nodes={{id='legacy-controller',addresses={'192.168.2.3'},controller=true,discovered=true,online=true}},clients={}}},function()return false end)
assert(y.nodes[1].info.linksys_controller and y.nodes[1].info.ap_controller==nil)
print('Generic AP controller evidence and legacy Linksys controller compatibility passed')

-- Partial unrelated collection must not discard fresh AP uplink evidence.
local SNMP=dofile(root..'/usr/share/tgeek-panel/topology-snmp.lua')
local z=out();z.partial=true
local m='02:00:00:00:01:01';local alias='02:00:00:00:01:02'
local wifi={id='ap-config',kind='wifi',parent='router',link='membership',info={addresses={'192.168.2.3'},mac=m}}
local port={id='ge4',kind='switch_port',parent='sw',state='up',info={ifindex=4}}
z.nodes[#z.nodes+1]=wifi;z.nodes[#z.nodes+1]=port
AP.merge(z,{{at=100,valid=true,source='vendor station table',controller_address='192.168.2.3',nodes={{id='node',name='AP',mac=m,macs={m,alias},addresses={'192.168.2.3'},controller=true,discovered=true,online=true}},clients={}}},function()return false end)
assert(wifi.info.ap_mac_aliases[2]==alias)
SNMP.linkApNodes(z,{{id='sw',available=true,sampled_at=100,fdb={[alias]={['4']=true}},portids={['4']='ge4'}}})
assert(wifi.parent=='ge4','explicit unique AP alias FDB path must survive unrelated partial state')
print('AP alias uplink regression passed')
