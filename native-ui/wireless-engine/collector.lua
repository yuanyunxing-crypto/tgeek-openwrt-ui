local M={}
function M.new(root,targets,adapters)
 local N=dofile(root..'/normalizer.lua');local S=dofile(root..'/scheduler.lua')
 local C=dofile(root..'/cache.lua');local T=dofile(root..'/state-machine.lua');local R=dofile(root..'/recovery.lua')
 local slots={}
 for _,t in ipairs(targets)do assert(type(t.id)=='string'and t.id~=''and not slots[t.id],'unique configured target required');slots[t.id]={target=t,policy=S.policy(t)}end
 local engine={slots=slots}
 function engine:due(now)local ids={};for id,s in pairs(slots)do if S.due(s,now)then ids[#ids+1]=id end end;table.sort(ids);return ids end
 function engine:collect(id,now,transport)
  local s=slots[id];if not s or not S.due(s,now)then return false end
  local adapter=adapters[s.target.vendor];local ok,raw=false,nil
  if type(adapter)=='function'then ok,raw=pcall(adapter,s.target,now,transport)end
  local snap=N.snapshot(s.target,ok and raw or nil,now);local accepted=C.accept(s,snap)
  S.finish(s,accepted,now,s.policy)
  if s.target.vendor=='h3c-magic' and ok and type(raw)=='table' and (raw.diagnostics or {}).stopped=='login-required' then
   s.next_at=now+s.policy.interval
  end
  -- At most one early retry per partial-response episode, never per client.
  if accepted and snap.status=='partial' then
   if not s.partial_retry_used and s.policy.interval>10 then
    s.next_at=now+10;s.partial_retry_used=true
   end
  elseif accepted then s.partial_retry_used=false end
  if ok and type(raw)=='table' then s.evidence=type(raw.diagnostics)=='table' and raw.diagnostics or {} end
  C.prune(s,now,86400);return accepted
 end
 function engine:resolve(activity,now)return T.resolve(slots,activity,now)end
 function engine:export(now)return R.export(slots,now)end
 function engine:restore(record,now)return R.restore(slots,record,now,N)end
 function engine:evidence() local out={};for id,s in pairs(slots)do out[id]=s.evidence or {} end;return out end
 function engine:diagnostics()
  local out={};for id,s in pairs(slots)do local n=0;for _ in pairs(s.current or {})do n=n+1 end
   out[id]={failures=s.failures or 0,last_attempt=s.last_attempt,last_success=s.last_success,next_at=s.next_at,status=s.snapshot and s.snapshot.status or 'not_collected',current_rows=n}
  end;return out
 end
 return engine
end
return M

