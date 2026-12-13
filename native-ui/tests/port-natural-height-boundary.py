import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="c460f5dc6a382cd73578dab8d35c7bd6392ca9e5"
allowed=set(["native-ui/tools/prepare-panel.py","native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/mobile-port-reading.js","native-ui/tests/port-natural-height-boundary.py","native-ui/UI-FIX-1.2.11.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.10","1.2.11"),p
assert "holdPortReading" not in (root/"native-ui/tools/prepare-panel.py").read_text()
assert "--tg-port-reading-height" not in (root/"native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js").read_text()
print("Natural height presentation boundary passed")
