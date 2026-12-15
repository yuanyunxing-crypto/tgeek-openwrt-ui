return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={}
 function M.parse(nodes,clients,at)
  clients=C.obj(clients);local out=C.base(at,'ASUS AiMesh get_allclientlist station table')
  if type(clients.get_allclientlist)~='table'then return out end
  out.valid=true
  for parent,radios in pairs(clients.get_allclientlist)do
   local ap=C.mac(parent)
   for band,stations in pairs(C.obj(radios))do
    for key,value in pairs(C.obj(stations))do
     local c=C.obj(value);local m=C.mac(c.mac or key);local online=C.bool(c.isOnline)
     if online==nil then online=C.bool(c.online)end
     if m and online==false then out.disconnects[#out.disconnects+1]={mac=m,at=at,source=out.source}
     elseif m and online~=false then out.clients[#out.clients+1]=C.row(m,true,ap,c.ip,c.name or c.nickName,out.source,{radio=band,ssid=c.ssid,bssid=c.bssid})end
    end
   end
  end
  out.authoritative=clients.authoritative==true
  return out
 end
 return M
end
