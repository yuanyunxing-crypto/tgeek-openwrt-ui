return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={}
 function M.parse(devices,backhaul,at,address,stations)
  devices=C.obj(devices);backhaul=C.obj(backhaul);local out=C.base(at,'Linksys JNAP GetDevices3');out.aps={};out.controller_online=false;out.controller_address=address;out.diagnostics={}
  local list=C.obj(devices.output).devices
  if devices.result~='OK'or type(list)~='table'then return out end
  out.valid=true;out.partial=devices.truncated==true
  local node_ids={};local node_map={};local controller_id,controller_count=nil,0
  for _,d in ipairs(list)do if type(d)=='table'and type(d.nodeType)=='string'and type(d.deviceID)=='string'and #d.deviceID<=80 then
   node_ids[d.deviceID]=true;local macs,addresses={},{}
   for _,c in ipairs(C.obj(d.connections))do local m=C.mac(c.macAddress);if m then macs[#macs+1]=m end;if C.ip(c.ipAddress)then addresses[#addresses+1]=c.ipAddress end end
   for _,i in ipairs(C.obj(d.knownInterfaces))do local m=C.mac(i.macAddress);if m then macs[#macs+1]=m end end
   local unique,seen={},{};for _,m in ipairs(macs)do if not seen[m]then unique[#unique+1]=m;seen[m]=true end end
   local controller=false;for _,ip in ipairs(addresses)do if ip==address then controller=true end end
   local ap={id=d.deviceID,mac=unique[1],macs=unique,addresses=addresses,name=C.text(d.friendlyName),online=#C.obj(d.connections)>0,discovered=true,controller=controller,controller_protocol=controller and 'linksys'or nil,source=out.source}
   for _,ip in ipairs(addresses)do if ip==address then ap.controller=true;ap.online=true end end
   node_map[d.deviceID]=ap;out.aps[#out.aps+1]=ap
   if controller then controller_id=d.deviceID;controller_count=controller_count+1 end
  end end
  if controller_count==1 then node_map[controller_id].online=true;out.controller_online=true
  else local id='linksys-controller:'..(address or 'configured');local root={id=id,addresses=address and {address}or {},name='Linksys 控制器',online=true,discovered=true,controller=true,controller_protocol='linksys',source=out.source};out.aps[#out.aps+1]=root;node_map[id]=root;out.controller_online=true end
  for _,b in ipairs(C.obj(C.obj(backhaul.output).backhaulDevices))do
   local id=b.deviceUUID or b.deviceID;local ap=node_map[id];if ap then
    ap.backhaul_current=true;ap.online=true
    local parent,count=nil,0
    for _,candidate in ipairs(out.aps)do for _,ip in ipairs(candidate.addresses)do if ip==b.parentIPAddress then parent=candidate.id;count=count+1 end end end
    if count==1 and parent~=id then ap.parent=parent end
    ap.backhaul_wireless=C.medium(b.connectionType)=='wireless';ap.backhaul_evidence='Linksys 当前 GetBackhaulInfo 回程记录'
   end
  end
  for _,d in ipairs(list)do if type(d)=='table'and not d.nodeType then
   local types,conflicts={},{}
   for _,i in ipairs(C.obj(d.knownInterfaces))do local m=C.mac(i.macAddress or i.mac);local medium=C.medium(i.interfaceType or i.medium)
    if m then if conflicts[m]or(types[m]and medium and types[m]~=medium)then conflicts[m]=true elseif medium then types[m]=medium end end
   end
   local connection_macs={}
   for _,c in ipairs(C.obj(d.connections))do local m=C.mac(c.macAddress or c.mac);if m then connection_macs[m]=true end end
   -- Inventory-only devices are diagnostic hints, not current associations.
   for _,i in ipairs(C.obj(d.knownInterfaces))do
    local m=C.mac(i.macAddress or i.mac)
    if m and not connection_macs[m] and #out.diagnostics<192 then
     out.diagnostics[#out.diagnostics+1]={mac=m,accepted=false,inventory_only=true,interface_medium=C.medium(i.interfaceType or i.medium),device_id=C.text(d.deviceID),name=C.text(d.friendlyName)}
    end
   end
   for _,c in ipairs(C.obj(d.connections))do
    local m=C.mac(c.macAddress or c.mac);local medium=C.medium(c.connectionType or c.interfaceType or c.medium or c.linkType)
    if c.wireless==true then medium='wireless'elseif c.wireless==false and not medium then medium='wired'end
    if m and not conflicts[m]then medium=medium or types[m]end
    if m and #out.diagnostics<192 then
     out.diagnostics[#out.diagnostics+1]={mac=m,ip=C.ip(c.ipAddress or c.ip),connection_medium=medium,interface_medium=types[m],conflict=conflicts[m]==true,parent=C.text(c.parentDeviceID),accepted=medium~=nil and not conflicts[m]}
    end
    if m and medium and not conflicts[m]then
     local parent=type(c.parentDeviceID)=='string'and node_ids[c.parentDeviceID]and c.parentDeviceID or nil
     out.clients[#out.clients+1]=C.row(m,medium=='wireless',parent,c.ipAddress or c.ip,c.friendlyName or d.friendlyName,out.source,{ssid=c.ssid,bssid=c.bssid,radio=c.radio or c.band})
    elseif m then out.partial=true end
   end
  end end
  -- Node wireless table is a separate, more direct association source.
  local station_rows,station_macs={},{}
  local inventory={}
  for _,d in ipairs(list)do if type(d)=='table' and not d.nodeType then
   for _,i in ipairs(C.obj(d.knownInterfaces))do local m=C.mac(i.macAddress or i.mac);if m then inventory[m]=C.text(d.friendlyName) end end
  end end
  local station_nodes=C.obj(C.obj(stations).output).nodeWirelessConnections
  if C.obj(stations).result=='OK' and type(station_nodes)=='table' then
   for _,node in ipairs(station_nodes)do
    local parent=type(node.deviceID)=='string' and node_ids[node.deviceID] and node.deviceID or nil
    for _,c in ipairs(C.obj(node.connections))do
     local m=C.mac(c.macAddress);local w=C.obj(c.wireless)
     if m and parent and #station_rows<192 then
      station_macs[m]=true
      station_rows[#station_rows+1]=C.row(m,true,parent,c.ipAddress,inventory[m],'Linksys 当前节点无线关联表',{bssid=w.bssid,radio=w.band or w.radio})
      if #out.diagnostics<192 then out.diagnostics[#out.diagnostics+1]={mac=m,parent=parent,accepted=true,connection_medium='wireless',station_table=true,bssid=C.mac(w.bssid)} end
     end
    end
   end
   local filtered={}
   for _,r in ipairs(out.clients)do if not station_macs[r.mac] then filtered[#filtered+1]=r end end
   for _,r in ipairs(station_rows)do filtered[#filtered+1]=r end
   out.clients=filtered
  end
  out.authoritative=devices.authoritative==true and not out.partial
  return out
 end
 return M
end
