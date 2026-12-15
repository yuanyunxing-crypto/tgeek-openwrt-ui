return function(root)
 local parse=dofile(root..'/adapters/h3c.lua')(root)
 return function(target,now,io)
  if type(io)~='table'then return nil end
  if target.kind=='snmp'and type(io.snmp_walk)=='function'then
   local result=io.snmp_walk(target,'.1.3.6.1.4.1.25506.2.75.3.1.1.1.5',3)
   if type(result)~='table'or result.ok~=true then return nil end
   return parse.snmp(result.body or '',now,result)
  end
  if target.kind=='ssh'and type(io.ssh_exec)=='function'then
   local result=io.ssh_exec(target,'display wlan client',5)
   if type(result)~='table'or result.ok~=true then return nil end
   return parse.cli(result.body or '',now)
  end
  return nil
 end
end
