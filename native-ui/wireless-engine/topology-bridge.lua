local M={}
function M.snapshot(projection,now)
 if type(projection)~='table'or projection.version~=1 or type(projection.sampled_at)~='number'then return nil end
 now=tonumber(now)or os.time()
 if projection.sampled_at>now or now-projection.sampled_at>120 then return nil end
 local out={at=projection.sampled_at,valid=false,partial=true,nodes={},clients={},source='TGEEK V1.3.0 unified wireless engine',controller_address=projection.controller_address,controller_online=projection.controller_online==true}
 for _,d in pairs(projection.diagnostics or {})do if type(d.last_success)=='number'and d.last_success<=now and now-d.last_success<=120 then out.valid=true;break end end
 for _,a in ipairs(projection.aps or {})do
  if type(a.id)=='string'and #a.id<=96 then
   out.nodes[#out.nodes+1]={id=a.id,mac=a.mac,macs=a.macs,addresses=a.addresses,name=a.name,online=a.online==true and a.status~='stale'and a.status~='historical',discovered=a.discovered==true or a.online==true,controller=a.controller==true and a.status~='stale'and a.status~='historical',controller_protocol=a.controller_protocol,hint_online=a.hint_online==true and a.status~='stale'and a.status~='historical',backhaul_current=a.backhaul_current==true and a.status~='stale'and a.status~='historical',backhaul_evidence=a.backhaul_evidence,status=a.status,parent=a.parent,wireless=a.backhaul_wireless==true,source=a.source or out.source}
  end
 end
 for _,c in ipairs(projection.clients or {})do
  if c.online=='online'and c.association=='current'and type(c.mac)=='string'then
   out.clients[#out.clients+1]={mac=c.mac,parent=c.parent,wireless=true,address=c.ip,name=c.name,band=c.radio,source=c.source or out.source}
   out.valid=true
  end
 end
 -- Stale and historical associations intentionally stay out of clients:
 -- the legacy topology merge treats every client row as current evidence.
 out.truncated=false
 if not out.valid then return nil end
 return out
end
return M
