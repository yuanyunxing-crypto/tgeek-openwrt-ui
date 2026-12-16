local M={}
function M.build(devices,now,diagnostics,aps)
 local out={version=1,sampled_at=now,clients={},history={},media={},aps={},diagnostics=diagnostics or {}}
 for id,a in pairs(aps or {})do out.aps[#out.aps+1]={id=id,mac=a.mac,macs=a.macs,addresses=a.addresses,name=a.name,parent=a.parent,online=a.online==true,controller=a.controller==true,controller_protocol=a.controller_protocol,hint_online=a.hint_online==true,discovered=a.discovered==true,status=a.status,backhaul_current=a.backhaul_current==true,backhaul_wireless=a.backhaul_wireless==true,backhaul_evidence=a.backhaul_evidence,last_seen=a.at,source=a.source}end
 table.sort(out.aps,function(a,b)return a.id<b.id end)
 out.controller_online=false
 for _,a in ipairs(out.aps)do
  if a.controller and a.status~='stale'and a.status~='historical'and type(a.addresses)=='table'and a.addresses[1]then out.controller_address=out.controller_address or a.addresses[1]end
  if a.controller and a.controller_protocol=='linksys'and a.online and a.status=='fresh'then out.controller_online=true end
 end
 for mac,d in pairs(devices or {})do
  if d.association=='current' and d.online=='online' and (d.medium=='wired' or d.medium=='unknown') then
   out.media[#out.media+1]={mac=mac,medium=d.medium,last_seen=d.last_seen,source=d.source,reason=d.reason}
  end
  if d.medium=='wireless'then
   if d.association=='current'or d.association=='stale'then
    out.clients[#out.clients+1]={mac=mac,wireless=true,parent=d.ap,ap=d.ap,ap_state=d.parent_state,ip=d.ip,name=d.name,ssid=d.ssid,bssid=d.bssid,radio=d.radio,online=d.online,association=d.association,last_seen=d.last_seen,source=d.source,reason=d.reason}
   elseif d.association=='historical'or d.association=='disconnected'then
    out.history[#out.history+1]={mac=mac,wireless=true,last_ap=d.last_ap,online=d.online,association=d.association,last_seen=d.last_seen,reason=d.reason}
   end
  end
 end
 table.sort(out.clients,function(a,b)
  local function rank(x)return x.online=='online'and 3 or x.online=='stale'and 2 or 1 end
  if rank(a)~=rank(b)then return rank(a)>rank(b)end
  if (a.last_seen or 0)~=(b.last_seen or 0)then return (a.last_seen or 0)>(b.last_seen or 0)end
  return a.mac<b.mac
 end)
 table.sort(out.history,function(a,b)if (a.last_seen or 0)~=(b.last_seen or 0)then return (a.last_seen or 0)>(b.last_seen or 0)end return a.mac<b.mac end)
 table.sort(out.media,function(a,b)if a.last_seen~=b.last_seen then return (a.last_seen or 0)>(b.last_seen or 0)end return a.mac<b.mac end)
 while #out.media>192 do table.remove(out.media)end
 while #out.clients>96 do table.remove(out.clients)end
 while #out.history>96 do table.remove(out.history)end
 return out
end
return M
