local root='/usr/share/tgeek-wireless-engine'
local json=require 'luci.jsonc'
local Config=dofile(root..'/config.lua')
local Collector=dofile(root..'/collector.lua')
local Providers=dofile(root..'/providers/registry.lua')
local Transport=dofile(root..'/transport.lua')
local Projection=dofile(root..'/projection.lua')
local Refresh=dofile(root..'/topology-refresh.lua')
local function read_json(path,limit)
 local f=io.open(path,'rb');if not f then return nil end
 local body=f:read((limit or 32768)+1)or '';f:close();if #body>(limit or 32768)then return nil end
 local ok,value=pcall(json.parse,body);return ok and type(value)=='table'and value or nil
end
local function atomic_json(path,value)
 local body=json.stringify(value);if type(body)~='string'then return false end
 local tmp=path..'.tmp'
 local f=io.open(tmp,'wb');if not f then return false end
 os.execute('chmod 600 '.."'"..tmp.."'")
 local ok=f:write(body);local closed=f:close()
 if not ok or not closed then os.remove(tmp);return false end
 os.execute('chmod 600 '.."'"..tmp.."'")
 if not os.rename(tmp,path)then os.remove(tmp);return false end
 return true
end
local function signature(rows)
 local out={}
 for _,r in ipairs(rows or {})do out[#out+1]=table.concat({r.target or '',r.mac or '',r.ap or ''},'|')end
 table.sort(out);return table.concat(out,'\n')
end
local function command_ok(v)return v==true or v==0 end
local function ensure_dir(path)
 local q="'"..path.."'"
 local result=os.execute('test ! -L '..q..' && mkdir -p -m 700 '..q..' && chmod 700 '..q..' 2>/dev/null')
 return command_ok(result)
end
if not ensure_dir('/var/run/tgeek-wireless')then io.stderr:write('TGEEK wireless runtime directory is unsafe or unavailable', '\n');os.exit(1)end
local targets,config_error=Config.read('/etc/tgeek-panel/access-points.json')
if not targets then io.stderr:write('TGEEK wireless config: ',tostring(config_error),'\n');os.exit(1)end
local providers=Providers.new(root)
local engine=Collector.new(root,targets,providers)
if not ensure_dir('/etc/tgeek-panel/wireless-engine')then io.stderr:write('TGEEK wireless history directory is unsafe or unavailable', '\n');os.exit(1)end
local history_path='/etc/tgeek-panel/wireless-engine/history.json'
local stored=read_json(history_path,32768)
local restored=stored and engine:restore(stored,os.time())or false
if not restored then stored=nil end
local last_signature=stored and signature(stored.rows)or nil
local last_persist=stored and tonumber(stored.saved_at)or 0
local workdirs={}
for i,t in ipairs(targets)do workdirs[t.id]='/var/run/tgeek-wireless/work.'..i end
-- Coalesce local lease-file changes and actual association changes. No
-- credentials or lease contents are stored, and the existing topology lock
-- continues to own concurrent collection. This is active only with the engine.
local fs_ok,fs=pcall(require,'nixio.fs')
local function lease_stamp()
 if not fs_ok or type(fs.stat)~='function' then return nil end
 local stat=fs.stat('/tmp/dhcp.leases')
 if type(stat)~='table' then return nil end
 return tostring(stat.mtime or '')..':'..tostring(stat.size or '')
end
local refresh_due=Refresh.new()
while true do
 local now=os.time()
 for _,id in ipairs(engine:due(now))do
  local target
  for _,t in ipairs(targets)do if t.id==id then target=t;break end end
  if target then
   local transport=Transport.new(workdirs[id])
   if transport then engine:collect(id,os.time(),transport)else engine:collect(id,os.time(),{})end
  end
 end
 now=os.time()
 local export=engine:export(now);local sig=signature(export.rows)
 if sig~=last_signature or (#export.rows>0 and now-last_persist>=21600)then
  if atomic_json(history_path,export)then last_signature=sig;last_persist=now end
 end
 local devices,aps=engine:resolve({},now)
 local snapshot=Projection.build(devices,now,engine:diagnostics(),aps)
 atomic_json('/var/run/tgeek-wireless/engine.json',snapshot)
 atomic_json('/var/run/tgeek-wireless/evidence.json',{sampled_at=now,targets=engine:evidence()})
 local lock=fs_ok and type(fs.stat)=='function' and fs.stat('/var/run/tgeek-topology/lock')
 local lock_time=type(lock)=='table' and tonumber(lock.mtime)
 local locked=lock and (not lock_time or now<lock_time or now-lock_time<=60)
 if refresh_due(now,lease_stamp(),sig,locked) then
  os.execute('/usr/libexec/tgeek-panel-topology refresh >/dev/null 2>&1 &')
 end
 os.execute('sleep 2')
end
