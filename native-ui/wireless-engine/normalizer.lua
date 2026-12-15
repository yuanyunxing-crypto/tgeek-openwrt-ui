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
 local rows,partial,seen={},raw.partial==true or raw.truncated==true,{}
 for _,c in ipairs(raw.clients) do
  if #rows>=192 then partial=true;break end
  if type(c)=='table' then
   local m=M.mac(c.mac);local at=c.observed_at or raw.at
   if m and type(c.wireless)=='boolean' and type(at)=='number' and at>=0 and at<=raw.at then
    local parent=text(c.parent or c.ap,96);local bssid=M.mac(c.bssid)
    local row={mac=m,medium=c.wireless and 'wireless' or 'wired',ap=parent,ssid=text(c.ssid,64),bssid=bssid,radio=text(c.radio or c.band,32),ip=ip(c.address or c.ip),name=text(c.name,96),at=at,source=text(c.source or raw.source,96),target=target.id}
    local key=m..'|'..(parent or '')..'|'..(bssid or '')
    if not seen[key] then rows[#rows+1]=row;seen[key]=#rows
    elseif rows[seen[key]].at<=at then rows[seen[key]]=row end
   else partial=true end
  else partial=true end
 end
 local disconnects={}
 for _,d in ipairs(type(raw.disconnects)=='table' and raw.disconnects or {}) do
  local m=type(d)=='table' and M.mac(d.mac);local at=type(d)=='table' and (d.at or raw.at)
  if m and type(at)=='number' and at>=0 and at<=raw.at and #disconnects<192 then
   disconnects[#disconnects+1]={mac=m,at=at,source=text(d.source or raw.source,96),target=target.id}
  else partial=true end
 end
 local complete=raw.authoritative==true and not partial
 return {target=target.id,status=complete and 'complete' or 'partial',authoritative=complete,at=raw.at,rows=rows,disconnects=disconnects,source=text(raw.source,96)}
end
return M
