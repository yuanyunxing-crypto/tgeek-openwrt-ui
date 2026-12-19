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
      d.stopped=ok and err=='authorization required' and 'login-required' or 'request-rejected'
     end
     return
    end
    return r
   end
   -- Keep child observations separate from the controller's own stations.
   out.mesh=cycle(read,tostring(now),now)
   d.mesh_clients=#out.mesh.clients
   d.mesh_nodes=0
   local keys={}
   for mac in pairs(out.mesh.nodes) do keys[#keys+1]=mac end
   table.sort(keys)
   d.mesh_nodes=#keys
   if d.stopped=='login-required' or d.stopped=='request-rejected' then return out end
   out.aps={}
   out.partial=true
   local included={}
   for _,mac in ipairs(keys) do
    local node=out.mesh.nodes[mac]
    if #out.aps<16 and node.ip~=target.address and node.sta_flag~=0 then
     local ap={id=mac,mac=mac,name=node.name,addresses={node.ip},discovered=true,
      online=node.sta_flag==1,controller_protocol='h3c-magic',source='H3C EasyMesh'}
     out.aps[#out.aps+1]=ap
     included[mac]=ap
    end
   end
   for _,row in ipairs(out.mesh.clients) do
    local ap=included[row.node_mac]
    if ap then
     ap.online=true
     local client={}
     for k,v in pairs(row) do client[k]=v end
     client.parent=ap.id
     out.clients[#out.clients+1]=client
    end
   end
   if type(io.lease_ips)=='function' and #out.clients>0 then
    local ok,ips=pcall(io.lease_ips,now)
    if ok and type(ips)=='table' then
     for _,client in ipairs(out.clients) do
      if not client.address then client.address=C.ip(ips[client.mac]) end
     end
    end
   end
   out.valid=#out.aps>0
   return out
  end
  if type(io.http_raw)~='function' then return out end
  local body=io.http_raw(target,'GET','/',{},nil,65536)
  out.diagnostics.web_reachable=type(body)=='string'
  -- A login page is never evidence of associated wireless clients or backhaul.
  return out
 end
end

