import runpy,sys,subprocess,json
from unittest.mock import patch
from pathlib import Path
root=Path(__file__).resolve().parents[2]
m=runpy.run_path(str(root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/tgeek-mosdns-releases.py"))
g=m["resolve"].__globals__
def release(tag,preview=False,digest="sha256:"+"a"*64):
 name="TGEEK-MosDNS-"+tag[1:]+".tar.gz"
 return dict(tag_name=tag,prerelease=preview,draft=False,assets=[dict(name=name,browser_download_url="https://github.com/"+m["REPO"]+"/releases/download/"+tag+"/"+name,state="uploaded",digest=digest,size=60000)])
local=m["local_rows"]()
assert len(local)==3
assert m["select"](local,"stable")["tag"]=="v2.2.3"
assert m["select"](local,"v2.2.4-r3-rc2")["preview"]
assert m["select"](local,"v2.2.4-r2")["preview"]
assert m["select"](local,"v9.9.9") is None
rows=m["candidates"]([release("v3.0.1-rc1",False),release("v3.0.0"),release("v3.0.2",digest="")])
assert len(rows)==2 and rows[0]["preview"]
assert m["select"](rows,"stable")["tag"]=="v3.0.0"
bad=release("v3.0.2");bad["assets"][0]["browser_download_url"]="https://example.org/evil"
assert not m["candidates"]([bad])
assert not m["candidates"]([release("v2.2.3")])
def response(data,status=200,rc=0):
 return subprocess.CompletedProcess([],rc,stdout=json.dumps(data).encode()+b"\n"+str(status).encode(),stderr=b"")
with patch.object(g["subprocess"],"run",return_value=response([release("v3.0.0")])):
 assert m["resolve"]()["source"]=="online"
for ret in (response([],403),response([],429),response([],200),response([],200,28),response([],200,6)):
 with patch.object(g["subprocess"],"run",return_value=ret):
  info=m["resolve"]();assert info["source"]=="local" and info["rows"]==local and info["reason"]
with patch.object(g["subprocess"],"run",side_effect=subprocess.TimeoutExpired("curl",12)):
 assert m["resolve"]()["source"]=="local"
with patch.object(g["subprocess"],"run",side_effect=FileNotFoundError()):
 assert m["resolve"]()["source"]=="local"
s=(root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/tgeek-ui-apps").read_text()
assert 'asset "$branch" "$MOSDNS_RELEASE"' in s and 'Verified, staged only' in s
assert 'sha256sum "$dest/$fname.part"' in s
print("MosDNS online/offline, stable/RC selection, pinned digest, timeout, HTTP and staging checks passed")
