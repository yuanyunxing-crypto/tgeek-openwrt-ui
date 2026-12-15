#!/usr/bin/env python3
from pathlib import Path
root=Path(__file__).resolve().parents[2]
builder=(root/"native-ui/tools/build-native.py").read_text()
prepare=(root/"native-ui/tools/prepare-panel.py").read_text()
workflow=(root/".github/workflows/tgeek-native-ui.yml").read_text()
install=(root/"TGEEK-UI-1.3.0-DEV-Install.md").read_text()
rollback=(root/"TGEEK-UI-1.3.0-Rollback.sh").read_text()
engine_readme=(root/"native-ui/wireless-engine/README.md").read_text()
app_make=(root/"native-ui/packages/luci-app-tgeek-ui/Makefile").read_text()
theme_make=(root/"native-ui/packages/luci-theme-tgeek/Makefile").read_text()
assert 'VERSION=os.environ.get("TGEEK_UI_VERSION","1.3.0")' in builder
assert builder.count("verify_wireless_engine_files(")>=3
assert "usr/share/tgeek-wireless-engine/providers/auto.lua" in builder
assert "usr/share/tgeek-panel/wireless-engine-protected.sha256" in builder
assert "Wireless engine must remain disabled in package payload" in builder
assert "# V1.2.28: isolated wireless state recovery" in prepare
assert "# V1.3.0 independent wireless engine" in prepare
assert "wireless-engine-protected.sha256" in prepare
assert "topology-wireless-engine-bridge.lua" in prepare
assert "develop/v1.3.0-on-v1.2.28" in workflow
assert "TGEEK_UI_VERSION" in workflow and "'1.3.0' || '1.2.28'" in workflow
assert "develop/v1.2.28-wireless-recovery" in workflow
assert "develop/v1.3.0-on-v1.2.28" not in workflow.split("Publish verified packages to release branch",1)[-1]
assert "V1.2.28" in install and "V1.2.27" not in install
assert "release/v1.2.28" in rollback and "release/v1.2.27" not in rollback
assert "luci-app-tgeek-ui_1.2.28-1_all.ipk" in rollback
assert "luci-app-tgeek-ui-1.2.28-r1.apk" in rollback
assert "wireless-engine-enabled" in rollback
assert "V1.2.28 release" in engine_readme and "V1.2.27 baseline" not in engine_readme
assert "PKG_VERSION:=1.3.0" in app_make and "PKG_VERSION:=1.3.0" in theme_make
print("V1.3.0 baseline and V1.2.28 rollback boundary checks passed")
