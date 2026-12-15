return function(root)
 local parse=dofile(root..'/adapters/ruijie.lua')(root)
 return function(target,now,io)
  if type(io)~='table'or type(io.ssh_exec)~='function'then return nil end
  local result=io.ssh_exec(target,'show ac-config client',5)
  if type(result)~='table'or result.ok~=true then return nil end
  return parse.cli(result.body or '',now)
 end
end
