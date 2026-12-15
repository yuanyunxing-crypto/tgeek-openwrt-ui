local root=arg[1] or 'native-ui/wireless-engine'
local E=dofile(root..'/collector.lua')
local bridge=dofile(root..'/adapters/legacy-bridge.lua')
local m='12:84:22:10:a7:ab'
local cam='02:00:00:00:00:02'
local mode='ok'
local function provider(t,now)
 if mode=='fail' and t.id=='a' then error('timeout') end
 local clients={}
 if t.id=='a' and mode~='empty' and mode~='roam' then clients={{mac=m,wireless=true,parent='ap-a',band='5GHz'},{mac=cam,wireless=true,parent='ap-a'}} end
 if t.id=='b' and mode=='roam' then clients={{mac=m,wireless=true,parent='ap-b',band='6GHz'}} end
 return {valid=true,at=now,clients=clients}
end
local targets={{id='a',vendor='linksys',interval=30},{id='b',vendor='asus',interval=30}}
local adapters={linksys=bridge(provider),asus=bridge(provider)}
local e=E.new(root,targets,adapters)
assert(#e:due(100)==2)
assert(e:collect('a',100) and e:collect('b',100))
local d=e:resolve({},100);assert(d[m].ap=='ap-a' and d[m].online=='online' and d[cam].online=='online')
local saved=e:export(100)
local reboot=E.new(root,targets,adapters);reboot:restore(saved,110)
d=reboot:resolve({},110);assert(d[m].last_ap=='ap-a' and d[m].online=='unknown')
assert(reboot:collect('a',110));assert(reboot:resolve({},110)[m].online=='online')
mode='fail';assert(not e:collect('a',130));assert(e:collect('b',130))
d=e:resolve({},130);assert(d[m].online=='stale' and d[m].last_ap=='ap-a')
assert(e:resolve({[m]={kind='traffic',at=130}},130)[m].online=='online')
assert(e.slots.a.next_at==135 and e.slots.b.next_at==160)
mode='empty';assert(e:collect('a',135));d=e:resolve({},135);assert(d[m].association=='historical' and d[m].online=='unknown')
mode='roam';assert(e:collect('b',160));d=e:resolve({},160);assert(d[m].ap=='ap-b' and d[m].radio=='6GHz')
assert(e:resolve({[cam]={kind='static_binding',at=160}},160)[cam].online=='unknown')
print('Independent wireless engine phase 1 fixtures passed')
