import runpy,json
from pathlib import Path
p=Path(__file__).resolve().parents[1]/"packages/luci-app-tgeek-ui/root/usr/libexec/tgeek-switch-rates.py"
m=runpy.run_path(str(p))
IF,X,MAP,FDB,QFDB=(m[k] for k in ("IF","X","MAP","FDB","QFDB"))
mac="02:00:00:00:00:01"
assert not m["normalize"](b'[]')
cfg=[dict(address="192.168.1.2",community="public",terminal_ports=["eth1"],enabled=True)]
assert len(m["normalize"](json.dumps(cfg)))==1
cfg[0]["terminal_ports"]=[]
assert len(m["normalize"](json.dumps(cfg)))==1
cfg[0]["terminal_ports"]=["eth1"];cfg[0]["community"]="a\nbad"
assert not m["normalize"](json.dumps(cfg))
assert m["parse_walk"](b".1.2.3.4 = Counter64: 90071992547409999\n",".1.2.3")[".1.2.3.4"]=="Counter64: 90071992547409999"
assert m["number"]("Counter64: 90071992547409999","Counter64")==90071992547409999
ift={IF+".2.101":"STRING: eth1",IF+".3.101":"INTEGER: 6",IF+".8.101":"INTEGER: 1",IF+".9.101":"Timeticks: 100"}
xt={X+".1.101":"STRING: eth1",X+".6.101":"Counter64: 90071992547409999",X+".10.101":"Counter64: 90071992547410000",X+".15.101":"Gauge32: 2500",X+".19.101":"Timeticks: 0"}
bridge={MAP+".4":"INTEGER: 101"}
suffix="2.0.0.0.0.1"
fdb={FDB+".2."+suffix:"INTEGER: 4",FDB+".3."+suffix:"INTEGER: 3"}
qfdb={QFDB+".2.8."+suffix:"INTEGER: 4",QFDB+".3.8."+suffix:"INTEGER: 3"}
def candidate(f=fdb,q=qfdb,w={"eth1"},bm=set(),bp=set()):
 return m["candidates"]("192.168.1.2",w,ift,xt,bridge,f,q,10000,20,bm,bp)
rows=candidate();key="192.168.1.2/101";old=rows[key]
assert old["mac"]==mac
auto=m["candidates"]("192.168.1.2",set(),ift,xt,bridge,fdb,qfdb,10000,20,set(),set(),{mac})
assert auto[key]["scope"]=="candidate"
assert old["scope"]=="confirmed"
assert not m["candidates"]("192.168.1.2",set(),ift,xt,bridge,fdb,qfdb,10000,20,{mac},set(),{mac})
assert not m["candidates"]("192.168.1.2",set(),ift,xt,bridge,fdb,qfdb,10000,20,set(),{key},{mac})
assert not m["candidates"]("192.168.1.2",set(),ift,xt,bridge,fdb,qfdb,10000,20,set(),set(),set())
assert not candidate(w={"4"}) # bridge port is not ifIndex
assert not candidate(bm={mac})
assert not candidate(bp={key})
extra={**fdb,FDB+".2.2.0.0.0.0.2":"INTEGER: 4",FDB+".3.2.0.0.0.0.2":"INTEGER: 3"}
assert not candidate(f=extra)
assert not m["unique_rows"]({key:old,"192.168.1.3/7":old})
new=dict(old,rx=old["rx"]+1000,tx=old["tx"]+2000,clock=11000,at=30)
assert m["rate"](old,new)==(200,100,10)
for change in (dict(rx=1),dict(mac="02:00:00:00:00:02"),dict(disc=2),dict(change=110),dict(clock=10),dict(speed=1000),dict(at=100),dict(rx=old["rx"]+10**12)):
 assert m["rate"](old,{**new,**change}) is None
try:m["fdb_members"]([(FDB,{FDB+".2."+suffix:"INTEGER: 4"})],{4:101})
except m["Unavailable"]:pass
else:raise AssertionError("partial FDB accepted")
xt[X+".6.101"]="Counter32: 500"
assert not candidate()
print("Switch opt-in, exact Counter64, FDB uniqueness, mapping, direction and reset tests passed")

assert m["walk_once"] and m["walk"]

# Reported firmware: zero ifHighSpeed, with or without valid ifSpeed.
xt[X+".6.101"]="Counter64: 90071992547409999"
xt[X+".15.101"]="Gauge32: 0"
ift[IF+".5.101"]="Gauge32: 1000000000"
assert candidate()[key]["speed"]==1000
ift[IF+".5.101"]="Gauge32: 0"
unknown=candidate()[key]
assert unknown["speed"]==0
assert m["rate"](unknown,dict(unknown,rx=unknown["rx"]+1000,tx=unknown["tx"]+2000,clock=11000,at=30))==(200,100,10)
flat={QFDB+".2."+suffix:"INTEGER: 4",QFDB+".3."+suffix:"INTEGER: 3"}
assert candidate(q=flat)[key]["mac"]==mac
try:candidate(q={**flat,QFDB+".2."+suffix:"INTEGER: 5"})
except m["Unavailable"]:pass
else:raise AssertionError("conflicting flat Q-FDB accepted")
print("Zero ifHighSpeed and corroborated nonstandard Q-FDB fixtures passed")
