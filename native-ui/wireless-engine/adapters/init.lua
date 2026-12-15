local M={}
function M.new(root)
 local out={}
 local specs={linksys='linksys',asus='asus',xiaomi='xiaomi',omada='omada',['h3c-snmp']='h3c',['h3c-ssh']='h3c',['ruijie-ssh']='ruijie'}
 for vendor,file in pairs(specs)do
  local module=dofile(root..'/adapters/'..file..'.lua')(root)
  if vendor=='h3c-snmp'then out[vendor]=function(t,now,response)return module.snmp(response.body,now,response)end
  elseif vendor=='h3c-ssh'then out[vendor]=function(t,now,response)return module.cli(response.body,now)end
  elseif vendor=='ruijie-ssh'then out[vendor]=function(t,now,response)return module.cli(response.body,now)end
  elseif vendor=='linksys'then out[vendor]=function(t,now,response)return module.parse(response.devices,response.backhaul,now,t.address)end
  elseif vendor=='asus'then out[vendor]=function(t,now,response)return module.parse(response.nodes,response.clients,now)end
  elseif vendor=='xiaomi'then out[vendor]=function(t,now,response)return module.parse(response.devices,response.info,now,response.status)end
  elseif vendor=='omada'then out[vendor]=function(t,now,response)return module.parse(response.page,now)end end
 end
 return out
end
return M
