"""Regression tests for the actual installed RPC module; no router changes."""
import importlib.machinery, importlib.util, pathlib, tempfile, unittest, os, fcntl
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parents[1]/"packages/luci-app-tgeek-ui/root/usr/libexec/rpcd/tgeek-ui-custom"
loader=importlib.machinery.SourceFileLoader("custom_apps",str(P))
spec=importlib.util.spec_from_loader(loader.name,loader)
m=importlib.util.module_from_spec(spec);loader.exec_module(m)

class TestCustom(unittest.TestCase):
    def setUp(self):
        self.src=m.source({"id":"my-feed","label":"My feed","kind":"feed","url":"https://example.org/packages"})
        self.app={"id":"test","label":"Test","kind":"package","source":"my-feed","branch":"24.10","arch":"x86_64","kernel":"","packages":["luci-app-test"],"assets":[{"url":"luci-app-test_1_all.ipk","sha":"a"*64}],"strategy":"fixed","version":"v1"}
    def normalize(self,**changes):
        return m.normalize_app(dict(self.app,**changes),[self.src])
    def test_native_feed(self):
        s=m.source({"id":"passwall","label":"PassWall","kind":"native_feed","url":"https://github.com/example/repo","branch":"25.12","arch":"x86_64","feeds":["https://example.org/packages-{release}/{arch}/packages.adb"],"key_url":"https://example.org/apk.pub","key_sha":"a"*64})
        self.assertEqual(m.feed_text(s,{"branch":"25.12","arch":"x86_64","pm":"apk"}),"https://example.org/packages-25.12/x86_64/packages.adb\n")
        with self.assertRaises(ValueError):m.feed_text(s,{"branch":"24.10","arch":"x86_64","pm":"opkg"})
        a=m.normalize_app(dict(self.app,kind="native",assets=[],branch="25.12",source="passwall"),[s])
        self.assertEqual(a["dependencies"],["passwall"])
        with self.assertRaises(ValueError):m.source(dict(s,key_sha=""))
    def test_install_preflight(self):
        import subprocess
        d={"branch":"25.12","arch":"x86_64","kernel":"6.12.112","pm":"apk"}
        app=m.normalize_app(dict(self.app,kind="native",branch="25.12",assets=[],source=""),[])
        with patch.object(m,"rows",side_effect=lambda k:[app] if k=="apps" else []),patch.object(m,"device",return_value=d),patch.object(m.subprocess,"run",return_value=subprocess.CompletedProcess([],0,"", "")):
            with self.assertRaisesRegex(ValueError,"当前软件索引找不到"):m.preflight({"id":"test"})
        with patch.object(m,"rows",side_effect=lambda k:[app] if k=="apps" else []),patch.object(m,"device",return_value=d),patch.object(m.subprocess,"run",return_value=subprocess.CompletedProcess([],0,"luci-app-test-1-r1\n","")):
            self.assertTrue(m.preflight({"id":"test"})["ok"])
        wrong=dict(app,source="my-feed")
        with self.assertRaisesRegex(ValueError,"不是原生软件源"):m.dependency_check(wrong,d,[self.src])
    def test_relative_source(self):
        a=self.normalize()
        self.assertEqual(a["assets"][0]["url"],"https://example.org/packages/luci-app-test_1_all.ipk")
        self.assertTrue(m.compatible(a,{"branch":"24.10","arch":"x86_64","kernel":"6.6.1"}))
        self.assertFalse(m.compatible(a,{"branch":"25.12","arch":"x86_64","kernel":"6.12.1"}))
        self.assertFalse(m.compatible(a,{"branch":"24.10","arch":"aarch64_generic","kernel":"6.6.1"}))
    def test_rejections(self):
        for url in ["http://example.org/a.ipk","https://user:pw@example.org/a.ipk","https://example.org/a.ipk?secret=1","../a.ipk","https://example.org/a.apk","https://example.org/kernel_1.ipk"]:
            with self.subTest(url=url),self.assertRaises(ValueError):
                self.normalize(assets=[{"url":url,"sha":"a"*64}])
        for sha in ["","abc","z"*64]:
            with self.assertRaises(ValueError):self.normalize(assets=[{"url":"a.ipk","sha":sha}])
        with self.assertRaises(ValueError):self.normalize(packages=["kmod-test"])
        with self.assertRaises(ValueError):self.normalize(source="missing")
        with self.assertRaises(ValueError):self.normalize(branch="any")
        with self.assertRaises(ValueError):self.normalize(packages=["kernel"])
    def test_staging(self):
        a=self.normalize(kind="stage",branch="any",packages=[],assets=[{"url":"https://example.org/setup.sh","sha":""}])
        self.assertEqual(a["kind"],"stage");self.assertFalse(a["untrusted"])
    def test_native(self):
        a=self.normalize(kind="native",assets=[],branch="any",untrusted=True)
        self.assertFalse(a["untrusted"])
    def test_immutable_records(self):
        with tempfile.TemporaryDirectory() as d,patch.object(m,"ROOT",pathlib.Path(d)):
            m.save("sources",self.src);m.save("apps",self.normalize())
            with self.assertRaises(ValueError):m.delete("sources","my-feed")
            m.delete("apps","test");m.delete("sources","my-feed")
            self.assertEqual(m.rows("apps"),[]);self.assertEqual(m.rows("sources"),[])
    def test_shared_lock(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"lock";fd=m.lock(p)
            try:
                with self.assertRaises(ValueError):m.lock(p)
            finally:os.close(fd)
            fd=m.lock(p);os.close(fd)
    def test_release_metadata(self):
        import json, subprocess
        s=m.source({"id":"repo","label":"Repo","kind":"github","url":"https://github.com/example/repo"})
        data={"tag_name":"v1","assets":[{"name":"x.ipk","browser_download_url":"https://github.com/example/repo/releases/download/v1/x.ipk","digest":"sha256:"+"b"*64}]}
        with patch.object(m,"rows",return_value=[s]),patch.object(m.subprocess,"run",return_value=subprocess.CompletedProcess([],0,json.dumps(data).encode(),b"")):
            result=m.discover({"source":"repo","strategy":"latest","tag":""})
            self.assertEqual(result["assets"][0]["sha"],"b"*64)
if __name__=="__main__":unittest.main()
