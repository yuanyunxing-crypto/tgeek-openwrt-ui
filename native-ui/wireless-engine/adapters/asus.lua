return function(root)
 local C=dofile(root..'/adapters/common.lua');local M={}
 -- ASUS AiMesh get_allclientlist uses radio names as the station-table key.
 -- "wired_mac" is an Ethernet inventory, not a Wi-Fi band.
 local function medium(band,c)
  local x=type(band)=='string' and band:lower():gsub('[%s_%-]','') or ''
  x=x:gsub('ghz','g')
  if x=='wiredmac' or x=='wired' or x=='ethernet' or x=='lan' then return false end
  if x:match('^2g%d*$') or x:match('^5g%d*$') or x:match('^6g%d*$')
   or x:match('^%d+%.?%d*g%d*$') or x:find('802%.11') then return true end
  local hint=C.medium(c.connectionType or c.connection_type or c.medium
   or c.interfaceType or c.interface_type or c.wireless)
  if hint then return hint=='wireless' end
  return nil
 end
 function M.parse(nodes,clients,at,address)
  clients=C.obj(clients);local out=C.base(at,'ASUS AiMesh get_allclientlist station table');out.aps={};out.diagnostics={};out.controller_address=address
  if type(clients.get_allclientlist)~='table'then return out end
  out.valid=true
  local known_ap={}
  for _,d in ipairs(C.obj(C.obj(nodes).get_cfg_clientlist))do
   local m=C.mac(d.mac)
   if m and C.bool(d.online)==true then
    out.aps[#out.aps+1]={id=m,mac=m,addresses=C.ip(d.ip)and {d.ip}or {},name=C.text(d.alias),online=false,hint_online=true,source=out.source}
    known_ap[m]=true
   end
  end
  for parent,radios in pairs(clients.get_allclientlist)do
   local ap=C.mac(parent)
   for band,stations in pairs(C.obj(radios))do
    for key,value in pairs(C.obj(stations))do
     local c=C.obj(value);local m=C.mac(c.mac or key);local online=C.bool(c.isOnline)
     if online==nil then online=C.bool(c.online)end
     local wireless=nil
     if m then wireless=medium(band,c)end
     if m and #out.diagnostics<96 then
      out.diagnostics[#out.diagnostics+1]={mac=m,parent=ap,band=C.text(band,32),wireless=wireless,
       online=online,ip=C.ip(c.ip),ssid=C.text(c.ssid,64),bssid=C.mac(c.bssid),
       name=C.text(c.name or c.nickName,96)}
     end
     if m and wireless==nil then
      -- Unknown interface labels are not safe evidence of Wi-Fi or Ethernet.
      out.partial=true
     elseif m and known_ap[m] then
      -- AiMesh node MACs can appear in the controller's wired_mac table.
      -- They are AP inventory, not end-user station records.
     elseif m and online==false and wireless==true then
      out.disconnects[#out.disconnects+1]={mac=m,at=at,source=out.source}
     elseif m and online~=false then
      if ap then
       local known=nil
       for _,candidate in ipairs(out.aps)do if candidate.id==ap then known=candidate;break end end
       if known then known.online=true;known.discovered=true;known.hint_online=false
       else out.aps[#out.aps+1]={id=ap,mac=ap,online=true,discovered=true,source=out.source}end
      end
      out.clients[#out.clients+1]=C.row(m,wireless,ap,c.ip,c.name or c.nickName,out.source,
       {radio=wireless and band or nil,ssid=wireless and c.ssid or nil,bssid=wireless and c.bssid or nil,evidence_kind=not wireless and type(band)=='string' and band:lower():gsub('[%s_%-]','')=='wiredmac' and 'mesh_forwarding_inventory' or nil})
     end
    end
   end
  end
  -- AiMesh controller Ethernet inventory includes downstream radio stations.
  -- Only suppress the weak wired_mac inventory when a current radio row
  -- for the same MAC exists in this very response. Other conflicts survive.
  local station={}
  for _,r in ipairs(out.clients)do if r.wireless==true and r.parent and r.radio then station[r.mac]=true end end
  local filtered={}
  for _,r in ipairs(out.clients)do
   if not (r.evidence_kind=='mesh_forwarding_inventory' and station[r.mac])then filtered[#filtered+1]=r end
  end
  out.clients=filtered
  out.authoritative=clients.authoritative==true and not out.partial
  return out
 end
 return M
end
