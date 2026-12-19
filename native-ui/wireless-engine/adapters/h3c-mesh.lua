-- Merge normalized observations from ONE collection cycle, never raw login pages.
-- Each station page requires a verified local node MAC. No IP or suffix guessing.
return function(root)
 local C=dofile(root..'/adapters/common.lua')
 local parse=dofile(root..'/adapters/h3c-magic.lua')(root)
 return function(pages,cycle,now)
  local out=C.base(now,'H3C Magic Mesh')
  out.partial=true
  out.conflicts={}
  out.nodes={}
  out.node_conflicts={}
  local owners={}
  local function register(node,page)
   -- The controller serves route_setting for a child. Only trust the displayed fields.
   local ip=page.node_ip
   if C.mac(page.display_mac)~=node or type(ip)~='string' or #ip>15 then return end
   local a,b,c,d=ip:match('^(%d+)%.(%d+)%.(%d+)%.(%d+)$')
   if not a then return end
   a,b,c,d=tonumber(a),tonumber(b),tonumber(c),tonumber(d)
   if table.concat({a,b,c,d},'.')~=ip or b>255 or c>255 or d>255 then return end
   if not (a==10 or a==172 and b>=16 and b<=31 or a==192 and b==168) then return end
   local prior=out.nodes[node]
   if prior and prior.ip~=ip then out.node_conflicts[node]=true end
   if owners[ip] and owners[ip]~=node then
    out.node_conflicts[node]=true
    out.node_conflicts[owners[ip]]=true
   end
   owners[ip]=node
   out.nodes[node]={ip=ip,mac=node,name=C.text(page.name,96),firmware=C.text(page.firmware,64),role='child'}
  end
  -- Bind a decoded reply to its own request, not the active details page.
  local function identity(page)
   if page.kind=='getAgentUserList' then return C.mac(C.obj(page.payload).mac) end
   return C.mac(page.node_mac)
  end
  local nodes,seen={},{}
  local discovered={}
  local function discover(row,group)
   if type(row)~='table' then return end
   local mac=C.mac(row.DevMac)
   if not mac then return end
   nodes[mac]=true
   discovered[mac]={mac=mac,name=C.text(row.DevName,96),mesh_group=group,
    sta_flag=tonumber(row.StaFlag),uplink_type_raw=tonumber(row.UplinkType),
    uplink_rssi_raw=tonumber(row.UplinkRssi)}
  end
  if type(pages)~='table' or #pages>128 or not C.text(cycle,64) or cycle=='' then return out end
  for _,page in ipairs(pages) do
   if type(page)=='table' and page.cycle==cycle then
    local node=identity(page)
    local reply=C.obj(page.response)
    local data=C.obj(reply.data)
    if page.kind=='getEasyMeshInfo' and reply.retCode==0 and data.EasyMeshEnable==1 and type(data.topo)=='table' then
     out.mesh_topology_present=true
     discover(data.topo.one,'one')
     for _,group in ipairs({'two','three'}) do
      local rows=C.obj(data.topo[group])
      if #rows<=128 then for _,row in ipairs(rows) do discover(row,group) end end
     end
    elseif page.kind=='getAgentInfo' then
     local mac=C.mac(data.DevMac)
     local requested=C.obj(page.payload).mac or page.node_mac
     if reply.retCode==0 and mac and (not requested or mac==C.mac(requested)) then
      nodes[mac]=true
      register(mac,{display_mac=data.DevMac,node_ip=data.DevIP,name=data.DevName,firmware=data.RelVer})
      local item=out.nodes[mac]
      if item and item.ip==data.DevIP then
       item.model=C.text(data.PdtName,64)
       item.power_2g=C.text(data.Power2g,32)
       item.power_5g=C.text(data.Power5g,32)
      end
     end
    elseif node then
     nodes[node]=true
     if page.kind=='child_settings' then register(node,page) end
    end
   end
  end
  for mac,row in pairs(discovered) do
   local dst=out.nodes[mac] or {}
   for k,v in pairs(row) do if dst[k]==nil then dst[k]=v end end
   out.nodes[mac]=dst
  end
  for node in pairs(out.node_conflicts) do out.nodes[node]=nil end
  local function add(node,mac,radio)
   if not mac or nodes[mac] then return end
   local old=seen[mac]
   if old and old.node_mac~=node then
    out.conflicts[mac]=true
   elseif old and radio then
    for k,v in pairs(radio) do if old[k]==nil then old[k]=v end end
   elseif not old then
    local row=radio or C.row(mac,true,nil,nil,nil,out.source)
    row.node_mac=node
    seen[mac]=row
   end
  end
  for _,page in ipairs(pages) do
   if type(page)=='table' and page.cycle==cycle then
    local node=identity(page)
    if node and page.kind=='getAgentUserList' then
     local reply=C.obj(page.response)
     local list=C.obj(reply.data).list
     if reply.retCode==0 and type(list)=='table' and #list<=1024 then
      for _,d in ipairs(list) do
       if type(d)=='table' and d.AccessMode==1 then
        local mac=C.mac(d.StaMac)
        local name=C.text(d.StaName)
        if name=='' or name=='未知' or C.mac(name)==mac then name=nil end
        local ip=C.ip(d.StaIP)
        if ip then
         local a,b,c,e=ip:match('^(%d+)%.(%d+)%.(%d+)%.(%d+)$')
         if not a or tonumber(a)>223 or tonumber(a)<1 or tonumber(b)>255 or tonumber(c)>255 or tonumber(e)>255 then ip=nil end
        end
        if mac then add(node,mac,C.row(mac,true,nil,ip,name,'H3C getAgentUserList',{access_mode=1})) end
       end
      end
     end
    elseif node and page.kind=='detail' and type(page.devices)=='table' and #page.devices<=1024 then
     for _,d in ipairs(page.devices) do
      if type(d)=='table' and d.wireless==true then add(node,C.mac(d.mac)) end
     end
    elseif node and page.kind=='stations' and page.local_node_verified==true then
     for _,r in ipairs(parse(page.rows,now).clients) do add(node,r.mac,r) end
    end
   end
  end
  for mac,row in pairs(seen) do
   if not out.conflicts[mac] and not out.node_conflicts[row.node_mac] then out.clients[#out.clients+1]=row end
  end
  table.sort(out.clients,function(a,b)return a.mac<b.mac end)
  out.valid=#out.clients>0
  return out
 end
end
