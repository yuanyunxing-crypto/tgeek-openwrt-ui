import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="5cf0def65c5d85998f442eb3623575ec405eb73c"
allowed=set(["native-ui/packages/luci-theme-tgeek/ucode/template/themes/tgeek/header.ut","native-ui/packages/luci-theme-tgeek/ucode/template/themes/tgeek/footer.ut","native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/navigation.js","native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/cascade.css","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/guest-navigation.js","native-ui/tests/guest-navigation-boundary.py","native-ui/UI-FIX-1.2.14.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.13","1.2.14"),p
print("Guest navigation theme-only scope passed")
