import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="4958eea61a615287dd1848426e52f81a6a7fc7ad"
allowed=set(["native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/branding.js","native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/branding.js","native-ui/packages/luci-theme-tgeek/ucode/template/themes/tgeek/header.ut","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/brand-reset.js","native-ui/tests/brand-reset-boundary.py","native-ui/UI-FIX-1.2.12.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.11","1.2.12"),p
print("Brand reset scope passed")
