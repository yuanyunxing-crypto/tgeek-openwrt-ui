local M={}
local function key(r)return r.mac..'|'..r.medium..'|'..(r.ap or '')..'|'..(r.bssid or '')end
local function move_history(slot,r)
 slot.history=slot.history or {};local k=key(r)
 if not slot.history[k] or slot.history[k].at<r.at then slot.history[k]=r end
end
function M.accept(slot,snapshot)
 if snapshot.status=='unavailable' then return false end
 if slot.snapshot and snapshot.at<slot.snapshot.at then return false end
 slot.current=slot.current or {};slot.disconnects=slot.disconnects or {};slot.history=slot.history or {};slot.aps=slot.aps or {}
 local seen={}
 for _,r in ipairs(snapshot.rows or {})do
  local k=key(r);seen[k]=true;local old=slot.current[k]
  if not old or r.at>=old.at then
   slot.current[k]=r
   local disconnected=slot.disconnects[r.mac]
   if disconnected and r.at>disconnected.at then slot.disconnects[r.mac]=nil end
  end
 end
 local seen_aps={}
 for _,a in ipairs(snapshot.aps or {})do
  seen_aps[a.id]=true
  local old=slot.aps[a.id]
  if not old or snapshot.at>=old.at then slot.aps[a.id]=a end
 end
 if snapshot.aps_authoritative then
  for id,a in pairs(slot.aps)do if a.target==snapshot.target and not seen_aps[id]and a.at<snapshot.at then slot.aps[id]=nil end end
 end
 -- Only explicitly complete inventories may prune; partial or empty responses
 -- preserve prior associations with their original observation timestamps.
 if snapshot.authoritative then
  for k,r in pairs(slot.current)do
   if r.target==snapshot.target and not seen[k] and r.at<snapshot.at then
    move_history(slot,r);slot.current[k]=nil
   end
  end
 end
 for _,d in ipairs(snapshot.disconnects or {})do
  local old=slot.disconnects[d.mac]
  if not old or d.at>=old.at then slot.disconnects[d.mac]=d end
 end
 slot.snapshot={target=snapshot.target,status=snapshot.status,authoritative=snapshot.authoritative==true,controller_address=snapshot.controller_address,at=snapshot.at,source=snapshot.source}
 return true
end
function M.prune(slot,now,ttl)
 slot.current=slot.current or {};slot.history=slot.history or {};slot.aps=slot.aps or {};slot.disconnects=slot.disconnects or {}
 for k,r in pairs(slot.current)do if r.at>now or now-r.at>ttl then local hk=r.mac..'|'..(r.ap or '');local old=slot.history[hk];if not old or old.at<r.at then slot.history[hk]=r end;slot.current[k]=nil end end
 for k,a in pairs(slot.aps)do if a.at>now or now-a.at>ttl then slot.aps[k]=nil end end
 for k,d in pairs(slot.disconnects)do if d.at>now or now-d.at>ttl then slot.disconnects[k]=nil end end
 local function trim(map,limit)
  local rows={};for k,v in pairs(map)do rows[#rows+1]={key=k,at=tonumber(v.at)or 0}end
  table.sort(rows,function(a,b)if a.at==b.at then return a.key<b.key end return a.at>b.at end)
  for i=limit+1,#rows do map[rows[i].key]=nil end
 end
 trim(slot.current,192);trim(slot.history,192);trim(slot.aps,32);trim(slot.disconnects,192)
 local kept={}
 for k,r in pairs(slot.history or {})do if r.at<=now and now-r.at<=ttl then kept[#kept+1]={k=k,r=r}end end
 table.sort(kept,function(a,b)if a.r.at==b.r.at then return a.k<b.k end return a.r.at>b.r.at end)
 slot.history={};for i=1,math.min(192,#kept)do slot.history[kept[i].k]=kept[i].r end
end
return M
