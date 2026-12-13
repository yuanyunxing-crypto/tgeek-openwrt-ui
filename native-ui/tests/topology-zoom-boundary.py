import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="336d1f286dacd18176c236eb34ca092255492140"
allowed=set(["native-ui/tools/prepare-panel.py","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/topology-zoom-boundary.py","native-ui/tests/topology-zoom.js","native-ui/UI-FIX-1.2.8.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.7","1.2.8"),p
print("Topology zoom presentation boundary passed")
