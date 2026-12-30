local M=dofile(arg[1])
local function snap(at,parent,state,evidence)
 local info={mac='02:00:00:00:00:01'}
 if evidence then info.ap_uplink_port='ge4';info.ap_uplink_fdb=true;info.ap_uplink_fdb_at=at end
 local ap={id='ap',kind='wifi',parent=parent,link=evidence and 'learned' or 'membership',info=info}
 return {sampled_at=at,nodes={{id='router',kind='router',info={}},{id='sw',parent='router',kind='switch',info={}},{id='ge4',parent='sw',kind='switch_port',state=state,info={}},ap}},ap
end
local previous=select(1,snap(100,'ge4','up',true))
M.rememberApUplinks(previous,nil)
local current,ap=snap(120,'router','down')
M.rememberApUplinks(current,previous)
assert(ap.parent=='router' and not ap.info.ap_uplink_remembered)
assert(ap.info.last_ap_uplink_port=='ge4')
current,ap=snap(100+2592001,'router','up')
M.rememberApUplinks(current,previous)
assert(ap.parent=='router' and not ap.info.ap_uplink_remembered)
assert(not ap.info.last_ap_uplink_port)
current,ap=snap(100+2592000,'router','up')
M.rememberApUplinks(current,previous)
assert(ap.parent=='ge4' and ap.link=='remembered')
print('AP remembered placement expiry and explicit port down passed')
