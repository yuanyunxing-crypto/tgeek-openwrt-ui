import runpy
from pathlib import Path
root=Path(__file__).resolve().parents[2]
m=runpy.run_path(str(root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/tgeek-mosdns-releases.py"))
def release(tag,preview=False,digest="sha256:"+"a"*64):
 name="TGEEK-MosDNS-"+tag[1:]+".tar.gz"
 return dict(tag_name=tag,prerelease=preview,draft=False,assets=[dict(name=name,browser_download_url="https://github.com/"+m["REPO"]+"/releases/download/"+tag+"/"+name,state="uploaded",digest=digest,size=60000)])
rows=m["candidates"]([release("v2.2.4-r3-rc2",True),release("v2.2.3"),release("v2.2.2",digest="")])
assert len(rows)==2
assert m["select"](rows,"stable")["tag"]=="v2.2.3"
assert m["select"](rows,"v2.2.4-r3-rc2")["preview"]
assert m["select"](rows,"v2.2.2") is None
bad=release("v2.2.5");bad["assets"][0]["browser_download_url"]="https://example.org/evil"
assert not m["candidates"]([bad])
s=(root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/tgeek-ui-apps").read_text()
assert 'asset "$branch" "$MOSDNS_RELEASE"' in s and 'Verified, staged only' in s
assert 'sha256sum "$dest/$fname.part"' in s
print("MosDNS release discovery, stable/RC selection, digest and staging checks passed")
