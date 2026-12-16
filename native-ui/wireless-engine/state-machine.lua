local M={}
local function fresh(at,now,ttl)return type(at)=='number' and at<=now and now-at<=ttl end
local function newer(a,b)return not b or a.at>b.at end
function M.resolve(slots,activity,now)
 local devices={};local access_points={}
 local function get(mac)local d=devices[mac];if not d then d={mac=mac,candidates={},history=nil,disconnect=nil,activity=false};devices[mac]=d end;return d end
 local function add_history(d,r)if newer(r,d.history)then d.history=r end end
 for _,s in pairs(slots)do
  local p=s.policy
  for _,r in pairs(s.history or {})do local d=get(r.mac);if (s.failures or 0)>0 then d.failed=true end;add_history(d,r)end
  for _,r in pairs(s.current or {})do
   local d=get(r.mac);if (s.failures or 0)>0 then d.failed=true end;add_history(d,r)
   local dis=s.disconnects and s.disconnects[r.mac]
   if dis and dis.at>=r.at and (not d.disconnect or dis.at>d.disconnect.at)then d.disconnect=dis end
   if fresh(r.at,now,p.grace) and (not dis or dis.at<r.at)then d.candidates[#d.candidates+1]={row=r,age=now-r.at,fresh=fresh(r.at,now,p.fresh),target=s.target.id}end
  end
  for mac,dis in pairs(s.disconnects or {})do local d=get(mac);if not d.disconnect or dis.at>d.disconnect.at then d.disconnect={at=dis.at,target=s.target.id,source=dis.source}end end
 end
 for _,s in pairs(slots)do
  for id,a in pairs(s.aps or {})do
   local old=access_points[id]
   if not old or a.at>=old.at then
    local copy={};for k,v in pairs(a)do copy[k]=v end
    copy.status=fresh(a.at,now,s.policy.fresh)and 'fresh'or fresh(a.at,now,s.policy.grace)and 'stale'or 'historical'
    copy.online=a.online==true and copy.status=='fresh'
    copy.hint_online=a.hint_online==true and copy.status=='fresh'
    copy.backhaul_current=a.backhaul_current==true and copy.status=='fresh'
    copy.discovered=true
    access_points[id]=copy
   end
  end
 end
 for mac,a in pairs(activity or {})do
  local d=get(mac)
  if type(a)=='table' and fresh(a.at,now,90) and (a.kind=='neighbor_reachable' or a.kind=='traffic')then d.activity=true end
 end
 local infrastructure={}
 for _,a in pairs(access_points)do
  if a.mac then infrastructure[a.mac]=true end
  for _,m in ipairs(a.macs or {})do infrastructure[m]=true end
 end
 for mac in pairs(infrastructure)do devices[mac]=nil end
 for _,d in pairs(devices)do
  table.sort(d.candidates,function(a,b)
   if a.row.at~=b.row.at then return a.row.at>b.row.at end
   if a.row.medium~=b.row.medium then return a.row.medium=='wireless' end
   if (a.row.ap or '')~=(b.row.ap or '')then return (a.row.ap or '')<(b.row.ap or '')end
   return (a.row.bssid or '')<(b.row.bssid or '')
  end)
  local latest=d.candidates[1]
  if latest and d.disconnect and d.disconnect.at>latest.row.at then latest=nil end
  if latest then
   local ap_set,radio_set,bssid_set={},{},{}
   for _,c in ipairs(d.candidates)do if c.row.at==latest.row.at and c.row.medium==latest.row.medium then
    if c.row.ap then ap_set[c.row.ap]=true end;if c.row.radio then radio_set[c.row.radio]=true end;if c.row.bssid then bssid_set[c.row.bssid]=true end
   end end
   local ap,count=nil,0;for v in pairs(ap_set)do ap=v;count=count+1 end
   local radio,rc=nil,0;for v in pairs(radio_set)do radio=v;rc=rc+1 end
   local bssid,bc=nil,0;for v in pairs(bssid_set)do bssid=v;bc=bc+1 end
   local conflict=false
   for _,c in ipairs(d.candidates)do if c.row.at==latest.row.at and c.row.medium~=latest.row.medium then conflict=true end end
   d.medium=conflict and 'unknown' or latest.row.medium;d.ap=not conflict and d.medium=='wireless' and count==1 and ap or nil
   d.parent_state=d.medium=='wireless' and (count==1 and 'resolved' or 'unresolved') or 'not_applicable'
   d.ssid=latest.row.ssid;d.radio=rc==1 and radio or nil;d.bssid=bc==1 and bssid or nil
   d.ip=latest.row.ip;d.name=latest.row.name;d.source=latest.row.source;d.last_seen=latest.row.at
   d.association=latest.fresh and 'current' or 'stale';d.online=latest.fresh and 'online' or 'stale'
   if conflict then d.reason='同一采样时间存在有线与无线证据冲突，接入待辨'
   elseif d.medium=='wireless' and count>1 then d.reason='同一采样时间存在多个 AP 父级，保留无线判断但不指定 AP'
   elseif not latest.fresh then d.reason='最近一次接入证据已过新鲜期；保留关系但不宣称实时在线' end
  elseif d.disconnect and (not d.history or d.disconnect.at>=d.history.at)then
   d.online='offline';d.association='disconnected';d.reason='AP 明确报告设备断开'
   d.last_seen=d.history and d.history.at or nil;d.medium=d.history and d.history.medium or 'unknown';d.last_ap=d.history and d.history.ap or nil
  else
   d.medium=d.history and d.history.medium or 'unknown';d.association=d.history and 'historical' or 'unknown'
   d.last_seen=d.history and d.history.at or nil;d.last_ap=d.history and d.history.ap or nil
   d.online=d.activity and 'online' or d.failed and 'pending' or 'unknown'
   if d.activity then d.reason='近期网络活动仅证明设备可达，不据此推断 Wi-Fi 或 AP 归属'
   elseif d.history then d.reason='仅有历史接入关系，没有足够的当前在线证据' end
  end
  d.candidates=nil;d.history=nil;d.disconnect=nil;d.activity=nil;d.failed=nil
 end
 return devices,access_points
end
return M
