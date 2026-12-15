return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={}
 function M.parse(devices,backhaul,at,address)
  devices=C.obj(devices);backhaul=C.obj(backhaul);local out=C.base(at,'Linksys JNAP GetDevices3')
  local list=C.obj(devices.output).devices
  if devices.result~='OK'or type(list)~='table'then return out end
  out.valid=true;out.partial=devices.truncated==true
  local node_ids={}
  for _,d in ipairs(list)do if type(d)=='table'and type(d.nodeType)=='string'and type(d.deviceID)=='string'and #d.deviceID<=80 then node_ids[d.deviceID]=true end end
  for _,d in ipairs(list)do if type(d)=='table'and not d.nodeType then
   local types,conflicts={},{}
   for _,i in ipairs(C.obj(d.knownInterfaces))do local m=C.mac(i.macAddress or i.mac);local medium=C.medium(i.interfaceType or i.medium)
    if m then if conflicts[m]or(types[m]and medium and types[m]~=medium)then conflicts[m]=true elseif medium then types[m]=medium end end
   end
   for _,c in ipairs(C.obj(d.connections))do
    local m=C.mac(c.macAddress or c.mac);local medium=C.medium(c.connectionType or c.interfaceType or c.medium or c.linkType)
    if c.wireless==true then medium='wireless'elseif c.wireless==false and not medium then medium='wired'end
    if m and not conflicts[m]then medium=medium or types[m]end
    if m and medium and not conflicts[m]then
     local parent=type(c.parentDeviceID)=='string'and node_ids[c.parentDeviceID]and c.parentDeviceID or nil
     out.clients[#out.clients+1]=C.row(m,medium=='wireless',parent,c.ipAddress or c.ip,c.friendlyName or d.friendlyName,out.source,{ssid=c.ssid,bssid=c.bssid,radio=c.radio or c.band})
    elseif m and conflicts[m]then out.partial=true end
   end
  end end
  out.authoritative=devices.authoritative==true and not out.partial
  return out
 end
 return M
end
