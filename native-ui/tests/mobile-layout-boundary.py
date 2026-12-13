import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="5d2f90852b0ec64b3a527c803de7cffbd1746e80"
allowed=["native-ui/tools/prepare-panel.py","native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/ports.js","native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/cascade.css","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/flow-scroll.js","native-ui/tests/mobile-layout-boundary.py","native-ui/UI-FIX-1.2.2.md"]
changed=set(subprocess.check_output(["git","diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml"],cwd=root,text=True).splitlines())
assert changed<=set(allowed),changed-set(allowed)
print("Mobile presentation boundary passed")
