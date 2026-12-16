return function(root)
 local C=dofile(root..'/adapters/common.lua')
 return function(target,now,io)
  local out=C.base(now,'H3C Magic consumer Mesh preview')
  out.diagnostics={mode='diagnostic-only',station_api='unverified'}
  if target.kind~='http'or target.vendor~='h3c-magic'or type(io)~='table'or type(io.http_raw)~='function'then return out end
  local body=io.http_raw(target,'GET','/',{},nil,65536)
  out.diagnostics.web_reachable=type(body)=='string'
  -- A login page is never evidence of associated wireless clients or backhaul.
  return out
 end
end
