import json,re,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="84093637c92c20e7fa96e6456ed9ba06e1cb057a"
p="native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js"
allowed=set(["native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/mobile-two-column.py","native-ui/UI-FIX-1.2.4.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
old=git("show",base+":"+p)
new=(root/p).read_text()
pattern=r"^const mobileLogicalCss=.*;$"
assert re.sub(pattern,"",old,flags=re.M)==re.sub(pattern,"",new,flags=re.M)
css=json.loads(re.search(r"^const mobileLogicalCss=(.*);$",new,re.M).group(1))
assert css.startswith("@media(max-width:900px){")
for token in ("repeat(2,minmax(0,1fr))","grid-column:1/-1","overflow-wrap:anywhere","flex-wrap:wrap!important","grid-area:name"):
 assert token in css,token
print("Mobile two-column presentation boundary passed")
