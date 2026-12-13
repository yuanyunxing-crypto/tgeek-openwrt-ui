import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="c82a01ea9932e2e17248d460f55bc6a6147b82e4"
allowed=set(["native-ui/tools/prepare-panel.py","native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/mobile-port-reading.js","native-ui/tests/mobile-port-reading-boundary.py","native-ui/UI-FIX-1.2.10.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.9","1.2.10"),p
print("Mobile port reading boundary passed")
