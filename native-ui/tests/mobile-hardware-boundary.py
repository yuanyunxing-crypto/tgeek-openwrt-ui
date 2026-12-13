import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="caf1263209539b6070c3ad37ab02c42b3808e08e"
allowed=set(["native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/cascade.css","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/mobile-hardware-boundary.py","native-ui/UI-FIX-1.2.5.md"])
def git(*args):return subprocess.check_output(["git",*args],cwd=root,text=True)
changed=set(git("diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml").splitlines())
assert changed<=allowed,changed-allowed
p="native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/cascade.css"
old=git("show",base+":"+p)
new=(root/p).read_text()
assert new==old+"\n/* Mobile system overview: three local hardware metrics, no PVE or collector changes. */\n@media(max-width:900px){\n body.tgeek-ready .tgeek-monitor-hardware .tgeek-panel .tgeek-overview-columns .tgeek-local-cpu-metrics{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:5px!important}\n body.tgeek-ready .tgeek-monitor-hardware .tgeek-panel .tgeek-overview-columns .tgeek-local-cpu-metrics>.tgeek-card{grid-column:auto!important;min-width:0!important;max-width:100%;box-sizing:border-box;padding:7px 5px!important;gap:4px!important}\n body.tgeek-ready .tgeek-monitor-hardware .tgeek-panel .tgeek-local-cpu-metrics>.tgeek-card small{font-size:11px!important;line-height:1.4;overflow-wrap:anywhere}\n body.tgeek-ready .tgeek-monitor-hardware .tgeek-panel .tgeek-local-cpu-metrics>.tgeek-card strong{font-size:clamp(14px,4.2vw,20px)!important;line-height:1.3;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}\n}\n"
for p in ["native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile"]:
 assert (root/p).read_text()==git("show",base+":"+p).replace("1.2.4","1.2.5"),p
print("Mobile hardware CSS-only boundary passed")
