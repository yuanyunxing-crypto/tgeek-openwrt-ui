import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="6b74b742334aec431174c0c3d29ce4bf8f6eafae"
allowed=set(["native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/cascade.css","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/mobile-menu-color.py","native-ui/UI-FIX-1.2.7.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
p="native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/cascade.css"
assert (root/p).read_text()==git("show",base+":"+p)+"\n/* Mobile drawer: neutralize Bootstrap's dark gradient on touch/hover. */\n@media(max-width:900px){\n body.tgeek-ready.tg-drawer-open>header #topmenu a{background:transparent!important;background-image:none!important;box-shadow:none!important;border-radius:4px;text-shadow:none}\n body.tgeek-ready.tg-drawer-open>header #topmenu a:is(:hover,:focus-visible,:active,.tgeek-current),body.tgeek-ready.tg-drawer-open>header #topmenu .active>a{background:var(--tg-selected)!important;background-image:none!important;color:var(--primary-color-high)!important;box-shadow:none!important;text-decoration:none}\n}\n"
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.6","1.2.7"),p
print("Mobile menu CSS-only boundary passed")
