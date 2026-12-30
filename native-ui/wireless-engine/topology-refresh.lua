-- Pure event coalescer for the existing asynchronous topology collector.
local M={}
function M.new()
 local lease,associations,pending,first,last=nil,nil,nil,nil,nil
 local initialized=false
 return function(now,newLease,newAssociations,locked)
  if pending and now<pending then pending=now;first=now end
  if last and now<last then last=nil end
  local changed=initialized and (newLease~=lease or newAssociations~=associations)
  if changed then pending=now;first=first or now end
  lease=newLease;associations=newAssociations;initialized=true
  if pending and (now-pending>=5 or now-first>=15)
   and (not last or now-last>=30) and not locked then
   last=now;pending=nil;first=nil
   return true
  end
  return false
 end
end
return M
