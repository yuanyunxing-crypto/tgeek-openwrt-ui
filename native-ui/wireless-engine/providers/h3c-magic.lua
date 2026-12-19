return function(root)
 local C=dofile(root..'/adapters/common.lua')
 local cycle=dofile(root..'/adapters/h3c-cycle.lua')(root)
 local methods={getEasyMeshInfo='GET',getAgentInfo='POST',getAgentUserList='POST'}
 return function(target,now,io)
  local out=C.base(now,'H3C Magic consumer Mesh preview')
  out.diagnostics={mode='diagnostic-only',station_api='unverified'}
  if target.kind~='http'or target.vendor~='h3c-magic'or type(io)~='table'then return out end
  if type(io.http)=='function' then
   local d={mode='mesh-read-only',requests=0,failed=0}
   out.diagnostics=d
   local deadline=os.time()+10
   local function read(kind,mac)
    if d.stopped then return end
    if d.requests>=17 or os.time()>=deadline then d.stopped='budget';return end
    local method=methods[kind]
    if not method then return end
    local headers={'Accept: application/json'}
    local payload
    if method=='POST' then
     local normalized=C.mac(mac)
     if not normalized then return end
     payload='{"mac":"'..normalized:upper()..'"}'
     headers[2]='Content-Type: application/json'
    end
    d.requests=d.requests+1
    local ok,r,err=pcall(io.http,target,method,'/h3c/local/'..kind,headers,payload,131072)
    if not ok or type(r)~='table' or r.retCode~=0 or type(r.data)~='table' then
     d.failed=d.failed+1
     if not mac or (ok and (type(r)=='table' or err=='invalid JSON response' or err=='authorization required')) then
      d.stopped='request-rejected'
     end
     return
    end
    return r
   end
   -- Keep child observations separate from the controller's own stations.
   out.mesh=cycle(read,tostring(now),now)
   d.mesh_clients=#out.mesh.clients
   d.mesh_nodes=0
   for _ in pairs(out.mesh.nodes) do d.mesh_nodes=d.mesh_nodes+1 end
   return out
  end
  if type(io.http_raw)~='function' then return out end
  local body=io.http_raw(target,'GET','/',{},nil,65536)
  out.diagnostics.web_reachable=type(body)=='string'
  -- A login page is never evidence of associated wireless clients or backhaul.
  return out
 end
end
