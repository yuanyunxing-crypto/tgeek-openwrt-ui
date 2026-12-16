local M={}
function M.export(slots,now)
 local rows,latest={},{}
 -- Only persist the newest unambiguous relationship for each client.
 -- A newer wired observation, disconnect or equally timed conflict blocks
 -- recovery of a superseded wireless parent, regardless of vendor.
 local function add(id,r)
  if type(r.at)~='number' or r.at>now or now-r.at>86400 then return end
  local e=latest[r.mac]
  if not e or r.at>e.at then
   latest[r.mac]={at=r.at,medium=r.medium,ap=r.ap,target=id}
  elseif r.at==e.at then
   if e.medium~=r.medium or e.ap~=r.ap then e.conflict=true end
   if id<e.target then e.target=id end
  end
 end
 for id,s in pairs(slots)do
  for _,r in pairs(s.current or {})do add(id,r)end
  for _,r in pairs(s.history or {})do add(id,r)end
  for mac,r in pairs(s.disconnects or {})do add(id,{mac=mac,at=r.at,medium='disconnected'})end
 end
 for mac,r in pairs(latest)do
  if not r.conflict and r.medium=='wireless' and r.ap then
   rows[#rows+1]={target=r.target,mac=mac,ap=r.ap,at=r.at,medium='wireless'}
  end
 end
 table.sort(rows,function(a,b)if a.at==b.at then if a.mac==b.mac then return a.target<b.target end return a.mac<b.mac end return a.at>b.at end)
 while #rows>192 do table.remove(rows)end
 return {version=2,saved_at=now,rows=rows}
end
function M.restore(slots,record,now,normalize)
 if type(record)~='table'or record.version~=2 or type(record.saved_at)~='number'or record.saved_at>now or now-record.saved_at>86400 then return false end
 for i,r in ipairs(type(record.rows)=='table'and record.rows or {})do if i>192 then break end
  if type(r)=='table'and slots[r.target]and normalize.mac(r.mac)==r.mac and type(r.ap)=='string'and #r.ap<=96 and type(r.at)=='number'and r.at<=now and now-r.at<=86400 then
   local s=slots[r.target];s.history=s.history or {};s.history[r.mac..'|'..r.ap]={mac=r.mac,ap=r.ap,medium='wireless',at=r.at,target=r.target,source='restored-history'}
  end
 end
 return true
end
return M
