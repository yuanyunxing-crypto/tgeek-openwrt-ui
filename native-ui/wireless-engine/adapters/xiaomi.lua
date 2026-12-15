return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={}
 function M.parse(devices,info,at,status,address)
  devices=C.obj(devices);local out=C.base(at,'Xiaomi MiWiFi devicelist');out.aps={}
  if devices.code~=0 or type(devices.list)~='table'then return out end
  out.valid=true
  local root=C.mac(devices.mac)or C.mac(C.obj(status).hardware and C.obj(C.obj(status).hardware).mac)
  if C.ip(address)then out.aps[#out.aps+1]={id=root or ('xiaomi-controller:'..address),mac=root,addresses={address},name='小米控制器',online=true,discovered=true,controller=true,controller_protocol='xiaomi',source=out.source}end
  for _,d in ipairs(devices.list)do
   d=C.obj(d);local m=C.mac(d.mac);local online=C.bool(d.online);local isap=d.isap==1 or d.isap=='1'
   if m and isap and online==true then
    local addresses={};for _,entry in ipairs(C.obj(d.ip))do entry=C.obj(entry);if C.ip(entry.ip)then addresses[#addresses+1]=entry.ip end end
    out.aps[#out.aps+1]={id=m,mac=m,addresses=addresses,name=C.text(d.name or d.oname),online=true,discovered=true,backhaul_current=true,parent=root,source=out.source}
   elseif m and not isap and online==false then out.disconnects[#out.disconnects+1]={mac=m,at=at,source=out.source}
   elseif m and not isap and online==true then
    local medium=tonumber(d.type)
    if medium==0 or medium==1 or medium==2 or medium==3 then
     local ap=C.mac(d.apmac or d.ap_mac or d.parentMac or d.nodeMac);local address
     for _,entry in ipairs(C.obj(d.ip))do entry=C.obj(entry);if C.bool(entry.active)==true and C.ip(entry.ip)then address=entry.ip;break end end
     if not address then for _,entry in ipairs(C.obj(d.ip))do entry=C.obj(entry);if C.ip(entry.ip)then address=entry.ip;break end end end
     if not ap and #out.aps==1 then ap=root end
     out.clients[#out.clients+1]=C.row(m,medium~=0,ap,address,d.name or d.oname,out.source,{ssid=d.ssid,bssid=d.bssid,radio=d.band})
    end
   end
  end
  out.authoritative=devices.authoritative==true
  return out
 end
 return M
end
