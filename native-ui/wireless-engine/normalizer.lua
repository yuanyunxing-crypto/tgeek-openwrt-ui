local M={}
function M.mac(v)
 if type(v)~='string' then return nil end
 v=v:lower():gsub('[:%.%-]','')
 if #v~=12 or v:find('[^%x]') or v=='000000000000' then return nil end
 local first=tonumber(v:sub(1,2),16)
 if not first or first%2==1 then return nil end
 return (v:gsub('(%x%x)','%1:')):sub(1,-2)
end
local function text(v,n)
 if type(v)~='string' then return nil end
 v=v:gsub('[%z\1-\31\127]',' ')
 if #v>(n or 96) then return nil end
 return v
end
local function ip(v)
 if type(v)=='string' and #v<=45 and v:match('^[%x%.:]+$') then return v end
end
function M.snapshot(target,raw,now)
 if type(raw)~='table' or raw.valid~=true or type(raw.clients)~='table' or type(raw.at)~='number' or raw.at>now or raw.at<0 then
  return {target=target.id,status='unavailable',rows={},disconnects={}}
 end
 local rows,aps,partial,seen={}, {},raw.partial==true or raw.truncated==true,{}
 for _,c in ipairs(raw.clients) do
  if #rows>=192 then partial=true;break end
  if type(c)=='table' then
   local m=M.mac(c.mac);local at=c.observed_at or raw.at
   if m and type(c.wireless)=='boolean' and type(at)=='number' and at>=0 and at<=raw.at then
    local parent=text(c.parent or c.ap,96);local bssid=M.mac(c.bssid)
    local row={mac=m,medium=c.wireless and 'wireless' or 'wired',ap=parent,ssid=text(c.ssid,64),bssid=bssid,radio=text(c.radio or c.band,32),ip=ip(c.address or c.ip),name=text(c.name,96),at=at,source=text(c.source or raw.source,96),target=target.id}
    local key=m..'|'..row.medium..'|'..(parent or '')..'|'..(bssid or '')
    if not seen[key] then rows[#rows+1]=row;seen[key]=#rows
    elseif rows[seen[key]].at<=at then rows[seen[key]]=row end
   else partial=true end
  else partial=true end
 end
 local ap_seen={}
 for _,a in ipairs(type(raw.aps)=='table' and raw.aps or {})do
  if #aps>=16 then partial=true;break end
  if type(a)=='table' then
   local id=text(a.id or a.mac,96);local m=M.mac(a.mac);local aliases={}
   for _,v in ipairs(type(a.macs)=='table' and a.macs or {})do local x=M.mac(v);if x then aliases[#aliases+1]=x end end
   if m and not ap_seen[m]then aliases[#aliases+1]=m end
   local addresses={};for _,v in ipairs(type(a.addresses)=='table' and a.addresses or {})do local x=ip(v);if x and #addresses<8 then addresses[#addresses+1]=x end end
   if id and not ap_seen[id]then
    aps[#aps+1]={id=id,mac=m,macs=aliases,addresses=addresses,name=text(a.name,96),parent=text(a.parent,96),online=a.online==true,controller=a.controller==true,controller_protocol=text(a.controller_protocol,24),discovered=a.discovered==true,hint_online=a.hint_online==true,backhaul_current=a.backhaul_current==true,backhaul_wireless=a.backhaul_wireless==true,backhaul_evidence=text(a.backhaul_evidence,128),source=text(a.source or raw.source,96),at=raw.at,target=target.id}
    ap_seen[id]=true;if m then ap_seen[m]=true end
   end
  end
 end
 local disconnects={}
 for _,d in ipairs(type(raw.disconnects)=='table' and raw.disconnects or {}) do
  local m=type(d)=='table' and M.mac(d.mac);local at=type(d)=='table' and (d.at or raw.at)
  if m and type(at)=='number' and at>=0 and at<=raw.at and #disconnects<192 then
   disconnects[#disconnects+1]={mac=m,at=at,source=text(d.source or raw.source,96),target=target.id}
  else partial=true end
 end
 local complete=raw.authoritative==true and not partial
 return {target=target.id,status=complete and 'complete' or 'partial',authoritative=complete,aps=aps,aps_authoritative=raw.aps_authoritative==true,controller_address=text(raw.controller_address or target.address,15),at=raw.at,rows=rows,disconnects=disconnects,source=text(raw.source,96)}
end
return M
