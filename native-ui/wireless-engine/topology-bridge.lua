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

-- Apply endpoint medium independently of the AP parent proposal.
-- Never derive a switch port from an AP inventory or overwrite infrastructure.
function M.applyMedia(out,projection)
 if type(projection)~='table' or projection.version~=1 or type(projection.sampled_at)~='number' or projection.sampled_at>out.sampled_at or out.sampled_at-projection.sampled_at>120 then return out end
 local map,media={},{}
 for _,n in ipairs(out.nodes or {})do map[n.id]=n end
 for _,r in ipairs(projection.media or {})do
  if type(r.mac)=='string' and (r.medium=='wired' or r.medium=='unknown') and type(r.last_seen)=='number' and r.last_seen<=out.sampled_at and out.sampled_at-r.last_seen<=90 then media[r.mac]=r end
 end
 for _,n in ipairs(out.nodes or {})do
  local i=n.info or {};local r=media[i.mac]
  if n.kind=='client' and r and not i.pve_vm and not i.pve_ambiguous and not i.manual_parent then
   local association=tonumber(i.association_at)or 0
   if not (i.ap_association and association>=r.last_seen) then
    i.engine_medium_at=r.last_seen;i.engine_medium=r.medium
    i.connection_medium=r.medium=='wired' and 'wired' or 'unresolved'
    i.medium_at=r.last_seen;i.medium_sources={r.source or 'TGEEK 接入证据'}
    i.ap_association=nil;i.association_at=nil;i.band=nil
    -- Media evidence alone does not identify a new switch port. Preserve
    -- the remembered LAN path unless explicit wired evidence invalidates
    -- an old wireless association.
    local oldWireless=n.link=='wireless' or n.link=='remembered' and i.last_attachment_medium=='wireless'
    local invalidated=oldWireless and r.medium=='wired' and r.last_seen>=(tonumber(i.last_attachment_at)or 0)
    if invalidated then
     i.last_attachment_medium=nil;i.last_attachment_at=nil;i.last_attachment_sources=nil
     i.last_attachment_kind=nil
    end
    if invalidated then
     local p=map[i.switch_port] or map[i.forwarding_parent] or map[i.subnet_access]
     if not p and type(i.local_port)=='string' then p=map['if:'..i.local_port] end
     if not p then
      local candidates={}
      for _,dev in ipairs(i.interfaces or {})do local v=map['if:'..dev];if v and v.info.role=='access' then candidates[v.id]=v end end
      local count=0;for _,v in pairs(candidates)do count=count+1;p=v end;if count~=1 then p=nil end
     end
     n.parent=p and p.id or (map.router and map.router.info.openwrt_node)or 'router'
     n.link='reachability'
    end
    if r.medium=='wired' then
     i.attachment_pending=n.link~='remembered' and not (map[i.switch_port] and map[i.switch_port].kind=='switch_port')
     n.evidence='AP 当前有线清单；交换机端口独立定位'
    else i.attachment_pending=true;n.evidence='当前接入证据冲突；不恢复旧无线归属' end
   end
  end
 end
 return out
end
return M
