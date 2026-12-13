import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="4468aaab2b8d9c1d84f80f46ee0b67aeed82a43d"
allowed=set(["native-ui/tests/check.py","native-ui/tools/prepare-panel.py","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/topology-zoom.js","native-ui/tests/device-warm-read.js","native-ui/tests/device-warm-boundary.py","native-ui/UI-FIX-1.2.9.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.8","1.2.9"),p
print("Device warm read and zoom boundary passed")
