-- read(kind, node_mac) supplies decoded, authenticated responses.
-- This module does not log in or choose any HTTP routes.
return function(root)
 local merge=dofile(root..'/adapters/h3c-mesh.lua')(root)
 return function(read,cycle,now)
  local pages={}
  local function collect(kind,mac)
   local ok,reply=pcall(read,kind,mac)
   if not ok or type(reply)~='table' or reply.retCode~=0 then return false end
   pages[#pages+1]={kind=kind,cycle=cycle,payload={mac=mac},response=reply}
   return true
  end
  collect('getEasyMeshInfo')
  local topo=merge(pages,cycle,now)
  local keys={}
  for mac in pairs(topo.nodes) do keys[#keys+1]=mac end
  table.sort(keys)
  for i,mac in ipairs(keys) do
   if i>63 then break end
   collect('getAgentInfo',mac)
   collect('getAgentUserList',mac)
  end
  return merge(pages,cycle,now)
 end
end
