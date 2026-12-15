local M={}
function M.accept(slot,snapshot)
 if snapshot.status=='unavailable' then return false end
 if slot.snapshot and snapshot.at<slot.snapshot.at then return false end
 -- Empty or partial inventories cannot delete prior associations. Preserve
 -- original timestamps; never renew historical rows from the polling clock.
 local rows={}
 local function add(r)
  local k=r.mac..'|'..r.medium..'|'..(r.ap or '')..'|'..(r.bssid or '')
  if not rows[k] or rows[k].at<=r.at then rows[k]=r end
 end
 if slot.snapshot then for _,r in ipairs(slot.snapshot.rows)do
  -- Keep previous rows separately as history, never as fresh membership.
  if not slot.history then slot.history={} end
  local k=r.mac..'|'..(r.ap or '')
  if not slot.history[k] or slot.history[k].at<r.at then slot.history[k]=r end
 end end
 for _,r in ipairs(snapshot.rows)do add(r)end
 snapshot.rows={};for _,r in pairs(rows)do snapshot.rows[#snapshot.rows+1]=r end
 slot.snapshot=snapshot
 return true
end
function M.prune(slot,now,ttl)
 local kept={}
 for k,r in pairs(slot.history or {})do if r.at<=now and now-r.at<=ttl then kept[#kept+1]={k=k,r=r}end end
 table.sort(kept,function(a,b)if a.r.at==b.r.at then return a.k<b.k end return a.r.at>b.r.at end)
 slot.history={}
 for i=1,math.min(192,#kept)do slot.history[kept[i].k]=kept[i].r end
end
return M
