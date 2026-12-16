return function(root)
 local parse=dofile(root..'/adapters/linksys.lua')(root)
 local function b64(s)local t='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';local o={}
  for i=1,#s,3 do local a,b,c=s:byte(i,i+2);local n=a*65536+(b or 0)*256+(c or 0);local x=math.floor(n/262144)%64+1;local y=math.floor(n/4096)%64+1;o[#o+1]=t:sub(x,x)..t:sub(y,y)..(b and t:sub(math.floor(n/64)%64+1,math.floor(n/64)%64+1)or '=')..(c and t:sub(n%64+1,n%64+1)or '=')end
  return table.concat(o)
 end
 return function(target,now,io)
  if type(io)~='table'or type(io.http)~='function'then return nil end
  local auth='X-JNAP-Authorization: Basic '..b64(target.username..':'..target.password)
  local h={auth,'Content-Type: application/json'}
  local devices=io.http(target,'POST','/JNAP/',{auth,'X-JNAP-Action: http://linksys.com/jnap/devicelist/GetDevices3','Content-Type: application/json'},'{}',262144)
  if type(devices)~='table'or devices.result~='OK'then return nil end
  local backhaul=io.http(target,'POST','/JNAP/',{auth,'X-JNAP-Action: http://linksys.com/jnap/nodes/diagnostics/GetBackhaulInfo','Content-Type: application/json'},'{}',65536)or {}
  local stations=io.http(target,'POST','/JNAP/',{auth,'X-JNAP-Action: http://linksys.com/jnap/nodes/networkconnections/GetNodesWirelessNetworkConnections','Content-Type: application/json'},'{}',262144)
  return parse.parse(devices,backhaul,now,target.address,stations)
 end
end
