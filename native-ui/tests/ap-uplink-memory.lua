local M=dofile(arg[1])
local function snap(t,p,kind)
 local i={mac='02:00:00:00:00:01'}
 if kind=='fdb' then i.ap_uplink_port=p;i.ap_uplink_fdb=true;i.ap_uplink_fdb_at=t end
 if kind=='inferred' then i.ap_uplink_port=p;i.ap_uplink_inferred=true;i.ap_uplink_inferred_at=t;i.ap_uplink_candidate_samples=2 end
 local ap={id='ap',kind='wifi',parent=p,link=kind=='fdb' and 'learned' or kind=='inferred' and 'inference' or 'membership',info=i,state='sampled'}
 return {sampled_at=t,nodes={{id='router',kind='router',info={}},{id='lan',parent='router',kind='interface',info={}},{id='sw',parent='lan',kind='switch',info={}},{id='ge4',parent='sw',kind='switch_port',info={}},{id='ge8',parent='sw',kind='switch_port',info={}},ap}},ap
end
local a,x=snap(100,'ge4','fdb');M.rememberApUplinks(a,nil);assert(x.info.last_ap_uplink_port=='ge4')
local b,y=snap(120,'lan');M.rememberApUplinks(b,a);assert(y.parent=='ge4' and y.link=='remembered' and y.info.last_ap_uplink_at==100 and y.state=='sampled')
local c,z=snap(140,'ge8','inferred');M.rememberApUplinks(c,b);assert(z.parent=='ge8' and z.info.last_ap_uplink_at==140)
local d,w=snap(160,'ge8','fdb');M.rememberApUplinks(d,c);assert(w.parent=='ge8' and w.info.last_ap_uplink_at==160)
local e,v=snap(180,'lan');v.info.manual_parent='ge4';M.rememberApUplinks(e,d);assert(v.parent=='lan' and not v.info.ap_uplink_remembered)
local f,u=snap(200,'lan');u.info.mac='02:00:00:00:00:02';M.rememberApUplinks(f,d);assert(u.parent=='lan')
local g,q=snap(220,'lan');table.remove(g.nodes,5);M.rememberApUplinks(g,d);assert(q.parent=='lan' and q.info.last_ap_uplink_port=='ge8')
local h,k=snap(240,'lan');M.rememberApUplinks(h,g);assert(k.parent=='ge8')
local j,l=snap(260,'lan');j.nodes[#j.nodes+1]={id='mesh',kind='wifi',parent='lan',info={mac='02:00:00:00:00:03'}};l.parent='mesh';l.link='wireless';l.info.backhaul=true;l.info.sampled_at=260;M.rememberApUplinks(j,h);assert(l.parent=='mesh')
print('AP uplink history, evidence priority, identity and manual boundary passed')
