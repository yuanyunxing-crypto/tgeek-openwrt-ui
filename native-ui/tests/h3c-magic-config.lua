package.preload['luci.jsonc']=function()return {}end
local M=dofile(arg[1])
local c=assert(M.normalize({address='192.168.1.2',kind='http',vendor='h3c-magic',port=80,password='must-not-save'}))
assert(c.vendor=='h3c-magic' and not c.password and not c.username)
assert(not M.normalize({address='8.8.8.8',kind='http',vendor='h3c-magic'}))
assert(not M.normalize({address='192.168.1.2',kind='http',vendor='linksys',port=80}))
assert(M.normalize({address='192.168.1.2',kind='snmp',community='public'}))
print('H3C Magic diagnostic-only configuration and existing SNMP boundaries passed')
