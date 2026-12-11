-- Pure Lua regression for the actual embedded access module, no router I/O.
local M=dofile(arg[1])
local mac='02:00:00:00:00:01'
local function node(id,kind,parent,info)
 return {id=id,kind=kind,parent=parent,label=id,state='sampled',info=info or {}}
end
local function snapshot(at,client,includeAp)
 local nodes={node('router','router'),node('if:eth0','port','router',{role='access'}),node('switch:1','switch','if:eth0'),node('switch:1:port:4','switch_port','switch:1'),node('switch:1:port:5','switch_port','switch:1'),node('group:subnet','group','if:eth0')}
 if includeAp~=false then nodes[#nodes+1]=node('ap:1','wifi','switch:1:port:4');nodes[#nodes+1]=node('ap:2','wifi','switch:1:port:5') end
 if client then nodes[#nodes+1]=client end
 return {sampled_at=at,nodes=nodes,counts={},capabilities={dhcp=true}}
end
local function c(parent,link,info,state)
 info=info or {};info.mac=mac;info.lease_until=info.lease_until or 10000
 local n=node('client:'..mac,'client',parent,info);n.link=link;n.state=state or 'recent';return n
end
local function find(out)
 for _,n in ipairs(out.nodes)do if n.kind=='client'then return n end end
end
local function step(prev,now,client,expected,link,includeAp)
 local out=snapshot(now,client,includeAp)
 M.remember(out,prev);M.finalizeClients(out,function()return false end)
 local n=find(out);assert(n and n.parent==expected and n.link==link,'expected '..expected..'/'..link..', got '..tostring(n and n.parent)..'/'..tostring(n and n.link))
 return out,n
end
local a=snapshot(100,c('ap:1','wireless',{connection_medium='wireless',ap_association=true,association_at=100,medium_sources={'ASUS 客户端表'}}))
local b,n=step(a,160,c('group:subnet','subnet',{},'lease_only'),'ap:1','remembered',false)
assert(n.info.last_attachment_at==100 and n.info.last_attachment_medium=='wireless' and n.state=='history_only')
local b2,n2=step(b,220,c('group:subnet','subnet',{},'lease_only'),'ap:1','remembered',false)
assert(n2.info.last_attachment_at==100)
step(b2,280,c('ap:2','wireless',{connection_medium='wireless',ap_association=true,association_at=280}),'ap:2','wireless')
local f=snapshot(100,c('switch:1:port:4','learned',{switch_port='switch:1:port:4',switch_fdb_at=100,connection_medium='unknown'}))
local g,z=step(f,160,c('group:subnet','subnet',{},'lease_only'),'switch:1:port:4','remembered')
assert(z.info.last_attachment_medium=='unknown')
step(g,220,c('switch:1:port:5','learned',{switch_port='switch:1:port:5',switch_fdb_at=220,connection_medium='unknown'}),'switch:1:port:5','learned')
local i=snapshot(100,c('switch:1','inference',{passive_switch_inferred=true,display_switch='switch:1'}))
local j,k=step(i,160,c('group:subnet','subnet',{},'lease_only'),'switch:1','remembered')
assert(k.info.last_attachment_kind=='inferred')
step(g,220,c('switch:1','inference',{passive_switch_inferred=true,display_switch='switch:1'}),'switch:1:port:4','remembered')
local expiry=snapshot(10001,c('group:subnet','subnet',{lease_until=10000},'lease_only'))
M.remember(expiry,j);M.finalizeClients(expiry,function()return false end);assert(not find(expiry),'expired lease must disappear')
local missing=snapshot(220,nil);missing.capabilities.dhcp=false
M.remember(missing,j);M.finalizeClients(missing,function()return false end);assert(find(missing) and find(missing).parent=='switch:1')
print('attachment memory regression passed')
