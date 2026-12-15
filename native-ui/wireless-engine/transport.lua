local M={}
local function shell(v)return "'"..v:gsub("'","'\\''").."'"end
local function cfg(v)return '"'..v:gsub('\\','\\\\'):gsub('"','\\"')..'"'end
local function private4(v)
 if type(v)~='string'then return false end
 local a,b,c,d=v:match('^(%d+)%.(%d+)%.(%d+)%.(%d+)$');a,b,c,d=tonumber(a),tonumber(b),tonumber(c),tonumber(d)
 if not a or a>255 or b>255 or c>255 or d>255 then return false end
 return a==10 or(a==172 and b>=16 and b<=31)or(a==192 and b==168)
end
local function target_ok(t)
 return type(t)=='table'and private4(t.address)and type(tonumber(t.port))=='number'and tonumber(t.port)%1==0 and tonumber(t.port)>=1 and tonumber(t.port)<=65535
end
local function path_ok(p)
 return type(p)=='string'and #p>0 and #p<=1024 and p:sub(1,1)=='/'and not p:find('[%z\1-\31\127]')and not p:find('..',1,true)and not p:find('#',1,true)
end
local function write(path,data)
 local f=io.open(path,'wb');if not f then return false end
 os.execute('chmod 600 '..shell(path)..' 2>/dev/null')
 local ok=f:write(data);local closed=f:close()
 return ok~=nil and closed~=nil
end
local function read(path,max)
 local f=io.open(path,'rb');if not f then return nil end
 local data=f:read(max+1)or '';f:close();if #data>max then return nil end;return data
end
local function run(command)
 local p=io.popen(command,'r');if not p then return nil end
 local output=p:read('*a')or '';local ok,why,code=p:close()
 return (ok==true or ok==0 or code==0),output
end
function M.validate_target(t)return target_ok(t)end
function M.validate_path(p)return path_ok(p)end
function M.new(workdir)
 if type(workdir)~='string'or not workdir:match('^/var/run/tgeek%-wireless/work%.[%w]+$')then return nil,'invalid private work directory'end
 if os.execute('test ! -L '..shell(workdir)..' && mkdir -p -m 700 '..shell(workdir)..' 2>/dev/null')~=0 then return nil,'cannot create private work directory'end
 os.execute('chmod 700 '..shell(workdir)..' 2>/dev/null')
 local function request(target,method,path,headers,body,max,raw)
  if not target_ok(target)or not path_ok(path)then return nil,'invalid local target or path'end
  if method~='GET'and method~='POST'then return nil,'unsupported HTTP method'end
  max=math.max(1024,math.min(262144,tonumber(max)or 65536))
  if body~=nil and (type(body)~='string'or #body>65536 or body:find('%z'))then return nil,'invalid request body'end
  local config=workdir..'/http.conf';local output=workdir..'/http.body';local input=workdir..'/http.request'
  local scheme=target.https==true and 'https://'or 'http://'
  local url=scheme..target.address..':'..tonumber(target.port)..path
  local rows={'silent','connect-timeout = 1','max-time = 3','max-filesize = '..max,'max-redirs = 0','proxy = ""','noproxy = "*"','proto = "http,https"','url = '..cfg(url),'output = '..cfg(output),'write-out = "%{http_code}"'}
  if target.https==true then rows[#rows+1]='insecure' end
  if method=='POST'then rows[#rows+1]='request = "POST"'end
  if body~=nil then
   if not write(input,body)then return nil,'cannot write request body'end
   rows[#rows+1]='data-binary = '..cfg('@'..input)
  end
  for _,h in ipairs(headers or {})do
   if type(h)~='string'or #h>1024 or h:find('[%z\r\n]')then return nil,'invalid HTTP header'end
   rows[#rows+1]='header = '..cfg(h)
  end
  if not write(config,table.concat(rows,'\n')..'\n')then return nil,'cannot write curl config'end
  local ok,status=run('umask 077; timeout 4 curl -q --config '..shell(config)..' 2>/dev/null')
  local code=tonumber(status:match('(%d%d%d)%s*$')or '')
  local data=ok and code and code>=200 and code<300 and read(output,max)or nil
  os.remove(config);os.remove(output);os.remove(input)
  if not data then return nil,'HTTP request failed or response exceeded limit'end
  if raw then return data end
  local json=require 'luci.jsonc';local parsed_ok,value=pcall(json.parse,data)
  if not parsed_ok or type(value)~='table'then return nil,'invalid JSON response'end
  return value
 end
 local T={}
 function T.http(target,method,path,headers,body,max)return request(target,method,path,headers,body,max,false)end
 function T.http_raw(target,method,path,headers,body,max)return request(target,method,path,headers,body,max,true)end
 function T.digest(algorithm,value)
  local cmd=algorithm=='sha1'and 'sha1sum'or algorithm=='sha256'and 'sha256sum'or nil
  if not cmd or type(value)~='string'or #value>4096 then return nil end
  local file=workdir..'/digest.input';if not write(file,value)then return nil end
  local ok,out=run(cmd..' '..shell(file)..' 2>/dev/null');os.remove(file)
  if not ok then return nil end;return out:match('^(%x+)')
 end
 function T.snmp_walk(target,oid,timeout)
  if not target_ok(target)or target.kind~='snmp'or oid~='.1.3.6.1.4.1.25506.2.75.3.1.1.1.5'then return nil end
  local community=target.community
  if type(community)~='string'or #community<1 or #community>128 or not community:match('^[%w_%.@%+%-%/=:]+$')then return nil end
  local conf=workdir..'/snmp.conf';local output=workdir..'/snmp.body'
  if not write(conf,'defVersion 2c\ndefCommunity '..community..'\n')then return nil end
  local binary=run('command -v snmpbulkwalk >/dev/null 2>&1')and 'snmpbulkwalk -Cr12'or 'snmpwalk'
  local dest='udp:'..target.address..':'..tonumber(target.port)
  local cmd='umask 077; ulimit -f 256; SNMPCONFPATH='..shell(workdir)..' SNMP_PERSISTENT_DIR='..shell(workdir)..' MIBS= timeout '..tostring(math.max(2,math.min(5,tonumber(timeout)or 3)))..' '..binary..' -v 2c -t .6 -r 0 -On -Ox -m '..shell('')..' '..shell(dest)..' '..shell(oid)..' > '..shell(output)..' 2>/dev/null'
  local ok=run(cmd);local body=ok and read(output,131072)or nil;os.remove(conf);os.remove(output)
  if not body then return nil end
  return {ok=true,body=body,authoritative=false}
 end
 function T.ssh_exec(target,command,timeout)
  if not target_ok(target)or target.kind~='ssh'or (command~='display wlan client'and command~='show ac-config client')then return nil end
  if type(target.username)~='string'or not target.username:match('^[%w_][%w_.%-]*$')or type(target.key_name)~='string'or not target.key_name:match('^[%w_][%w_.%-]*$')then return nil end
  local key='/etc/tgeek-panel/keys/'..target.key_name;local known='/etc/tgeek-panel/keys/known_hosts';local output=workdir..'/ssh.body'
  local kf=io.open(key,'rb');if not kf then return nil end;kf:close();local hf=io.open(known,'rb');if not hf then return nil end;hf:close()
  local cmd='umask 077; ulimit -f 256; timeout '..tostring(math.max(3,math.min(7,tonumber(timeout)or 5)))..' ssh -F /dev/null -oBatchMode=yes -oIdentitiesOnly=yes -oIdentityAgent=none -oStrictHostKeyChecking=yes -oGlobalKnownHostsFile=/dev/null -oUserKnownHostsFile='..shell(known)..' -oConnectTimeout=2 -oClearAllForwardings=yes -oForwardAgent=no -oControlMaster=no -oControlPath=none -oProxyCommand=none -i '..shell(key)..' -p '..tonumber(target.port)..' '..shell(target.username..'@'..target.address)..' '..shell(command)..' > '..shell(output)..' 2>/dev/null'
  local ok=run(cmd);local body=ok and read(output,131072)or nil;os.remove(output)
  if not body then return nil end;return {ok=true,body=body}
 end
 return T
end
return M
)then return nil end
  local conf=workdir..'/snmp.conf';local output=workdir..'/snmp.body'
  if not write(conf,'defVersion 2c\ndefCommunity '..community..'\n')then return nil end
  local binary=run('command -v snmpbulkwalk >/dev/null 2>&1')and 'snmpbulkwalk -Cr12'or 'snmpwalk'
  local dest='udp:'..target.address..':'..tonumber(target.port)
  local cmd='umask 077; ulimit -f 256; SNMPCONFPATH='..shell(workdir)..' SNMP_PERSISTENT_DIR='..shell(workdir)..' MIBS= timeout '..tostring(math.max(2,math.min(5,tonumber(timeout)or 3)))..' '..binary..' -v 2c -t .6 -r 0 -On -Ox -m '..shell('')..' '..shell(dest)..' '..shell(oid)..' > '..shell(output)..' 2>/dev/null'
  local ok=run(cmd);local body=ok and read(output,131072)or nil;os.remove(conf);os.remove(output)
  if not body then return nil end
  return {ok=true,body=body,authoritative=false}
 end
 function T.ssh_exec(target,command,timeout)
  if not target_ok(target)or target.kind~='ssh'or (command~='display wlan client'and command~='show ac-config client')then return nil end
  if type(target.username)~='string'or not target.username:match('^[%w_][%w_.%-]*$')or type(target.key_name)~='string'or not target.key_name:match('^[%w_][%w_.%-]*$')then return nil end
  local key='/etc/tgeek-panel/keys/'..target.key_name;local known='/etc/tgeek-panel/keys/known_hosts';local output=workdir..'/ssh.body'
  local kf=io.open(key,'rb');if not kf then return nil end;kf:close();local hf=io.open(known,'rb');if not hf then return nil end;hf:close()
  local cmd='umask 077; ulimit -f 256; timeout '..tostring(math.max(3,math.min(7,tonumber(timeout)or 5)))..' ssh -F /dev/null -oBatchMode=yes -oIdentitiesOnly=yes -oIdentityAgent=none -oStrictHostKeyChecking=yes -oGlobalKnownHostsFile=/dev/null -oUserKnownHostsFile='..shell(known)..' -oConnectTimeout=2 -oClearAllForwardings=yes -oForwardAgent=no -oControlMaster=no -oControlPath=none -oProxyCommand=none -i '..shell(key)..' -p '..tonumber(target.port)..' '..shell(target.username..'@'..target.address)..' '..shell(command)..' > '..shell(output)..' 2>/dev/null'
  local ok=run(cmd);local body=ok and read(output,131072)or nil;os.remove(output)
  if not body then return nil end;return {ok=true,body=body}
 end
 return T
end
return M
