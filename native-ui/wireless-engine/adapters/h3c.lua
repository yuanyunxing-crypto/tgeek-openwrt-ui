return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={};local BASE='1.3.6.1.4.1.25506.2.75.3.1.1.1.5.'
 function M.snmp(body,at,transport)
  local out=C.base(at,'H3C SNMP station MAC table')
  if type(body)~='string'or #body>131072 or type(transport)~='table'or transport.ok~=true then return out end
  out.valid=true;local seen={}
  for line in body:gmatch('[^\r\n]+')do
   local oid=line:match('^%.?([%d.]+)%s*=')
   if oid and oid:sub(1,#BASE)==BASE then
    local bytes={};for n in oid:sub(#BASE+1):gmatch('%d+')do local v=tonumber(n);if not v or v>255 then bytes={};break end;bytes[#bytes+1]=string.format('%02x',v)end
    local m=#bytes==6 and C.mac(table.concat(bytes,':'))
    if m and not seen[m]then seen[m]=true;out.clients[#out.clients+1]=C.row(m,true,nil,nil,nil,out.source)end
   end
  end
  out.authoritative=transport.authoritative==true;return out
 end
 function M.cli(body,at)
  local out=C.base(at,'H3C display wlan client')
  if type(body)~='string'or #body>131072 then return out end
  local header
  for line in body:gmatch('[^\r\n]+')do
   local low=line:lower():gsub('%s+',' ')
   if low:find('mac',1,true)and low:find('state',1,true)then header='state';out.valid=true
   elseif low:find('mac address username ap name rid ip address',1,true)then header='brief';out.valid=true
   elseif header then
    local first,rest=line:match('^%s*(%S+)%s+(.+)');local m=C.mac(first)
    local bad=low:find('offline',1,true)or low:find('disassoc',1,true)or low:find('failed',1,true)
    if m and bad then out.disconnects[#out.disconnects+1]={mac=m,at=at,source=out.source}
    elseif m and header=='brief'then
     local ap,ip=rest:match('^%S+%s+(%S+)%s+%d+%s+(%S+)%s+')
     if ap and C.ip(ip)then out.clients[#out.clients+1]=C.row(m,true,nil,ip,nil,out.source)end
    elseif m and header=='state'and(low:match('%f[%a]running%f[%A]')or low:match('%f[%a]online%f[%A]')or low:match('%f[%a]run%f[%A]'))then
     out.clients[#out.clients+1]=C.row(m,true,nil,nil,nil,out.source)
    end
   end
  end
  return out
 end
 return M
end
