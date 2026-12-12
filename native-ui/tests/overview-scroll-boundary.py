import subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base="1cc7b4f7207923bc863c779de1169573f99df695"
allowed={"native-ui/tools/prepare-panel.py","native-ui/tests/flow-scroll.js","native-ui/tools/build-native.py","native-ui/packages/luci-app-tgeek-ui/Makefile","native-ui/packages/luci-theme-tgeek/Makefile",".github/workflows/tgeek-native-ui.yml","native-ui/tests/overview-scroll-boundary.py","native-ui/UI-FIX-1.2.1.md"}
changed=set(subprocess.check_output(["git","diff","--name-only",base,"HEAD","--","native-ui",".github/workflows/tgeek-native-ui.yml"],cwd=root,text=True).splitlines())
assert changed<=allowed,changed-allowed
print("Overview-only patch boundary passed")
