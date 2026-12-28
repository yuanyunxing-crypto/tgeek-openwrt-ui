local path='root/usr/share/tgeek-panel/switch-config.lua'
local request,last,saved,now,writes=nil,nil,{},1000,0
package.preload['luci.jsonc']=function()return {
 parse=function()return request end,
 stringify=function(v)last=v;return '{}'end,
}end
local cfg=dofile(path)
cfg.read=function()return saved,'[]'end
cfg.write=function(rows)writes=writes+1;saved=rows;return true end
_TEST_SWITCH_CFG=cfg
local file=assert(io.open('root/usr/libexec/rpcd/tgeek.switches','rb'))
local script=file:read('*a');file:close()
script=script:gsub('^#![^\n]*\n','',1)
local changed,count=script:gsub("dofile%('/usr/share/tgeek%-panel/switch%-config.lua'%)",'_TEST_SWITCH_CFG')
assert(count==1,'test must exercise the generated RPC handler')
local load_code=loadstring or load
local handler=assert(load_code(changed))
local read=io.read;io.read=function()return '{}'end
local clock=os.time;os.time=function()return now end
local println=print;print=function()end
arg={'call','save'}
local function submit(row)
 request=row;last=nil;handler();return last
end
local function row(fdb,refresh)
 return {address='192.168.10.12',version='web',web_url='http://192.168.10.12',
  web_auth='none',web_model='sks3200-8e1x',enabled=true,web_fdb=fdb,web_refresh=refresh}
end
local reply=submit(row('02:00:00:00:01:01 动态 9 1',false))
assert(reply and reply.targets[1].web_model=='sks3200-8e1x')
assert(saved[1].web_fdb=='02:00:00:00:01:01 1 9' and saved[1].web_at==1000)
assert(not reply.targets[1].password,'saved credentials must not be returned')
now=2000
submit(row('02:00:00:00:01:01 1 9',false))
assert(saved[1].web_at==1000,'unchanged data must not renew its timestamp')
submit(row('02:00:00:00:01:01 1 9',true))
assert(saved[1].web_at==2000,'explicitly reconfirmed data renews the snapshot')
local prior=writes
reply=submit(row('02:00:00:00:01:01 动态 10 1',true))
assert(reply and reply.error and writes==prior,'an invalid model port must not be written')
reply=submit(row('02:00:00:00:01:01 静态 9 1',true))
assert(reply and reply.error and writes==prior,'static rows must not become current dynamic observations')
now=3000
local mrow=row('1 02:00:00:00:01:01 10 dynamic 9',true)
mrow.web_model='sks3200m-8gpy1xf'
reply=submit(mrow)
assert(reply and reply.targets[1].web_model=='sks3200m-8gpy1xf')
assert(saved[1].web_fdb=='02:00:00:00:01:01 10 9' and saved[1].web_at==3000)
prior=writes;mrow.web_fdb='1 02:00:00:00:01:01 10 static 9'
reply=submit(mrow)
assert(reply and reply.error and writes==prior,'SKS3200M static entries must be rejected')
io.read=read;os.time=clock;print=println
print('PASS: SKS3200 RPC normalization, invalid input and explicit snapshot refresh')
