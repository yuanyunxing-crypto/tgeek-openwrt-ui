return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={}
 function M.parse(nodes,clients,at,address)
  clients=C.obj(clients);local out=C.base(at,'ASUS AiMesh get_allclientlist station table');out.aps={};out.controller_address=address
  if type(clients.get_allclientlist)~='table'then return out end
  out.valid=true
  if C.ip(address)then out.aps[#out.aps+1]={id='asus-controller:'..address,addresses={address},name='ASUS 控制器',online=true,discovered=true,controller=true,source=out.source}end
  for _,d in ipairs(C.obj(C.obj(nodes).get_cfg_clientlist))do
   local m=C.mac(d.mac);if m and C.bool(d.online)==true then out.aps[#out.aps+1]={id=m,mac=m,addresses=C.ip(d.ip)and {d.ip}or {},name=C.text(d.alias),online=false,hint_online=true,source=out.source}end
  end
  for parent,radios in pairs(clients.get_allclientlist)do
   local ap=C.mac(parent)
   for band,stations in pairs(C.obj(radios))do
    for key,value in pairs(C.obj(stations))do
     local c=C.obj(value);local m=C.mac(c.mac or key);local online=C.bool(c.isOnline)
     if online==nil then online=C.bool(c.online)end
     if m and online==false then out.disconnects[#out.disconnects+1]={mac=m,at=at,source=out.source}
     elseif m and online~=false then
      if ap then local found=false;for _,known in ipairs(out.aps)do if known.id==ap then found=true end end;if not found then out.aps[#out.aps+1]={id=ap,mac=ap,online=true,discovered=true,source=out.source}end end
      out.clients[#out.clients+1]=C.row(m,true,ap,c.ip,c.name or c.nickName,out.source,{radio=band,ssid=c.ssid,bssid=c.bssid})end
    end
   end
  end
  out.authoritative=clients.authoritative==true
  return out
 end
 return M
end
