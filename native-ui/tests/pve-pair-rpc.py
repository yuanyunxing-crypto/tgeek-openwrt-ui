from pathlib import Path
import runpy,sys,io,json,subprocess,unittest.mock as mock
root=Path(__file__).resolve().parents[2]
p=root/"native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/rpcd/tgeek-pve-pair"
m=runpy.run_path(str(p),run_name="test")
g=m["pair"].__globals__
# A complete JSON request must return before EOF.
class OpenPipe(io.StringIO):
 def read(self,n=-1):
  x=super().read(n)
  assert x, "read waited for EOF"
  return x
with mock.patch.object(sys,"stdin",OpenPipe('{"code":"","host":"192.168.2.254","port":"18765","token":null}')):
 assert m["read_request"]()["token"] is None
assert m["eligible"]("physical") is False
assert m["eligible"]("physical_or_unknown") is False
assert m["eligible"]("qemu_candidate") is True
g["environment"]=lambda:"qemu_candidate"
for data in [None,{"code":"invalid"},{"host":"bad","port":"18765","token":"A"*43}]:
 try:m["pair"](data)
 except m["PairError"] as e:assert e.stage=="input"
 else:raise AssertionError("invalid input accepted")
# Existing sample path, identity logic and ACL are kept.
base="aceb3068643835a3833047ece563918088249b71"
def old(path):return subprocess.check_output(["git","show",base+":"+path],cwd=root).decode()
s=p.read_text();prior=old("native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/rpcd/tgeek-pve-pair")
assert s[s.index("def sample():"):s.index("class PairError")]==prior[prior.index("def sample():"):prior.index("def pair(data):")]
assert s[s.index("        def local_read"):s.index("        if len(matches)")]==prior[prior.index("        def local_read"):prior.index("        if len(matches)")]
acl="native-ui/packages/luci-app-tgeek-ui/root/usr/share/rpcd/acl.d/tgeek-pve-pair.json"
assert (root/acl).read_text()==old(acl)
allowed=set(["native-ui/packages/luci-app-tgeek-ui/root/usr/libexec/rpcd/tgeek-pve-pair","native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/tgeek-ui/pve-settings.js",".github/workflows/tgeek-native-ui.yml","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile","native-ui/tests/pve-settings.py","native-ui/tests/pve-pair-rpc.py","native-ui/UI-FIX-1.2.19.md"])
changed=set(subprocess.check_output(["git","diff","--name-only",base,"HEAD"],cwd=root,text=True).splitlines())
assert changed<=allowed,changed-allowed
print("PVE RPC framing, validation, sample and scope checks passed")
