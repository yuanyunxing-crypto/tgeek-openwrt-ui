"""Ensure the V1.2.0 native forms upgrade touches only explicitly allowed files."""
import pathlib, re, subprocess
root=pathlib.Path(__file__).resolve().parents[2]
base="4d286a616caf4827bb96205df238b030bbb3f13a"
theme="native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/"
allowed={theme+"cascade.css",theme+"native-forms.css",
 "native-ui/tools/build-native.py",
 "native-ui/packages/luci-app-tgeek-ui/Makefile",
 "native-ui/packages/luci-theme-tgeek/Makefile",
 ".github/workflows/tgeek-native-ui.yml",
 "native-ui/tests/native-forms-boundary.py",
 "native-ui/UI-FEATURE-1.2.0.md"}
def git(*args):
 return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed, changed-allowed
for p in ("native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"):
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.1.9","1.2.0"), p
assert (root/(theme+"cascade.css")).read_text()==git("show",base+":"+theme+"cascade.css").replace('@import url("../bootstrap/cascade.css");','@import url("../bootstrap/cascade.css");\n@import url("native-forms.css");')
css=(root/(theme+"native-forms.css")).read_text()
css=re.sub(r"/\*.*?\*/","",css,flags=re.S)
scope="body.tgeek-ready:is([data-page=\"admin-network-network\"],[data-page=\"admin-network-routes\"],[data-page=\"admin-network-dhcp\"],[data-page=\"admin-network-dns\"],[data-page=\"admin-network-firewall\"],[data-page^=\"admin-network-firewall-\"]) #maincontent"
allowed_props=set("border-bottom-color background border-color border-bottom border-radius box-shadow color text-shadow font-weight line-height border-top-color padding-top padding-bottom".split())
for m in re.finditer(r"([^{}]+)\{([^{}]*)\}",css):
 selector,decl=m.groups()
 assert selector.strip().startswith(scope),selector
 for part in decl.split(";"):
  if part.strip():
   prop,value=part.split(":",1)
   assert prop.strip() in allowed_props,prop
   assert "!important" not in value and "url(" not in value,value
assert not re.search(r"\b(?:display|visibility|opacity|pointer-events|position|overflow|content|z-index)\s*:",css)
print("Native forms boundary passed: no native logic changes.")
