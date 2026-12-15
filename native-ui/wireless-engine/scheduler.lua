local M={}
function M.policy(t)
 local interval=math.max(10,math.min(300,tonumber(t.interval) or 30))
 return {interval=interval,retry=math.max(2,math.min(interval,tonumber(t.retry) or 5)),fresh=math.max(interval,math.min(900,tonumber(t.fresh) or interval*3)),grace=math.max(interval,math.min(1800,tonumber(t.grace) or interval*5))}
end
function M.due(slot,now)
 return not slot or not slot.next_at or now>=slot.next_at or now<(slot.last_attempt or 0)
end
function M.finish(slot,ok,now,p)
 slot=slot or {}
 slot.last_attempt=now
 if ok then slot.failures=0;slot.last_success=now;slot.next_at=now+p.interval
 else slot.failures=(slot.failures or 0)+1;slot.next_at=now+math.min(p.interval,p.retry*2^math.min(slot.failures-1,6)) end
 return slot
end
return M
