from pathlib import Path
import re

root=Path(__file__).resolve().parents[2]
script=(root/"TGEEK-UI-1.2.28-Rollback.sh").read_text()
doc=(root/"TGEEK-UI-1.2.28-Install.md").read_text()

for token in (
    "release/v1.2.27",
    "luci-theme-tgeek_1.2.27-1_all.ipk",
    "luci-app-tgeek-ui_1.2.27-1_all.ipk",
    "luci-theme-tgeek-1.2.27-r1.apk",
    "luci-app-tgeek-ui-1.2.27-r1.apk",
    "sha256sum -c -",
    "apk verify",
    "apk del luci-app-tgeek-ui luci-theme-tgeek",
    "opkg install --force-downgrade",
    "uci set luci.main.mediaurlbase",
):
    assert token in script, token

for forbidden in (
    "/etc/config/network",
    "/etc/config/firewall",
    "uci set network.",
    "uci set firewall.",
    "/etc/init.d/network",
    "ifdown ",
    "ifup ",
    "reboot",
    "apk add --force-downgrade",
):
    assert forbidden not in script, forbidden

assert "TGEEK-UI-1.2.28-Rollback.sh" in doc
assert "不会执行 `apk update`/`opkg update`" in doc
assert "/root/tgeek-ui-1.2.28-preupgrade-" in doc
assert "最近有效无线关联历史" in doc
assert "历史数据不代表当前在线" in doc
assert "不会重启 network" in doc
print("PASS: rollback is package-only, checksum/signature verified, and does not alter network/firewall/PVE")
