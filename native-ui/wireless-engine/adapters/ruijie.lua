return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={}
 function M.cli(body,at)
  local out=C.base(at,'Ruijie show ac-config client');out.aps={};local aps_seen={}
  if type(body)~='string'or #body>131072 then return out end
  local header=false
  for line in body:gmatch('[^\r\n]+')do
   local low=line:lower():gsub('%s+',' ')
   if low:find('sta mac',1,true)and low:find('wlan',1,true)then header=true;out.valid=true
   elseif header then
    local first,rest=line:match('^%s*(%S+)%s+(.+)$');local m=C.mac(first);local bad=low:find('offline',1,true)or low:find('disassoc',1,true)or low:find('failed',1,true)
    if m and bad then out.disconnects[#out.disconnects+1]={mac=m,at=at,source=out.source}
    elseif m then local token=rest:match('^%S+%s+(%S+)');local ap=token and C.mac(token:match('^([^/]+)'));if ap and not aps_seen[ap]then out.aps[#out.aps+1]={id=ap,mac=ap,online=true,discovered=true,source=out.source};aps_seen[ap]=true end;out.clients[#out.clients+1]=C.row(m,true,ap,nil,nil,out.source)end
   end
  end
  return out
 end
 return M
end
