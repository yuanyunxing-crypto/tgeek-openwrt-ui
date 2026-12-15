local M={}
function M.mac(v)
 if type(v)~='string' then return nil end
 v=v:lower():gsub('[:-]',''):gsub('%.','')
 if #v~=12 or v:find('[^%x]') or v=='000000000000' or tonumber(v:sub(1,2),16)%2==1 then return nil end
 return (v:gsub('(%x%x)','%1:')):sub(1,-2)
end
local function text(v,n)
 return type(v)=='string' and v:gsub('[%z\1-\31\127]',' '):sub(1,n or 96) or nil
end
function M.snapshot(target,raw,now)
 if type(raw)~='table' or raw.valid~=true or type(raw.clients)~='table' or type(raw.at)~='number' or raw.at>now or raw.at<0 then
  return {target=target.id,status='unavailable',rows={}}
 end
 local rows,partial={},raw.partial==true or raw.truncated==true
 for _,c in ipairs(raw.clients) do
  if #rows>=192 then partial=true;break end
  if type(c)=='table' then
   local m=M.mac(c.mac)
   local at=c.observed_at or raw.at
   if m and type(c.wireless)=='boolean' and type(at)=='number' and at>=0 and at<=raw.at then
    rows[#rows+1]={mac=m,medium=c.wireless and 'wireless' or 'wired',ap=text(c.parent),ssid=text(c.ssid),bssid=M.mac(c.bssid),radio=text(c.radio or c.band),ip=text(c.address,45),name=text(c.name),at=at,source=text(c.source or raw.source),target=target.id}
   else partial=true end
  else partial=true end
 end
 -- A structurally valid table is not necessarily an authoritative inventory.
 local complete=raw.authoritative==true and not partial
 return {target=target.id,status=complete and 'complete' or 'partial',at=raw.at,rows=rows,explicit_disconnects={}}
end
return M
