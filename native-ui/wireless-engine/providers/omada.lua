return function(root)
 local parse=dofile(root..'/adapters/omada.lua')(root)
 return function(target,now,io)
  if type(io)~='table'or type(io.http)~='function'then return nil end
  local body=require('luci.jsonc').stringify({omadacId=target.controller_id,client_id=target.username,client_secret=target.password})
  local login=io.http(target,'POST','/openapi/authorize/token?grant_type=client_credentials',{'Content-Type: application/json'},body,65536)
  local result=type(login)=='table'and login.result
  local token=type(result)=='table'and result.accessToken
  if type(token)~='string'or #token>2048 or not token:match('^[%w._~+/%-=]+$')then return nil end
  local headers={'Authorization: AccessToken='..token};local base='/openapi/v1/'..target.controller_id..'/sites/'..target.site_id..'/clients?pageSize=50&page='
  local first=io.http(target,'GET',base..'1',headers,nil,262144)
  if type(first)~='table'or first.errorCode~=0 then return nil end
  local page=first;local data=type(first.result)=='table'and first.result.data
  local total=type(first.result)=='table'and tonumber(first.result.totalRows)
  if type(data)=='table'and ((total and total>#data)or(not total and #data==50))then
   local second=io.http(target,'GET',base..'2',headers,nil,262144)
   if type(second)=='table'and second.errorCode==0 and type(second.result)=='table'and type(second.result.data)=='table'then
    local merged={};for _,v in ipairs(data)do merged[#merged+1]=v end;for _,v in ipairs(second.result.data)do merged[#merged+1]=v end
    page={errorCode=0,result={data=merged,totalRows=total or #merged},truncated=total and total>#merged or false}
   else page.truncated=true end
  end
  return parse.parse(page,now)
 end
end
