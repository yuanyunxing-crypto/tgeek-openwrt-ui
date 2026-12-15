return function(root)
 local linksys=dofile(root..'/providers/linksys.lua')(root)
 local asus=dofile(root..'/providers/asus.lua')(root)
 return function(target,now,io)
  if type(io)~='table'or type(io.http_raw)~='function'then return nil end
  local page=io.http_raw(target,'GET','/Main_Login.asp',{},nil,131072)
  local lower=type(page)=='string'and page:lower()or ''
  if lower:find('asus',1,true)and(lower:find('login_authorization',1,true)or lower:find('asusrouter',1,true))then
   return asus(target,now,io)
  end
  return linksys(target,now,io)
 end
end
