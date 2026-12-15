-- Runs only after the existing collector publishes a successful snapshot.
local json=require 'luci.jsonc'
local history=dofile('/usr/share/tgeek-panel/topology-wireless-history.lua')
local path='/etc/tgeek-panel/wireless-history-v1.json'
local function read(p,limit)
 local f=io.open(p,'rb');if not f then return end
 local s=f:read(limit+1);f:close()
 if not s or #s>limit then return end
 local ok,v=pcall(json.parse,s);if ok and type(v)=='table' then return v end
end
local sample=read(arg[1],196608)
if not sample or type(sample.sampled_at)~='number' or type(sample.nodes)~='table' or sample.partial==true then return end
local old=read(path,32768)
local new=history.capture(sample,old)
if not history.shouldSave(old,new) then return end
local body=json.stringify(new)
if not body or #body>32768 then return end
local tmp=path..'.tmp'
local f=io.open(tmp,'wb');if not f then return end
local ok=f:write(body);local closed=f:close()
if ok and closed then os.rename(tmp,path) end
os.remove(tmp)
