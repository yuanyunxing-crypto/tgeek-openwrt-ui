local root=arg[1] or 'native-ui/wireless-engine'
local Collector=dofile(root..'/collector.lua')
local Projection=dofile(root..'/projection.lua')
local Bridge=dofile(root..'/topology-bridge.lua')

local phone='12:84:22:10:a7:ab'
local camera='02:00:00:00:00:02'
local phase='up'
local function ap_provider(t,now)
 if phase=='rebooting' then error('fixture: AP is rebooting') end
 return {
  valid=true,at=now,source='phase4-fixture',
  clients={{mac=phone,wireless=true,parent='ap-main',band='5GHz',ssid='fixture'}},
  aps={{id='ap-main',mac='02:00:00:00:00:10',online=true,at=now}}
 }
end
local targets={{id='ap-main',vendor='fixture',interval=10,retry=5,fresh=30,grace=90}}
local e=Collector.new(root,targets,{fixture=ap_provider})

-- AP-only reboot: collector process remains alive; failed polls must not
-- refresh the last-seen timestamp; successful polling rediscovers clients.
assert(e:collect('ap-main',100))
local d=e:resolve({},100)
assert(d[phone].online=='online' and d[phone].last_seen==100 and d[phone].ap=='ap-main')
phase='rebooting'
assert(not e:collect('ap-main',110))
d=e:resolve({},110)
assert(d[phone].online=='online' and d[phone].last_seen==100 and d[phone].ap=='ap-main')
assert(e:due(115)[1]=='ap-main')
assert(not e:collect('ap-main',115))
d=e:resolve({},115)
assert(d[phone].online=='online' and d[phone].last_seen==100)
assert(e:due(125)[1]=='ap-main')
phase='up'
assert(e:collect('ap-main',125))
d=e:resolve({},125)
assert(d[phone].online=='online' and d[phone].last_seen==125 and d[phone].ap=='ap-main')

-- OpenWrt-only restart: restored history is historical until a fresh AP poll.
local saved=e:export(125)
local restarted=Collector.new(root,targets,{fixture=ap_provider})
assert(restarted:restore(saved,130))
d=restarted:resolve({},130)
assert(d[phone].association=='historical' and d[phone].online=='unknown' and d[phone].last_ap=='ap-main')
assert(restarted:collect('ap-main',130))
d=restarted:resolve({},130)
assert(d[phone].association=='current' and d[phone].online=='online' and d[phone].last_seen==130)

-- Roaming: a later explicit disconnect from AP-A cannot erase a fresh
-- association already observed on AP-B.
local roam=Collector.new(root,{
 {id='ap-a',vendor='a',interval=10,fresh=30,grace=90},
 {id='ap-b',vendor='b',interval=10,fresh=30,grace=90}
},{
 a=function(t,now)
  if now==100 then return {valid=true,at=now,clients={{mac=phone,wireless=true,parent='ap-a'}}} end
  return {valid=true,at=now,clients={},disconnects={{mac=phone,at=now,source='explicit AP-A disconnect'}}}
 end,
 b=function(t,now)
  return {valid=true,at=now,clients={{mac=phone,wireless=true,parent='ap-b',band='6GHz'}}}
 end
})
assert(roam:collect('ap-a',100))
assert(roam:collect('ap-b',110))
assert(roam:collect('ap-a',120))
d=roam:resolve({},120)
assert(d[phone].online=='online' and d[phone].ap=='ap-b' and d[phone].radio=='6GHz')

-- Topology bridge: only current online wireless associations are projected.
-- Stale/history/wired rows and switch/PVE records must not cross this boundary.
local projected=Projection.build({
 [phone]={medium='wireless',association='current',online='online',ap='ap-b',parent_state='resolved',last_seen=120,source='fixture'},
 [camera]={medium='wireless',association='stale',online='stale',last_ap='ap-a',last_seen=80},
 ['02:00:00:00:00:03']={medium='wired',association='current',online='online',last_seen=120}
},120,{b={last_success=120}},{
 ['ap-b']={id='ap-b',online=true,status='fresh',at=120,discovered=true}
})
local bridge=assert(Bridge.snapshot(projected,120))
assert(#bridge.clients==1 and bridge.clients[1].mac==phone and bridge.clients[1].parent=='ap-b')
assert(#bridge.nodes==1 and bridge.nodes[1].id=='ap-b')
assert(bridge.switches==nil and bridge.pve==nil and bridge.fdb==nil)
print('V1.3.0 phase-4 AP reboot, OpenWrt restart, roaming and topology-boundary fixtures passed')
