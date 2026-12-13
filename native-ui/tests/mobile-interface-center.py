import json,re,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="ed03743a728d84877de24aabcebaa3067db02e26"
p="native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js"
allowed=set(["native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/mobile-interface-center.py","native-ui/UI-FIX-1.2.6.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
old=git("show",base+":"+p)
new=(root/p).read_text()
pattern=r"^const mobileLogicalCss=.*;$"
assert re.sub(pattern,"",old,flags=re.M)==re.sub(pattern,"",new,flags=re.M)
css=json.loads(re.search(r"^const mobileLogicalCss=(.*);$",new,re.M).group(1))
for token in ("repeat(2,minmax(0,1fr))","grid-template-columns:max-content minmax(0,max-content)","justify-content:center!important","text-align:center;align-self:center;justify-self:center","grid-column:1/-1"):
 assert token in css,token
print("Mobile interface centered heading boundary passed")
