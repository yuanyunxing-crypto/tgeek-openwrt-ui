-- Read-only ASUS AiMesh station evidence diagnostic.
-- Run: lua /usr/share/tgeek-wireless-engine/diagnose-asus.lua [MAC]
local root='/usr/share/tgeek-wireless-engine'
local json=require 'luci.jsonc'
local Config=dofile(root..'/config.lua')
local Providers=dofile(root..'/providers/registry.lua')
local Transport=dofile(root..'/transport.lua'
)
local wanted=(arg[1] or 'f8:d5:54:fe:79:f9'):lower()
if not wanted:match('^[%x:]+$') or #wanted~=17 then
 io.stderr:write('MAC 参数格式无效\n');os.exit(2)
end
local targets,err=Config.read('/etc/tgeek-panel/access-points.json')
if not targets then io.stderr:write(tostring(err),'\n');os.exit(1)end
local providers=Providers.new(root)
local transport,terr=Transport.new('/var/run/tgeek-wireless/work.diag')
if not transport then io.stderr:write(tostring(terr),'\n');os.exit(1)end
local found=false
for _,target in ipairs(targets)do
 if target.kind=='http' and (target.vendor=='asus' or target.vendor=='auto')then
  local adapter=providers[target.vendor]
  local ok,raw=pcall(adapter,target,os.time(),transport)
  if ok and type(raw)=='table' and type(raw.source)=='string'
   and raw.source:find('ASUS',1,true) then
   found=true
   io.write('AP ',target.address,' source=',raw.source,
    ' valid=',tostring(raw.valid),' partial=',tostring(raw.partial),
    ' clients=',tostring(#(raw.clients or {})),' diagnostics=',tostring(#(raw.diagnostics or {})),'\n')
   local printed=0
   for _,row in ipairs(raw.diagnostics or {})do
    if row.mac==wanted or row.band=='wired_mac' then
     io.write(json.stringify(row),'\n');printed=printed+1
    end
   end
   io.write('MATCHED_DIAGNOSTIC_ROWS=',tostring(printed),'\n')
  elseif not ok then
   io.write('AP ',target.address,' collection_error=',tostring(raw),'\n')
  end
 end
end
if not found then io.stderr:write('没有取得 ASUS API 诊断数据；检查 AP 目标配置及采集状态。\n');os.exit(1)end
