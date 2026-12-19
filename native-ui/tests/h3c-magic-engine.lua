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
