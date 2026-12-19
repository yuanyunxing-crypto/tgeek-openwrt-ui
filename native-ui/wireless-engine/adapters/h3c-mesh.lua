-- Merge normalized observations from ONE collection cycle, never raw login pages.
-- Each station page requires a verified local node MAC. No IP or suffix guessing.
return function(root)
 local C=dofile(root..'/adapters/common.lua')
 local parse=dofile(root..'/adapters/h3c-magic.lua')(root)
 return function(pages,cycle,now)
  local out=C.base(now,'H3C Magic Mesh')
  out.partial=true
  out.conflicts={}
  local nodes,seen={},{}
  if type(pages)~='table' or #pages>128 or not C.text(cycle,64) or cycle=='' then return out end
  for _,page in ipairs(pages) do
   if type(page)=='table' and page.cycle==cycle then
    local node=C.mac(page.node_mac)
    if node then nodes[node]=true end
   end
  end
  local function add(node,mac,radio)
   if not mac or nodes[mac] then return end
   local old=seen[mac]
   if old and old.node_mac~=node then
    out.conflicts[mac]=true
   elseif not old or radio then
    local row=radio or C.row(mac,true,nil,nil,nil,out.source)
    row.node_mac=node
    seen[mac]=row
   end
  end
  for _,page in ipairs(pages) do
   if type(page)=='table' and page.cycle==cycle then
    local node=C.mac(page.node_mac)
    if node and page.kind=='detail' and type(page.devices)=='table' and #page.devices<=1024 then
     for _,d in ipairs(page.devices) do
      if type(d)=='table' and d.wireless==true then add(node,C.mac(d.mac)) end
     end
    elseif node and page.kind=='stations' and page.local_node_verified==true then
     for _,r in ipairs(parse(page.rows,now).clients) do add(node,r.mac,r) end
    end
   end
  end
  for mac,row in pairs(seen) do
   if not out.conflicts[mac] then out.clients[#out.clients+1]=row end
  end
  table.sort(out.clients,function(a,b)return a.mac<b.mac end)
  out.valid=#out.clients>0
  return out
 end
end
