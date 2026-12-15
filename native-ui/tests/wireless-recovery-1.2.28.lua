local root=arg[1]
local H=dofile(root..'/topology-wireless-history.lua')
local W=dofile(root..'/topology-wireless.lua')
local A=dofile(root..'/topology-access.lua')
local m='02:00:00:00:00:01'
local function ap(id,mac,port)return {id=id,kind='wifi',parent=port,state='sampled',info={mac=mac}}end
local function client(link,parent,state,info)
 info.mac=m;info.lease_until=999999
 return {id='client:'..m,kind='client',label='client',link=link,parent=parent,state=state,info=info}
end
local function snap(at,n)
 return {sampled_at=at,counts={},capabilities={dhcp=true},nodes={
 {id='router',kind='router',info={}},
 {id='p4',kind='switch_port',parent='router',info={}},
 {id='p5',kind='switch_port',parent='router',info={}},
 ap('ap1','02:00:00:00:00:11','p4'),ap('ap2','02:00:00:00:00:22','p5'),n}}
end
local n=client('wireless','ap1','associated',{connection_medium='wireless',ap_association=true,association_at=1000})
local a=snap(1000,n)
local h=H.capture(a,nil)
assert(#h.rows==1 and H.shouldSave(nil,h))
local b=snap(1060,client('wireless','ap1','associated',{connection_medium='wireless',ap_association=true,association_at=1000}))
A.remember(b,a);assert(b.nodes[6].link=='wireless','same fresh cached association must not become historical')
local c=snap(1100,client('learned','p4','recent',{switch_port='p4',connection_medium='unknown'}))
H.recover(c,h);assert(c.nodes[6].parent=='ap1' and c.nodes[6].link=='remembered' and c.nodes[6].state=='recent')
local d=snap(1100,client('learned','p4','static_only',{switch_port='p4'}))
H.recover(d,h);assert(d.nodes[6].state=='static_only','history alone cannot prove online')
local e=snap(1100,client('learned','p5','recent',{switch_port='p5'}))
H.recover(e,h);assert(e.nodes[6].parent=='p5')
local f=snap(1100,client('wireless','ap2','associated',{connection_medium='wireless',ap_association=true,association_at=1100}))
H.recover(f,h);assert(f.nodes[6].parent=='ap2')
local g=snap(1100,client('learned','p4','recent',{switch_port='p4',pve_vm=true}))
H.recover(g,h);assert(g.nodes[6].parent=='p4')
local k=snap(1100,client('learned','p4','recent',{switch_port='p4',manual_parent=true}))
H.recover(k,h);assert(k.nodes[6].parent=='p4')
local stale=snap(90000,client('learned','p4','recent',{switch_port='p4'}))
H.recover(stale,h);assert(stale.nodes[6].parent=='p4')
for _,vendor in ipairs({'Linksys','ASUS','H3C','Ruijie','Omada','Xiaomi','custom'})do
 local x=snap(1100,client('learned','p4','static_only',{switch_port='p4'}))
 W.merge(x,{{at=1100,valid=true,source=vendor,clients={{mac=m,wireless=true,parent='ap1'}}}},{})
 assert(x.nodes[6].state=='associated' and x.nodes[6].parent=='ap1')
end
print('Wireless recovery: same cached sample, independent online state, reboot history, roaming, wired/PVE/manual boundaries and shared vendor merge passed')
