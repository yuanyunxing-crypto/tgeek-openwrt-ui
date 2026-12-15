return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={}
 function M.parse(page,at)
  page=C.obj(page);local result=C.obj(page.result);local rows=result.data;local out=C.base(at,'TP-Link Omada Open API clients');out.aps={};local aps_seen={}
  if page.errorCode~=0 or type(rows)~='table'then return out end
  out.valid=true
  for _,entry in ipairs(rows)do
   local c=C.obj(entry);local medium=C.bool(c.wireless)
   if medium==nil then if c.connectType==0 then medium=true elseif c.connectType==1 or c.connectType==2 then medium=false end end
   local active=C.bool(c.active);local m=C.mac(c.mac)
   if m and active~=false and medium~=nil then
    local ap=medium and C.mac(c.apMac)or nil
    if ap and not aps_seen[ap]then out.aps[#out.aps+1]={id=ap,mac=ap,online=true,discovered=true,source=out.source};aps_seen[ap]=true end
    out.clients[#out.clients+1]=C.row(m,medium,ap,c.ip,c.name,out.source,{ssid=c.ssid,bssid=c.bssid,radio=c.band})
   end
  end
  out.authoritative=page.authoritative==true;out.partial=page.truncated==true
  return out
 end
 return M
end
