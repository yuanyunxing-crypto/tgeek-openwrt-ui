local M={}
-- Dependencies injected; no network or filesystem access in the core.
function M.new(root,targets,adapters)
 local N=dofile(root..'/normalizer.lua')
 local S=dofile(root..'/scheduler.lua')
 local C=dofile(root..'/cache.lua')
 local T=dofile(root..'/state-machine.lua')
 local R=dofile(root..'/recovery.lua')
 local slots={}
 for _,t in ipairs(targets)do
  assert(type(t.id)=='string' and not slots[t.id],'unique configured target required')
  slots[t.id]={target=t,policy=S.policy(t)}
 end
 local engine={slots=slots}
 function engine:due(now)
  local ids={};for id,s in pairs(slots)do if S.due(s,now)then ids[#ids+1]=id end end;table.sort(ids);return ids
 end
 function engine:collect(id,now)
  local s=slots[id];if not s or not S.due(s,now) then return false end
  local adapter=adapters[s.target.vendor]
  local ok,raw=false,nil
  if type(adapter)=='function' then ok,raw=pcall(adapter,s.target,now)end
  local snap=N.snapshot(s.target,ok and raw or nil,now)
  local accepted=C.accept(s,snap)
  S.finish(s,accepted,now,s.policy);C.prune(s,now,86400)
  return accepted
 end
 function engine:resolve(activity,now)return T.resolve(slots,activity,now)end
 function engine:export(now)return R.export(slots,now)end
 function engine:restore(record,now)R.restore(slots,record,now,N)end
 return engine
end
return M
