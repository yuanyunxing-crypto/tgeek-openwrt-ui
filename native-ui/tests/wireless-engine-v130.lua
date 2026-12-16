local root=arg[1] or 'native-ui/wireless-engine'
local E=dofile(root..'/collector.lua');local N=dofile(root..'/normalizer.lua')
local mac='12:84:22:10:a7:ab';local cam='02:00:00:00:00:02';local mode='ok'
local function provider(t,now)
 if mode=='fail'and t.id=='a'then error('timeout')end
 if mode=='empty'then return {valid=true,at=now,clients={},source='empty-but-not-authoritative'}end
 if t.id=='a'and mode~='roam'then return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-a',band='5GHz'},{mac=cam,wireless=true,parent='ap-a'}},source='fixture'}end
 if t.id=='b'and mode=='roam'then return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-b',band='6GHz'}},source='fixture'}end
 return {valid=true,at=now,clients={},source='fixture'}
end
local targets={{id='a',vendor='linksys',interval=30},{id='b',vendor='asus',interval=30}}
local e=E.new(root,targets,{linksys=provider,asus=provider})
assert(#e:due(100)==2);assert(e:collect('a',100)and e:collect('b',100))
local d=e:resolve({},100);assert(d[mac].ap=='ap-a'and d[mac].online=='online'and d[cam].online=='online')
local saved=e:export(100);local reboot=E.new(root,targets,{linksys=provider,asus=provider});assert(reboot:restore(saved,110))
d=reboot:resolve({},110);assert(d[mac].last_ap=='ap-a'and d[mac].online=='unknown'and d[mac].association=='historical')
assert(reboot:collect('a',110));assert(reboot:resolve({},110)[mac].online=='online')
mode='fail';assert(not e:collect('a',130));assert(e:collect('b',130))
d=e:resolve({},130);assert(d[mac].online=='online'and d[mac].ap=='ap-a')
assert(e.slots.a.next_at==135 and e.slots.b.next_at==160)
mode='empty';assert(e:collect('a',135));d=e:resolve({},135);assert(d[mac].association=='current'and d[mac].ap=='ap-a')
mode='roam';assert(e:collect('b',160));d=e:resolve({},160);assert(d[mac].ap=='ap-b'and d[mac].radio=='6GHz')
local lease=E.new(root,{{id='lease',vendor='none',interval=30}},{})
assert(lease:resolve({[cam]={kind='static_binding',at=160}},160)[cam].online=='unknown')
local dis=E.new(root,targets,{linksys=function(t,now)return {valid=true,at=now,clients={},disconnects={{mac=mac,at=now,source='explicit AP disconnect'}}}end,asus=provider})
dis:collect('a',100);assert(dis:resolve({},100)[mac].online=='offline')
local empty=E.new(root,{{id='a',vendor='x',interval=30}},{x=function(t,now)return {valid=true,authoritative=true,at=now,clients={}}end})
empty.slots.a.current={[mac..'|ap-a|']={mac=mac,ap='ap-a',medium='wireless',at=80,target='a'}}
assert(empty:collect('a',100));d=empty:resolve({},100);assert(d[mac].association=='historical'and d[mac].online=='unknown')
local L=dofile(root..'/adapters/linksys.lua')(root)
local lr=L.parse({result='OK',output={devices={{friendlyName='phone',connections={{macAddress=mac,connectionType='Wireless',parentDeviceID='mesh-1'}}}}}},{result='OK'},100,'192.168.2.3')
assert(lr.valid and #lr.clients==1 and lr.clients[1].wireless and lr.clients[1].mac==mac)
local O=dofile(root..'/adapters/omada.lua')(root)
local om=O.parse({errorCode=0,result={data={{mac=mac,wireless=true,apMac='02:00:00:00:00:10',active=true}}}},100)
assert(om.valid and #om.clients==1 and om.clients[1].parent=='02:00:00:00:00:10')
local H=dofile(root..'/adapters/h3c.lua')(root)
local hs=H.snmp('',100,{ok=true});assert(hs.valid and #hs.clients==0)
assert(N.mac(mac)==mac and N.mac('01:00:5e:00:00:01')==nil)
local LP=dofile(root..'/providers/linksys.lua')(root);local calls={}
local fake={http=function(target,method,path,headers,body)
 calls[#calls+1]=headers[2]
 if headers[2]:find('GetDevices3',1,true)then return {result='OK',output={devices={{friendlyName='phone',connections={{macAddress=mac,connectionType='Wireless'}}}}}}end
 return {result='OK',output={backhaulDevices={}}}
end}
local pr=LP({address='192.168.2.3',username='u',password='p'},200,fake)
assert(pr and pr.valid and #pr.clients==1 and #calls==3)
local Transport=dofile(root..'/transport.lua')
assert(Transport.validate_target({address='192.168.2.3',port=80}))
assert(not Transport.validate_target({address='8.8.8.8',port=80}))
assert(Transport.validate_path('/JNAP/'))
assert(not Transport.validate_path('/../../etc/passwd'))
local Config=dofile(root..'/config.lua')
local normalized=assert(Config.normalize({{address='192.168.2.3',kind='http',vendor='auto',username='admin',password='test'}}))
assert(#normalized==1 and normalized[1].id=='192.168.2.3-http-80')
assert(not Config.normalize({{address='8.8.8.8',kind='http',vendor='auto',username='admin',password='test'}}))
print('Independent wireless engine core, adapters, providers, transport and config fixtures passed')

local Projection=dofile(root..'/projection.lua')
local projected=Projection.build({
 [mac]={medium='wireless',association='current',online='online',ap='ap-a',parent_state='resolved',ssid='Home',radio='5GHz',last_seen=200},
 [cam]={medium='wireless',association='historical',online='unknown',last_ap='ap-b',last_seen=100},
 ['02:00:00:00:00:03']={medium='wired',association='current',online='online'}
},200,{a={status='partial'}})
assert(#projected.clients==1 and projected.clients[1].mac==mac and projected.clients[1].parent=='ap-a')
assert(#projected.history==1 and projected.history[1].last_ap=='ap-b')
assert(projected.switches==nil and projected.pve==nil)
local conflict=E.new(root,targets,{linksys=function(t,now)return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-a'}}}end,asus=function(t,now)return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-b'}}}end})
conflict:collect('a',200);conflict:collect('b',200)
d=conflict:resolve({},200);assert(d[mac].online=='online' and d[mac].ap==nil and d[mac].parent_state=='unresolved')

local Asus=dofile(root..'/providers/asus.lua')(root);local asus_calls={}
local asus_io={http=function(t,method,path,headers,body)
 asus_calls[#asus_calls+1]={path=path,body=body}
 if path=='/login.cgi'then return {asus_token='abc123'}end
 if body=='hook=get_allclientlist()'then return {get_allclientlist={['02:00:00:00:00:10']={['5G']={[mac]={isOnline=1,ip='192.168.2.20',ssid='Home'}}}}}end
 return {get_cfg_clientlist={}}
end}
local ar=Asus({username='u',password='~',port=80,address='192.168.2.3'},300,asus_io)
assert(ar and ar.valid and #ar.clients==1 and ar.clients[1].parent=='02:00:00:00:00:10')
assert(asus_calls[1].body=='login_authorization=dTp%2B')
local Xiaomi=dofile(root..'/adapters/xiaomi.lua')(root)
local xr=Xiaomi.parse({code=0,list={{mac=mac,online=0,type=1}}},{},300,{})
assert(xr.valid and #xr.clients==0)
local h3c=H.snmp('.1.3.6.1.4.1.25506.2.75.3.1.1.1.5.0.224.76.104.0.212 = INTEGER: 1\n',300,{ok=true})
assert(h3c.valid and #h3c.clients==1 and h3c.clients[1].mac=='00:e0:4c:68:00:d4')
local cfgdup=Config.normalize({
 {address='192.168.2.3',kind='http',vendor='auto',username='admin',password='x'},
 {address='192.168.2.3',kind='http',vendor='auto',username='admin',password='y'}
})
assert(cfgdup==nil)

local xoff=Xiaomi.parse({code=0,list={{mac=mac,online=0,type=1}}},{},400,{})
assert(xoff.valid and #xoff.clients==0 and #xoff.disconnects==1 and xoff.disconnects[1].mac==mac)
local recover=E.new(root,{{id='one',vendor='one',interval=30}},{one=function(t,now)
 if now==100 then return {valid=true,at=now,clients={},disconnects={{mac=mac,at=now}}}end
 return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-new'}}}
end})
assert(recover:collect('one',100));assert(recover:resolve({},100)[mac].online=='offline')
assert(recover:collect('one',130));assert(recover:resolve({},130)[mac].online=='online' and recover:resolve({},130)[mac].ap=='ap-new')

local linknodes=L.parse({result='OK',output={devices={
 {nodeType='mesh',deviceID='mesh-ap-1',friendlyName='Mesh AP',connections={{macAddress='02:00:00:00:00:10',ipAddress='192.168.2.10'}}},
 {friendlyName='phone',connections={{macAddress=mac,connectionType='Wireless',parentDeviceID='mesh-ap-1'}}
}}}},{result='OK'},500,'192.168.2.3')
assert(linknodes.valid and #linknodes.aps==2)
local meshnode=nil;for _,a in ipairs(linknodes.aps)do if a.id=='mesh-ap-1'then meshnode=a end end
assert(meshnode and meshnode.mac=='02:00:00:00:00:10' and linknodes.controller_online==true)
assert(linknodes.clients[1].parent=='mesh-ap-1')
local withap=E.new(root,{{id='l',vendor='linksys',interval=30}},{linksys=function(t,now)return linknodes end})
withap:collect('l',500);local devs,apnodes=withap:resolve({},500)
assert(apnodes['mesh-ap-1'] and apnodes['mesh-ap-1'].mac=='02:00:00:00:00:10')
local projected_ap=Projection.build(devs,500,{},apnodes)
assert(#projected_ap.aps==2 and projected_ap.controller_online==true)

local Bridge=dofile(root..'/topology-bridge.lua')
local bridged=Bridge.snapshot(projected_ap,500)
assert(bridged and bridged.valid and #bridged.nodes==2 and #bridged.clients==1 and bridged.controller_online==true)
assert(bridged.clients[1].parent=='mesh-ap-1' and bridged.clients[1].wireless==true)
local stale_projection={version=1,sampled_at=600,aps={},diagnostics={},clients={{mac=mac,wireless=true,online='stale',association='stale',parent='ap-a'}}}
local stale_bridge=Bridge.snapshot(stale_projection,600)
assert(stale_bridge==nil)

local apengine=E.new(root,{{id='ap',vendor='ap',interval=10,fresh=30,grace=90}},{ap=function(t,now)return {valid=true,at=now,clients={},aps={{id='ap-x',mac='02:00:00:00:00:20',online=true}}}end})
assert(apengine:collect('ap',100))
local _,apfresh=apengine:resolve({},100);assert(apfresh['ap-x'].status=='fresh'and apfresh['ap-x'].online==true)
local _,apstale=apengine:resolve({},140);assert(apstale['ap-x'].status=='stale'and apstale['ap-x'].online==false)
local stale_ui=Projection.build({},140,apengine:diagnostics(),apstale);local stale_node=Bridge.snapshot(stale_ui,140).nodes[1]
assert(stale_node.discovered==true and stale_node.online==false and stale_node.controller==false)
local _,aphistory=apengine:resolve({},250);assert(aphistory['ap-x'].status=='historical')

local snmpcfg=Config.normalize({{address='192.168.2.4',kind='snmp',vendor='auto',community='public/a:b=c'}})
assert(snmpcfg and snmpcfg[1].vendor=='auto' and snmpcfg[1].community=='public/a:b=c')
local sshcfg=Config.normalize({{address='192.168.2.5',kind='ssh',vendor='auto',username='readonly',key_name='id_ed25519'}})
assert(sshcfg and sshcfg[1].vendor=='auto' and sshcfg[1].port==22)
local omadacfg=Config.normalize({{address='192.168.2.6',kind='omada',username='client',password='secret',controller_id='c1',site_id='s1'}})
assert(omadacfg and omadacfg[1].vendor=='omada' and omadacfg[1].https==true)
local Auto=dofile(root..'/providers/auto.lua')(root);local ssh_commands={}
local auto_ssh={ssh_exec=function(target,command)
 ssh_commands[#ssh_commands+1]=command
 if command=='show ac-config client'then return {ok=true,body='STA MAC WLAN AP MAC\n'..mac..' wlan1 02:00:00:00:00:30\n'}end
 return {ok=true,body='unknown command\n'}
end}
local auto_ruijie=Auto({kind='ssh',address='192.168.2.5',port=22,username='readonly',key_name='id'},600,auto_ssh)
assert(auto_ruijie and auto_ruijie.valid and #auto_ruijie.clients==1 and auto_ruijie.clients[1].parent=='02:00:00:00:00:30')
assert(#ssh_commands==1 and ssh_commands[1]=='show ac-config client')
local h3c_commands={}
local auto_h3c=Auto({kind='ssh',address='192.168.2.5',port=22,username='readonly',key_name='id'},600,{ssh_exec=function(target,command)
 h3c_commands[#h3c_commands+1]=command
 if command=='display wlan client'then return {ok=true,body='MAC Address Username AP Name RID IP Address State\n'..mac..' phone ap1 1 192.168.2.20 Run\n'}end
 return {ok=true,body='unknown command\n'}
end})
assert(auto_h3c and auto_h3c.valid and #auto_h3c.clients==1 and h3c_commands[2]=='display wlan client')

local roam_disconnect=E.new(root,{{id='ap-a',vendor='a',interval=30},{id='ap-b',vendor='b',interval=30}},{
 a=function(t,now)if now==100 then return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-a'}}}end;return {valid=true,at=now,clients={},disconnects={{mac=mac,at=now}}}end,
 b=function(t,now)return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-b'}}}end
})
assert(roam_disconnect:collect('ap-a',100) and roam_disconnect:collect('ap-b',100))
assert(roam_disconnect:collect('ap-a',130))
assert(roam_disconnect:resolve({},130)[mac].online=='online' and roam_disconnect:resolve({},130)[mac].ap=='ap-b')
assert(roam_disconnect:resolve({},251)[mac].online=='offline')

local AsusParser=dofile(root..'/adapters/asus.lua')(root)
local asus_parent='02:00:00:00:00:10'
local ap_hint=AsusParser.parse({get_cfg_clientlist={{mac=asus_parent,online='1',alias='mesh'}}},{get_allclientlist={[asus_parent]={['5G']={[mac]={isOnline=1}}}}},700,'192.168.2.3')
assert(ap_hint.aps[1].online==true and ap_hint.aps[1].hint_online==false and ap_hint.clients[1].parent==asus_parent)
local h3c_off=H.cli('MAC Address Username AP Name RID IP Address State\n'..mac..' phone ap1 1 192.168.2.20 Offline\n',700)
assert(h3c_off.valid and #h3c_off.clients==0 and #h3c_off.disconnects==1)

assert(Transport.command_ok(true) and Transport.command_ok(0))
assert(not Transport.command_ok(false) and not Transport.command_ok(nil) and not Transport.command_ok(1))

local capengine=E.new(root,{{id='cap',vendor='cap',interval=30}},{cap=function(t,now)
 local rows={};local base=now==1000 and 0 or 192
 for i=1,192 do rows[#rows+1]={mac=string.format('02:00:00:00:%02x:%02x',math.floor((base+i)/256),(base+i)%256),wireless=true,parent='ap-cap'}end
 return {valid=true,at=now,clients=rows}
end})
assert(capengine:collect('cap',1000));assert(capengine:collect('cap',1030))
assert((function()local n=0;for _ in pairs(capengine.slots.cap.current)do n=n+1 end;return n end)()<=192)
assert((function()local n=0;for _ in pairs(capengine.slots.cap.history)do n=n+1 end;return n end)()<=192)
local many={}
for i=1,140 do
 local m=string.format('02:01:00:00:%02x:%02x',math.floor(i/256),i%256)
 many[m]={medium='wireless',association='current',online='online',ap='ap',last_seen=1000+i}
end
local limited=Projection.build(many,1200,{}, {})
assert(#limited.clients==96)

local many_history={}
for i=1,140 do
 local m=string.format('02:02:00:00:%02x:%02x',math.floor(i/256),i%256)
 many_history[m]={medium='wireless',association='historical',online='unknown',last_ap='ap',last_seen=1000+i}
end
local limited_history=Projection.build(many_history,1200,{}, {})
assert(#limited_history.history==96)

local hold=E.new(root,{{id='hold',vendor='hold',interval=30}},{hold=function(t,now)
 if now==2000 then return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-hold'}}}end
 error('one poll timeout')
end})
assert(hold:collect('hold',2000))
assert(not hold:collect('hold',2030))
assert(hold:resolve({},2030)[mac].online=='online' and hold:resolve({},2030)[mac].ap=='ap-hold')
assert(hold:resolve({},2100)[mac].online=='stale')
assert(hold:resolve({},2151)[mac].online=='pending')

local Scheduler=dofile(root..'/scheduler.lua')
local tuned=Config.normalize({{address='192.168.2.44',kind='http',vendor='linksys',username='admin',password='secret',interval=45,retry=8,fresh=120,grace=300}})
local tuned_policy=Scheduler.policy(tuned[1])
assert(tuned_policy.interval==45 and tuned_policy.retry==8 and tuned_policy.fresh==120 and tuned_policy.grace==300)

local reboot_ap=E.new(root,{{id='ap-reboot',vendor='linksys',interval=30}},{linksys=function(target,now)
 if now==3030 then error('AP rebooting / API temporarily unavailable')end
 return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-after-reboot',band='5GHz'}}}
end})
assert(reboot_ap:collect('ap-reboot',3000))
assert(not reboot_ap:collect('ap-reboot',3030))
assert(reboot_ap:resolve({},3030)[mac].online=='online')
assert(reboot_ap:collect('ap-reboot',3035))
local recovered=reboot_ap:resolve({},3035)[mac]
assert(recovered.online=='online' and recovered.ap=='ap-after-reboot' and recovered.last_seen==3035)

-- ASUS medium classification regression: wired_mac is Ethernet, not Wi-Fi.
local mixed_wired='02:00:00:00:00:41'
local mixed_radio='02:00:00:00:00:42'
local mixed_radio5='02:00:00:00:00:43'
local mixed_unknown='02:00:00:00:00:44'
local asus_mixed=AsusParser.parse(
 {get_cfg_clientlist={{mac=asus_parent,online='1',alias='mesh'}}},
 {get_allclientlist={[asus_parent]={
  wired_mac={
   [mixed_wired]={isOnline=1,ip='192.168.2.41'},
   [asus_parent]={isOnline=1,ip='192.168.2.10'}
  },
  ['2G']={[mixed_radio]={isOnline=1,ip='192.168.2.42',ssid='Home'}},
  ['5G1']={[mixed_radio5]={isOnline=1,ip='192.168.2.43',ssid='Home-5G'}},
  ['unclassified-radio']={[mixed_unknown]={isOnline=1,ip='192.168.2.44'}}
 }}},701,'192.168.2.3')
assert(asus_mixed.valid and asus_mixed.partial==true)
local mixed={}
for _,r in ipairs(asus_mixed.clients)do mixed[r.mac]=r end
assert(mixed[mixed_wired] and mixed[mixed_wired].wireless==false)
assert(mixed[mixed_radio] and mixed[mixed_radio].wireless==true and mixed[mixed_radio].radio=='2G')
assert(mixed[mixed_radio5] and mixed[mixed_radio5].wireless==true and mixed[mixed_radio5].radio=='5G1')
assert(mixed[mixed_unknown]==nil)
assert(mixed[asus_parent]==nil,'AiMesh node MAC must not be emitted as an end-user client')
local medium_engine=E.new(root,{{id='asus-medium',vendor='asus',interval=30}},{asus=function()return asus_mixed end})
assert(medium_engine:collect('asus-medium',701))
local medium_devices=medium_engine:resolve({},701)
assert(medium_devices[mixed_wired].medium=='wired')
assert(medium_devices[mixed_radio].medium=='wireless')
local medium_projection=Projection.build(medium_devices,701,{}, {})
local projected_macs={}
for _,r in ipairs(medium_projection.clients)do projected_macs[r.mac]=true end
assert(not projected_macs[mixed_wired] and projected_macs[mixed_radio] and projected_macs[mixed_radio5])

-- All vendors share the same conflict and migration contract.
for _,vendor in ipairs({'asus','linksys','xiaomi','omada','h3c','ruijie','future-vendor'})do
 local test=E.new(root,{{id='one',vendor=vendor,interval=30}},{[vendor]=function(t,now)
  if now==100 then return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-a'}}}end
  if now==130 then return {valid=true,at=now,clients={{mac=mac,wireless=true,parent='ap-a'},{mac=mac,wireless=false,parent='ap-a'}}}end
  return {valid=true,at=now,clients={{mac=mac,wireless=false}}}
 end})
 assert(test:collect('one',100))
 assert(test:export(100).version==2 and #test:export(100).rows==1)
 assert(test:collect('one',130))
 local a=test:resolve({},130)[mac]
 assert(a.medium=='unknown' and a.ap==nil)
 assert(#test:export(130).rows==0)
 assert(test:collect('one',160))
 assert(test:resolve({},160)[mac].medium=='wired')
 assert(#test:export(160).rows==0)
 local old={version=1,saved_at=100,rows={{target='one',mac=mac,ap='ap-a',at=100,medium='wireless'}}}
 assert(not test:restore(old,160))
 local cache=dofile(root..'/cache.lua')
 assert(not cache.accept(test.slots.one,{status='partial',at=100,rows={}}))
 assert(test:resolve({},160)[mac].medium=='wired')
end
print('All-vendor medium conflict, monotonic cache and history migration fixtures passed')

-- r4 field regressions: controller inventory must not cancel a real station.
local mesh='02:00:00:00:00:20'
local ar=AsusParser.parse({get_cfg_clientlist={{mac=asus_parent,online=1},{mac=mesh,online=1}}},{get_allclientlist={[asus_parent]={wired_mac={[mac]={ip='192.168.2.132'},[cam]={ip='192.168.2.11'}}},[mesh]={['2G']={[mac]={ip='192.168.2.131'}}}}},800,'192.168.2.8')
local by={};for _,r in ipairs(ar.clients)do assert(not by[r.mac]);by[r.mac]=r end
assert(by[mac].wireless and by[mac].parent==mesh and by[cam].wireless==false)
local lr4=L.parse({result='OK',output={devices={{nodeType='Master',deviceID='node-one',connections={{macAddress=mesh,ipAddress='192.168.2.3'}}},{friendlyName='phone',knownInterfaces={{macAddress=mac,interfaceType='Wireless'}}}}}},{},800,'192.168.2.3',{result='OK',output={nodeWirelessConnections={{deviceID='node-one',connections={{macAddress=mac,wireless={bssid=asus_parent}}}}}}})
assert(#lr4.clients==1 and lr4.clients[1].mac==mac and lr4.clients[1].parent=='node-one')
local p4=Projection.build({[cam]={medium='wired',association='current',online='online',last_seen=800}},800,{}, {})
assert(#p4.media==1 and #p4.clients==0)
local o4={sampled_at=800,nodes={{id='router',kind='router',info={}},{id='lan',kind='port',info={}},{id='ap',kind='wifi',info={}},{id='camera',kind='client',parent='ap',link='remembered',info={mac=cam,subnet_access='lan',last_attachment_medium='wireless',last_attachment_at=700}}}}
Bridge.applyMedia(o4,p4)
assert(o4.nodes[4].parent=='lan' and o4.nodes[4].info.connection_medium=='wired' and not o4.nodes[4].info.last_attachment_medium)
print('r4 ASUS inventory, Linksys node station and wired handoff fixtures passed')
