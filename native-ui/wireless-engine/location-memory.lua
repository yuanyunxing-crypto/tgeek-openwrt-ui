-- Persistent last-location ledger. Never treats history as online evidence.
-- Local-only, fixed capacity and no time expiry. Runtime snapshot remains the
-- authority for current activity; the ledger only supplements prior paths.
local M={}
local LIMIT=512
local MAX_BYTES=1048576
local function obj(v)return type(v)=='table' and v or {} end
local function stamp(v,now)return type(v)=='number' and v>0 and v<=now and v or nil end
local function mac(v)return type(v)=='string' and v:match('^%x%x:%x%x:%x%x:%x%x:%x%x:%x%x$') and v:lower() or nil end
local function nodes(s)local m={};for _,n in ipairs(obj(s and s.nodes))do if type(n.id)=='string' then m[n.id]=n end end;return m end
local function location(n,map,now,access)
 local i=obj(n.info)
 if n.kind~='client' or not mac(i.mac) or i.pve_vm or i.pve_ambiguous or i.manual_parent then return end
 if n.link=='remembered' then
  local at=stamp(i.last_attachment_at,now)
  if at and type(n.parent)=='string' then return i.last_attachment_medium or 'unknown',i.last_attachment_kind or 'learned',at end
 else
  return access.locationEvidence(n,map,now)
 end
end
local function ancestor(n)
 local i=obj(n.info)
 return {id=n.id,parent=n.parent,kind=n.kind,label=n.label,link='remembered',state='history_only',
  info={historic_branch=true,mac=i.mac,role=i.role,shared_downstream=i.shared_downstream,medium_ap_pending=i.medium_ap_pending,medium_group=i.medium_group}}
end
local function entry(n,map,medium,kind,at)
 if not map[n.parent] then return nil end
 local chain,seen={}, {[n.id]=true}
 local p=map[n.parent]
 while p do
  if seen[p.id] or #chain>=24 then return nil end
  seen[p.id]=true;chain[#chain+1]=ancestor(p)
  if not p.parent then break end
  p=map[p.parent]
  if not p then return nil end
 end
 local i=obj(n.info)
 local c={id=n.id,kind='client',parent=n.parent,label=n.label,link='remembered',state='history_only',
  info={mac=mac(i.mac),addresses=i.addresses,last_attachment_at=at,last_attachment_medium=medium,last_attachment_kind=kind,
   last_attachment_sources=i.last_attachment_sources or i.medium_sources or i.sources,
   last_attachment_vlan_parent=i.last_attachment_vlan_parent or i.logical_vlan_parent,
   last_attachment_port=i.last_attachment_port or i.switch_port,last_attachment_vlan=i.last_attachment_vlan or i.vlan,
   last_attachment_terminal_port_id=i.last_attachment_terminal_port_id or i.confirmed_terminal_port_id,
   static_binding=i.static_binding}}
 return {at=at,client=c,ancestors=chain}
end
function M.empty()return {version=1,saved_at=0,records={}} end
function M.merge(ledger,snapshot,access)
 local now=snapshot.sampled_at
 if type(now)~='number' then return ledger,false end
 local records=obj(ledger.records)
 local map=nodes(snapshot)
 local count=0;for _ in pairs(records)do count=count+1 end
 local changed=false
 for _,n in ipairs(obj(snapshot.nodes))do
  local i=obj(n.info);local m=mac(i.mac)
  if n.kind=='client' and m and not i.pve_vm and not i.pve_ambiguous and not i.manual_parent then
   local old=records[m]
   local medium,kind,at=location(n,map,now,access)
   local engineAt=stamp(i.engine_medium_at,now)
   local oldMedium=old and old.client and old.client.info.last_attachment_medium
   -- Explicit new wired evidence invalidates an incompatible wireless path.
   -- Keep a tombstone until a new actual location arrives; never resurrect it.
   if oldMedium=='wireless' and i.engine_medium=='wired' and engineAt and engineAt>=(old.at or 0)
     and (not at or medium=='wireless' or at<engineAt) then
    records[m]={at=engineAt,invalidated=true};old=records[m];changed=true
   end
   if at and stamp(at,now) and (not old or at>(old.at or 0) or at==old.at and not old.invalidated)
      and (old or count<LIMIT) then
    local e=entry(n,map,medium,kind,at)
    if e then
     local p=old and old.client
     if not old then count=count+1 end
     if not p or p.parent~=e.client.parent or p.info.last_attachment_medium~=medium or p.info.last_attachment_kind~=kind then changed=true end
     records[m]=e
    end
   end
  end
 end
 return {version=1,saved_at=ledger.saved_at or 0,records=records},changed
end
function M.previous(live,ledger,now,access)
 local prior=obj(live);local map=nodes(prior)
 local out={sampled_at=prior.sampled_at or now,partial=prior.partial,capabilities=prior.capabilities,nodes={}}
 local byMac={}
 for _,n in ipairs(obj(prior.nodes))do
  if n.kind=='client' and mac(obj(n.info).mac) then byMac[mac(n.info.mac)]=n end
 end
 local replacement,add={},{}
 for m,e in pairs(obj(ledger.records))do
  if mac(m) and type(e)=='table' and stamp(e.at,now) then
   local n=byMac[m];local oldMedium,_,oldAt
   if n then oldMedium,_,oldAt=location(n,map,prior.sampled_at or now,access) end
   if e.invalidated then
    if n and oldMedium=='wireless' and (not oldAt or oldAt<=e.at) then replacement[n.id]=false end
   elseif type(e.client)=='table' and e.client.kind=='client' and mac(obj(e.client.info).mac)==m
      and not (n and (obj(n.info).manual_parent or obj(n.info).pve_vm or obj(n.info).pve_ambiguous))
      and (not oldAt or e.at>oldAt) then
    if n then replacement[n.id]=e.client else add[#add+1]=e.client end
    for _,p in ipairs(obj(e.ancestors))do
     if type(p.id)=='string' and not map[p.id] and p.kind~='client' then map[p.id]=p;add[#add+1]=p end
    end
    out.partial=true
   end
  end
 end
 for _,n in ipairs(obj(prior.nodes))do
  local r=replacement[n.id]
  if r~=false then out.nodes[#out.nodes+1]=r or n end
 end
 for _,n in ipairs(add)do out.nodes[#out.nodes+1]=n end
 return out
end
function M.load(path,json)
 local f=io.open(path,'rb');if not f then return M.empty() end
 local raw=f:read(MAX_BYTES+1) or '';f:close()
 if #raw>MAX_BYTES then return M.empty() end
 local ok,d=pcall(json.parse,raw)
 if not ok or type(d)~='table' or d.version~=1 or type(d.records)~='table' then return M.empty() end
 local count=0;for _ in pairs(d.records)do count=count+1 end
 if count>LIMIT then return M.empty() end
 return d
end
function M.save(path,json,ledger,snapshot,access,dirty)
 local next,changed=M.merge(ledger,snapshot,access)
 -- Only path/medium changes or a six-hour checkpoint touch persistent storage.
 -- The existing collector lock serializes writers and the shell umask is 077.
 local now=snapshot.sampled_at
 if not dirty and not changed and now-(tonumber(ledger.saved_at)or 0)<21600 then return true end
 next.saved_at=now
 local ok,raw=pcall(json.stringify,next)
 if not ok or type(raw)~='string' or #raw>MAX_BYTES then return false end
 local tmp=path..'.tmp'
 local f=io.open(tmp,'wb');if not f then return false end
 local written=f:write(raw);local closed=f:close()
 if not written or not closed or not os.rename(tmp,path) then os.remove(tmp);return false end
 return true
end
return M
