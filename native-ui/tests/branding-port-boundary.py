import subprocess,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="85ac220f5c31921bff7d759d40a71c3713b5c29a"
allowed=set(["native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/mobile.css","native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js","native-ui/packages/luci-app-tgeek-ui/root/usr/share/luci/menu.d/luci-app-tgeek-ui.json","native-ui/tools/prepare-panel.py","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/branding-port-boundary.py","native-ui/UI-FIX-1.2.3.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
menu="native-ui/packages/luci-app-tgeek-ui/root/usr/share/luci/menu.d/luci-app-tgeek-ui.json"
old=json.loads(git("show",base+":"+menu));new=json.loads((root/menu).read_text())
old["admin/network/tgeek-ports"]["title"]="网络接口与流量"
assert old==new
mobile="native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/mobile.css"
assert (root/mobile).read_text().startswith(git("show",base+":"+mobile))
assert "body.tgeek-ready>header>a.brand{display:flex!important" in (root/mobile).read_text()
print("Branding and interface presentation boundary passed")
