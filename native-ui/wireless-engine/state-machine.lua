local M={}
local function fresh(at,now,ttl)return type(at)=='number' and at<=now and now-at<=ttl end
function M.resolve(slots,activity,now)
 local devices={}
 local function device(m)local d=devices[m];if not d then d={mac=m,online='unknown',medium='unknown',parents={},history={}};devices[m]=d end;return d end
 local function hist(d,r)
  if r.medium=='wireless' and r.ap and (not d.last or r.at>d.last.at) then d.last=r end
 end
 for _,s in pairs(slots)do
  local p=s.policy
  for _,r in pairs(s.history or {})do hist(device(r.mac),r)end
  for _,r in ipairs(s.snapshot and s.snapshot.rows or {})do
   local d=device(r.mac);hist(d,r)
   if fresh(r.at,now,p.fresh) and (s.failures or 0)==0 then
    if r.medium=='wireless' then
     if not d.current or r.at>d.current.at then d.current=r;d.parents={} end
     if r.at==d.current.at then
      if r.ap then d.parents[r.ap]=true end
      if r.ap==d.current.ap and r.bssid and d.current.bssid and r.bssid~=d.current.bssid then d.radio_conflict=true end
     end
    end
   elseif fresh(r.at,now,p.grace) then d.grace=true end
  end
 end
 for m,a in pairs(activity or {})do
  local d=device(m)
  if type(a)=='table' and fresh(a.at,now,90) and (a.kind=='neighbor_reachable' or a.kind=='traffic') then d.activity=true end
 end
 for _,d in pairs(devices)do
  if d.current then
   d.medium='wireless';d.online='online';d.association='current'
   local count=0;for p in pairs(d.parents)do d.ap=p;count=count+1 end
   if count~=1 then d.ap=nil;d.association='parent_unresolved' end
   if d.radio_conflict then d.radio=nil;d.bssid=nil else d.radio=d.current.radio;d.bssid=d.current.bssid end
   d.ssid=d.current.ssid
  else
   d.online=d.activity and 'online' or d.grace and 'stale' or 'unknown'
   d.association=d.last and 'historical' or 'unknown'
   if d.last then d.last_ap=d.last.ap;d.last_at=d.last.at end
  end
  d.parents=nil;d.history=nil;d.current=nil;d.grace=nil;d.activity=nil
 end
 return devices
end
return M
