return function(root)
 local parse=dofile(root..'/adapters/asus.lua')(root)
 local function b64(s)local t='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';local o={}
  for i=1,#s,3 do local a,b,c=s:byte(i,i+2);local n=a*65536+(b or 0)*256+(c or 0);o[#o+1]=t:sub(math.floor(n/262144)%64+1,math.floor(n/262144)%64+1)..t:sub(math.floor(n/4096)%64+1,math.floor(n/4096)%64+1)..(b and t:sub(math.floor(n/64)%64+1,math.floor(n/64)%64+1)or '=')..(c and t:sub(n%64+1,n%64+1)or '=')end
  return table.concat(o)
 end
 return function(target,now,io)
  if type(io)~='table'or type(io.http)~='function'then return nil end
  local ua='User-Agent: asusrouter-Android-DUTUtil-1.0.0.201'
  local encoded=b64(target.username..':'..target.password):gsub('%+','%%2B'):gsub('/','%%2F'):gsub('=','%%3D')
  local login=io.http(target,'POST','/login.cgi',{ua,'Content-Type: application/x-www-form-urlencoded'},'login_authorization='..encoded,65536)
  local token=type(login)=='table'and login.asus_token
  if type(token)~='string'or #token>128 or not token:match('^[%w_%-]+$')then return nil end
  local headers={ua,'Cookie: asus_token='..token,'Content-Type: application/x-www-form-urlencoded'}
  local nodes=io.http(target,'POST','/appGet.cgi',headers,'hook=get_cfg_clientlist()',131072)
  local clients=io.http(target,'POST','/appGet.cgi',headers,'hook=get_allclientlist()',262144)
  return parse.parse(nodes,clients,now,target.address)
 end
end
