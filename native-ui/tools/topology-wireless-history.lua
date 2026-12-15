-- Bounded, display-only wireless history shared by all AP adapters.
local M={}
local TTL=86400
local function list(v)return type(v)=='table' and v or {} end
local function mac(v)
 if type(v)~='string' or not v:match('^%x%x:%x%x:%x%x:%x%x:%x%x:%x%x$') then return nil end
 v=v:lower()
 if v=='00:00:00:00:00:00' or tonumber(v:sub(1,2),16)%2==1 then return nil end
 return v
end
local function apmac(n)
 local i=n.info or {}
 return mac(i.ap_management_mac or i.mac)
end
local function fresh(at,now,limit)
 return type(at)=='number' and at>0 and at<=now and now-at<=limit
end
local function indexes(out)
 local ids,clients,aps={},{},{}
 for _,n in ipairs(list(out.nodes))do
  ids[n.id]=n
  local m=n.kind=='wifi' and apmac(n) or n.kind=='client' and mac((n.info or {}).mac)
  if m then
   local dst=n.kind=='wifi' and aps or clients
   if dst[m]~=nil then dst[m]=false else dst[m]=n end
  end
 end
 return ids,clients,aps
end
local function excluded(n)
 local i=n.info or {}
 return i.manual_parent or i.pve_vm or i.pve_ambiguous or i.medium_conflict or i.ap_parent_conflict
end
local function currentWireless(n,now)
 local i=n.info or {}
 return n.link=='wireless' and i.connection_medium=='wireless' and fresh(i.association_at or i.medium_at,now,90)
end
function M.recover(out,history)
 if type(history)~='table' or history.version~=1 or not fresh(history.saved_at,out.sampled_at,TTL) then return out end
 local ids,clients,aps=indexes(out)
 for _,r in ipairs(list(history.rows))do
  if type(r)=='table' and fresh(r.at,out.sampled_at,TTL) then
   local n,ap=clients[mac(r.mac) or ''],aps[mac(r.ap_mac) or '']
   if n and ap and ap.id==r.ap_id and not excluded(n) then
    local i=n.info or {};local ai=ap.info or {}
    local port=ai.ap_uplink_port or ai.last_ap_uplink_port or ap.parent
    local mapped=ids[i.switch_port];local apPort=ids[port]
    local conflict=i.confirmed_terminal_port==true or (mapped and mapped.kind=='switch_port' and apPort and apPort.kind=='switch_port' and mapped.id~=apPort.id)
    if not conflict and not currentWireless(n,out.sampled_at) and i.connection_medium~='wired'
      and not i.ap_association and not i.medium_ap_pending
      and not (type(i.last_attachment_at)=='number' and i.last_attachment_at>=r.at) then
     n.parent=ap.id;n.link='remembered'
     i.last_attachment_at=r.at;i.last_attachment_medium='wireless';i.last_attachment_kind='wireless'
     i.last_attachment_sources={'持久化的上次有效无线关联'}
     i.attachment_pending=nil;i.wireless_last_confirmed_at=r.at
     n.evidence='重启恢复：上次有效 Wi-Fi 关联；本轮无线接入尚未确认，在线状态依据独立活动证据'
    end
   end
  end
 end
 return out
end
function M.capture(out,old)
 local now=out.sampled_at
 local ids,clients,aps=indexes(out)
 local rows={}
 if type(old)=='table' and old.version==1 and fresh(old.saved_at,now,TTL) then
  for _,r in ipairs(list(old.rows))do
   if type(r)=='table' and mac(r.mac) and mac(r.ap_mac) and type(r.ap_id)=='string' and fresh(r.at,now,TTL) then rows[r.mac]=r end
  end
 end
 for m,n in pairs(clients)do if n then
  local i=n.info or {};local ap=ids[n.parent];local a=ap and ap.kind=='wifi' and apmac(ap)
  if excluded(n) or i.connection_medium=='wired' or i.confirmed_terminal_port==true then rows[m]=nil
  elseif currentWireless(n,now) and a and aps[a]==ap and i.ap_association==true then
   rows[m]={mac=m,ap_mac=a,ap_id=ap.id,at=i.association_at or i.medium_at}
  elseif i.ap_parent_conflict then rows[m]=nil end
 end end
 local result={version=1,saved_at=now,rows={}}
 for _,r in pairs(rows)do result.rows[#result.rows+1]=r end
 table.sort(result.rows,function(a,b)if a.at==b.at then return a.mac<b.mac end return a.at>b.at end)
 while #result.rows>96 do table.remove(result.rows)end
 return result
end
function M.shouldSave(old,new)
 if type(old)~='table' or old.version~=1 or type(old.saved_at)~='number' or old.saved_at>new.saved_at then return #new.rows>0 end
 local age=new.saved_at-old.saved_at
 if age<300 then return false end
 local function keys(v)
  local a={};for _,r in ipairs(list(v.rows))do a[#a+1]=r.mac..'|'..r.ap_mac..'|'..r.ap_id end
  table.sort(a);return table.concat(a,';')
 end
 if keys(old)~=keys(new) then return true end
 return #new.rows>0 and age>=3600
end
return M
