local M={}
local function clean(v,max)
 if type(v)~='string'or #v>(max or 128)or v:find('[%z\1-\31\127]')then return nil end
 return v
end
local function private4(v)
 if type(v)~='string'then return false end
 local a,b,c,d=v:match('^(%d+)%.(%d+)%.(%d+)%.(%d+)$');a,b,c,d=tonumber(a),tonumber(b),tonumber(c),tonumber(d)
 if not a or a>255 or b>255 or c>255 or d>255 then return false end
 return a==10 or(a==172 and b>=16 and b<=31)or(a==192 and b==168)
end
function M.normalize(rows)
 if type(rows)~='table'or #rows>4 then return nil,'无线来源配置无效或超过四个'end
 local out={};local ids={}
 for _,c in ipairs(rows)do
  if type(c)=='table'and c.enabled~=false then
   local address=clean(c.address,15)
   if not private4(address)then return nil,'存在无效的 AP 管理 IPv4 地址'end
   local kind=c.kind or 'http';local vendor=c.vendor or 'auto'
   if kind=='omada'then vendor='omada'end
   if kind~='http'and kind~='omada'and kind~='snmp'and kind~='ssh'then return nil,'存在不支持的采集协议'end
   local allowed=(kind=='http'and(vendor=='auto'or vendor=='asus'or vendor=='linksys'or vendor=='xiaomi'))or(kind=='omada'and vendor=='omada')or(kind=='snmp'and(vendor=='auto'or vendor=='h3c'))or(kind=='ssh'and(vendor=='auto'or vendor=='h3c'or vendor=='ruijie'))
   if not allowed then return nil,'品牌与采集协议组合不受支持'end
   local port=tonumber(c.port)or(kind=='omada'and 8043 or kind=='snmp'and 161 or kind=='ssh'and 22 or c.https and 443 or 80)
   if port%1~=0 or port<1 or port>65535 then return nil,'AP 管理端口无效'end
   local id=address..'-'..kind..'-'..port..(kind=='omada'and '-'..tostring(c.site_id)or '')
   if ids[id]then return nil,'检测到重复的无线采集来源'end;ids[id]=true
   local t={id=id,address=address,kind=kind,vendor=vendor,port=port,https=kind=='omada'or c.https==true,enabled=true,interval=tonumber(c.interval)or 30}
   if kind=='http'then
    t.username=clean(c.username or 'admin',128);t.password=clean(c.password,256)
    if not t.username or not t.password or t.password==''then return nil,'HTTP API 登录信息不完整'end
   elseif kind=='omada'then
    t.username=clean(c.username,128);t.password=clean(c.password,256);t.controller_id=clean(c.controller_id,64);t.site_id=clean(c.site_id,64);t.https=true
    if not t.username or not t.password or not t.controller_id or not t.controller_id:match('^[%w_%-]+$')or not t.site_id or not t.site_id:match('^[%w_%-]+$')then return nil,'Omada API 凭据或站点标识无效'end
   elseif kind=='snmp'then
    t.community=clean(c.community,128)
    if not t.community or not t.community:match('^[%w_%.@%+%-%/=:]+$')then return nil,'SNMP 团体名无效'end
   else
    t.username=clean(c.username,48);t.key_name=clean(c.key_name,64)
    if not t.username or not t.username:match('^[%w_][%w_.%-]*$')or not t.key_name or not t.key_name:match('^[%w_][%w_.%-]*$')then return nil,'SSH 只读账号或密钥文件名无效'end
   end
   out[#out+1]=t
  end
 end
 return out
end
function M.read(path)
 local f=io.open(path or '/etc/tgeek-panel/access-points.json','rb')
 if not f then return {} end
 local body=f:read(16385)or '';f:close()
 if #body>16384 then return nil,'无线来源配置超出大小限制'end
 if body==''then return {} end
 local json=require 'luci.jsonc';local ok,rows=pcall(json.parse,body)
 if not ok then return nil,'无线来源配置 JSON 无法解析'end
 return M.normalize(rows)
end
return M
)then return nil,'SNMP 团体名无效'end
   else
    t.username=clean(c.username,48);t.key_name=clean(c.key_name,64)
    if not t.username or not t.username:match('^[%w_][%w_.%-]*$')or not t.key_name or not t.key_name:match('^[%w_][%w_.%-]*$')then return nil,'SSH 只读账号或密钥文件名无效'end
   end
   out[#out+1]=t
  end
 end
 return out
end
function M.read(path)
 local f=io.open(path or '/etc/tgeek-panel/access-points.json','rb')
 if not f then return {} end
 local body=f:read(16385)or '';f:close()
 if #body>16384 then return nil,'无线来源配置超出大小限制'end
 if body==''then return {} end
 local json=require 'luci.jsonc';local ok,rows=pcall(json.parse,body)
 if not ok then return nil,'无线来源配置 JSON 无法解析'end
 return M.normalize(rows)
end
return M
