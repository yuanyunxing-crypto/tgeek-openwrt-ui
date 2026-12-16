local M={}
function M.export(slots,now)
 local rows,seen={},{}
 local function add(id,r)
  if r.medium=='wireless'and r.ap and r.at<=now and now-r.at<=86400 then
   local k=id..'|'..r.mac..'|'..r.ap
   if not seen[k]then seen[k]=true;rows[#rows+1]={target=id,mac=r.mac,ap=r.ap,at=r.at,medium='wireless'}end
  end
 end
 for id,s in pairs(slots)do for _,r in pairs(s.current or {})do add(id,r)end;for _,r in pairs(s.history or {})do add(id,r)end end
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
