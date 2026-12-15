return function(root)
 local parse=dofile(root..'/adapters/xiaomi.lua')(root)
 local function safe(v,n)return type(v)=='string'and #v<=(n or 256)and v:match('^[%w_%-]+$')and v or nil end
 return function(target,now,io)
  if type(io)~='table'or type(io.http)~='function'or type(io.http_raw)~='function'or type(io.digest)~='function'then return nil end
  local init=io.http(target,'GET','/cgi-bin/luci/api/xqsystem/init_info',{},nil,65536)
  local page=io.http_raw(target,'GET','/cgi-bin/luci/web',{},nil,262144)
  if type(init)~='table'or init.code~=0 or type(page)~='string'then return nil end
  local key=safe(page:match("key%s*:%s*'([^']+)'")or page:match('key%s*:%s*"([^"]+)"'))
  local device=safe(page:match("deviceId%s*=%s*'([^']+)'")or page:match('deviceId%s*=%s*"([^"]+)"'),64)
  if not key or not device then return nil end
  local algorithm=(init.newEncryptMode==1 or init.newEncryptMode=='1')and 'sha256'or 'sha1'
  local inner=io.digest(algorithm,target.password..key);if type(inner)~='string'then return nil end
  local nonce='0_'..device..'_'..tostring(now)..'_'..tostring(now%9973)
  local proof=io.digest(algorithm,nonce..inner);if type(proof)~='string'or not proof:match('^%x+$')then return nil end
  local login=io.http(target,'POST','/cgi-bin/luci/api/xqsystem/login',{'Content-Type: application/x-www-form-urlencoded'},'username=admin&password='..proof..'&logtype=2&nonce='..nonce,65536)
  local token=type(login)=='table'and safe(login.token,128)
  if not token then return nil end
  local prefix='/cgi-bin/luci/;stok='..token..'/api/misystem/'
  local devices=io.http(target,'GET',prefix..'devicelist?mlo=1',{},nil,262144)
  local status=io.http(target,'GET',prefix..'status',{},nil,65536)
  return parse.parse(devices,init,now,status,target.address)
 end
end
