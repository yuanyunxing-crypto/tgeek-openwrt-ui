import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="315be94ffe4bec5c134c8917134d98ea2bfa8d3c"
allowed=set(["native-ui/packages/luci-app-tgeek-ui/root/usr/share/tgeek-ui/catalog.tsv","native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/apps.js","native-ui/tests/check.py","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/frpc-catalog-boundary.py","native-ui/UI-FEATURE-1.2.13.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
p="native-ui/packages/luci-app-tgeek-ui/root/usr/share/tgeek-ui/catalog.tsv"
assert (root/p).read_text()==git("show",base+":"+p).rstrip()+"\nfrpc|official|frpc luci-app-frpc|luci-i18n-frpc-zh-cn|-|FRPC\n"
p="native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/apps.js"
assert (root/p).read_text()==git("show",base+":"+p).replace("sqm:/sqm/i,terminal:","sqm:/sqm/i,frpc:/(?:^|\\/)frpc(?:\\/|$)/i,terminal:").replace("const names={","const names={frpc:tr('FRPC 内网穿透','FRPC Remote Access'),").replace("'oaf','sqm']","'oaf','sqm','frpc']")
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.12","1.2.13"),p
print("FRPC official catalog-only boundary passed")
