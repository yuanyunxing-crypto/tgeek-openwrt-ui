"""Static package and catalog validation; no root access or router changes."""
import json
import re
import subprocess
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PKGS = ROOT / "packages"
APP = PKGS / "luci-app-tgeek-ui"
THEME = PKGS / "luci-theme-tgeek"

class StaticChecks(unittest.TestCase):
    def test_json(self):
        for path in PKGS.rglob("*.json"):
            json.loads(path.read_text())

    def test_shell_syntax(self):
        for path in (APP / "root/usr/libexec/tgeek-ui-apps", THEME / "root/etc/uci-defaults/91_tgeek-theme"):
            subprocess.run(["sh", "-n", str(path)], check=True)
        subprocess.run(["bash", "-n", str(ROOT / "tools/build-sdk.sh")], check=True)

    def test_javascript_syntax(self):
        for path in PKGS.rglob("*.js"):
            subprocess.run(["node", "--check", str(path)], check=True)

    def test_manifest(self):
        directory = APP / "root/usr/share/tgeek-ui"
        catalog = [line.split("|") for line in (directory / "catalog.tsv").read_text().splitlines()]
        self.assertEqual(len(catalog), 17)
        self.assertNotIn('dns-engine', {row[0] for row in catalog})
        self.assertIn(['mosdns-rules','package','luci-app-tgeek-mosdns-rules','-','-','TGEEK MosDNS Rules'], catalog)
        self.assertIn(['frpc', 'official', 'frpc luci-app-frpc', 'luci-i18n-frpc-zh-cn', '-', 'FRPC'], catalog)
        self.assertEqual(len({row[0] for row in catalog}), len(catalog))
        self.assertTrue(all(len(row) == 6 for row in catalog))
        ids = {row[0] for row in catalog}
        assets = [line.split("|") for line in (directory / "assets.tsv").read_text().splitlines()]
        self.assertEqual(len(assets), len({tuple(row) for row in assets}))
        for row in assets:
            self.assertEqual(len(row), 10)
            app, branch, release, arch, target, kernel, mode, name, url, digest = row
            self.assertIn(app, ids)
            self.assertIn(branch, ("24.10", "25.12"))
            self.assertIn(mode, ("package", "stage", "key", "bundle", "script"))
            if mode == "key":
                self.assertEqual(branch, "25.12")
                if app == "oaf":
                    self.assertIn(digest, ("60b1e0b8420a4533127982955c525e17bb37b03a34628b4574c57ae80a74b1e4",
                                           "5516b120195ce07584760d12119d84d3b18570511748359c65db429d724eb0dd"))
                else:
                    self.assertEqual(digest, "74a0f487ddc9d387a2ef4c6ab211ecdd6efb23d5fd3537115f15fdf2bb249a37")
            self.assertRegex(name, r"^[A-Za-z0-9][A-Za-z0-9._+-]*$")
            self.assertRegex(url, r"^https://(?:github\.com|raw\.githubusercontent\.com)/")
            self.assertRegex(digest, r"^[a-f0-9]{64}$")
            if mode == "package":
                self.assertTrue(name.endswith(".ipk" if branch == "24.10" else ".apk"))
            if app == "oaf":
                self.assertNotIn("*", (release, target, kernel))
                self.assertIn(mode, ("bundle", "package", "key"))

    def test_home_and_ports_routing(self):
        menu = json.loads((APP / "root/usr/share/luci/menu.d/luci-app-tgeek-ui.json").read_text())
        self.assertNotIn("admin/network/tgeek-traffic", menu)
        self.assertEqual(menu["admin/network/tgeek-ports"]["action"]["path"], "tgeek-ui/ports")
        prepare = (ROOT / "tools/prepare-panel.py").read_text()
        self.assertIn("scope === 'hardware' ? panel.renderExtras() : []", prepare)
        self.assertIn(":not(.tgeek-nic-hardware):not(.tgeek-network-live)", prepare)
        self.assertFalse((APP / "htdocs/luci-static/resources/view/tgeek-ui/traffic.js").exists())

    def test_brand_and_topology(self):
        menu = json.loads((APP / "root/usr/share/luci/menu.d/luci-app-tgeek-ui.json").read_text())
        self.assertEqual(menu["admin/system/tgeek-branding"]["action"]["path"], "tgeek-ui/branding")
        self.assertEqual(menu["admin/system/tgeek-branding"]["depends"]["acl"], ["tgeek-ui-brand"])
        prepare = (ROOT / "tools/prepare-panel.py").read_text()
        self.assertIn("Math.min(2,(width-24)/layoutWidth)", prepare)
        self.assertIn("return desktop&&!fitRequested?.85:", prepare)
        self.assertIn("if(l.zones.length>1)", prepare)
        view = (APP / "htdocs/luci-static/resources/view/tgeek-ui/topology.js").read_text()
        self.assertIn("!root.contains(viewport)", view)

    def test_download_navigation(self):
        menu = json.loads((APP / "root/usr/share/luci/menu.d/luci-app-tgeek-ui.json").read_text())
        for route in ("admin/system/tgeek-ui", "admin/tgeek-download"):
            self.assertEqual(menu[route]["title"], "仓库" if route == "admin/tgeek-download" else "软件下载")
            self.assertEqual(menu[route]["action"]["path"], "tgeek-ui/apps")
            self.assertEqual(menu[route]["depends"]["acl"], ["luci-app-tgeek-ui"])
        self.assertEqual(menu["admin/services/tgeek-launcher"]["title"], "应用中心")
        nav = (THEME / "htdocs/luci-static/tgeek/navigation.js").read_text()
        self.assertIn("key==='admin/tgeek-download'?(zh?'仓库'", nav)
        self.assertIn("zh?'应用':'Applications'", nav)

    def test_native_boundary(self):
        self.assertFalse(any(PKGS.rglob("luci.js")))
        self.assertFalse(any(PKGS.rglob("form.js")))
        for path in THEME.rglob("*.ut"):
            content = path.read_text()
            if path.name in ("header.ut", "footer.ut"):
                self.assertIn("TGEEK-owned adaptation of themes/bootstrap/", content)
            else:
                self.assertIn("themes/bootstrap/", content)
        header = (THEME / "ucode/template/themes/tgeek/header.ut").read_text()
        footer = (THEME / "ucode/template/themes/tgeek/footer.ut").read_text()
        nav = (THEME / "htdocs/luci-static/tgeek/navigation.js").read_text()
        self.assertIn("cascade.css?v={# PKG_VERSION #}", header)
        self.assertIn("tg-nav-skeleton", header)
        self.assertIn("ui.menu.load()", nav)
        self.assertNotIn("MutationObserver", nav)
        self.assertIn("tgeek-nav-fallback", footer)
        self.assertIn("Lua compatibility mode active", footer)
        script = (APP / "root/usr/libexec/tgeek-ui-apps").read_text()
        self.assertIn("BASE=/tmp/tgeek-apps", script)
        self.assertIn("NATIVE=/usr/libexec/package-manager-call", script)
        self.assertEqual(script.count("apk add --allow-untrusted"), 2)
        self.assertNotIn("--force-depends", script)
        self.assertNotIn("--force-depends", script)
        self.assertNotIn("eval ", script)
        self.assertNotIn("uci set", script)

if __name__ == "__main__":
    unittest.main()
