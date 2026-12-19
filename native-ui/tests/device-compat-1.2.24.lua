package.preload['luci.jsonc']=function()return {}end
local root=assert(arg[1])
local switch=dofile(root..'/usr/share/tgeek-panel/switch-config.lua')
local wireless=dofile(root..'/usr/share/tgeek-panel/wireless-config.lua')
local expected='00:11:22:33:44:55 20 4'
for _,mac in ipairs({'0011-2233-4455','0011.2233.4455','00-11-22-33-44-55','001122334455','00:11:22:33:44:55'}) do
 assert(switch.web_fdb(mac..' 20 4')==expected)
end
assert(not switch.web_fdb('0011-2233.4455 20 4'))
assert(not switch.web_fdb('01:11:22:33:44:55 20 4'))
assert(not switch.web_fdb('00:00:00:00:00:00 4'))
assert(switch.web_fdb('0011-2233-4455 20 4\n00:11:22:33:44:55 20 4')==expected)
local n=assert(wireless.normalize({address='192.168.5.3',kind='http',vendor='h3c-magic',password='discard-me'}))
assert(n.password==nil and n.username==nil and n.mesh_credentials==false)
assert(not wireless.normalize({address='8.8.8.8',kind='http',vendor='h3c-magic'}))
local f=assert(io.open(root..'/www/luci-static/resources/tgeek/wireless.js'));local body=f:read('*a');f:close()
assert(body:find("['http','EasyMesh 只读采集','h3c-magic']",1,true))
assert(body:find("row('品牌',brand)",1,true))
assert(body:find("row('设备类型',deviceType)",1,true))
assert(body:find("row('读取方式',kind)",1,true))
assert(not wireless.normalize({address='192.168.5.3',kind='snmp',vendor='h3c-magic',community='public'}))
assert(wireless.normalize({address='192.168.5.3',kind='snmp',vendor='h3c',community='public'}))
print('Device compatibility fixture OK (not a real device test)')
