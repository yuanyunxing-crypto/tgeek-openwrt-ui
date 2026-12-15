#!/usr/bin/env python3
"""Native data-only packages. No cross-compiler or Kconfig needed."""
import argparse, hashlib, io, os, shutil, subprocess, tarfile, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
VERSION=os.environ.get("TGEEK_UI_VERSION","1.3.0")
DEPS={
 "luci-theme-tgeek":("luci-base","luci-theme-bootstrap"),
 "luci-app-tgeek-ui":("luci-base","luci-app-package-manager","uclient-fetch","ca-bundle","jsonfilter","flock","coreutils-stat","rpcd-mod-file","ip-full","coreutils-timeout","smartmontools","lua","luci-lib-jsonc","curl","python3"),
}
def run(*args):
 subprocess.run(list(map(str,args)),check=True)
def hook(name,remove=False):
 lines=["#!/bin/sh",'[ -z "$IPKG_INSTROOT" ] || exit 0']
 if remove and name=="luci-theme-tgeek":
  lines+=['if [ "$(uci -q get luci.main.mediaurlbase)" = /luci-static/tgeek ]; then',' uci set luci.main.mediaurlbase=/luci-static/bootstrap || exit 1','fi','uci -q delete luci.themes.TGEEK || :','uci commit luci || exit 1']
 elif not remove and name=="luci-theme-tgeek":
  lines+=['uci -q get luci.themes >/dev/null || exit 1','uci set luci.themes.TGEEK=/luci-static/tgeek || exit 1','uci commit luci || exit 1']
 lines+=['rm -f /tmp/luci-indexcache.*','rm -rf /tmp/luci-modulecache/','/etc/init.d/rpcd reload 2>/dev/null || :','exit 0']
 return "\n".join(lines)+"\n"
def payload(name,dest):
 src=ROOT/"packages"/name
 if name=="luci-app-tgeek-ui":
  embedded=os.environ.get("TGEEK_PANEL_ROOT")
  if not embedded or not (Path(embedded)/"usr/share/tgeek-panel/version").is_file():raise RuntimeError("Verified Panel root required")
  shutil.copytree(embedded,dest,symlinks=True,dirs_exist_ok=True)
 for sub,target in (("root","."),("htdocs","www"),("ucode","usr/share/ucode/luci")):
  if (src/sub).exists():
   shutil.copytree(src/sub,dest/target,symlinks=True,dirs_exist_ok=True)
 # Explicit post-install hook registers the theme; no duplicate boot-time script.
 (dest/"etc/uci-defaults/91_tgeek-theme").unlink(missing_ok=True)
 for f in dest.rglob("*.ut"):
  f.write_text(f.read_text().replace("{# PKG_VERSION #}",VERSION))
 for f in dest.rglob("*"):
  if not f.is_symlink():
   f.chmod(0o700 if f.is_dir() and f.relative_to(dest).as_posix()=="etc/tgeek-panel" else 0o600 if f.is_file() and f.relative_to(dest).as_posix().startswith("etc/tgeek-panel/") else 0o755 if f.is_dir() or f.name in ("tgeek-ui-apps","tgeek-pve-pair") or f.stat().st_mode&0o111 else 0o644)
def archive(root=None,entries=None):
 buf=io.BytesIO()
 with tarfile.open(fileobj=buf,mode="w:gz",format=tarfile.GNU_FORMAT) as tf:
  if root:
   for f in sorted(root.rglob("*")):
    info=tf.gettarinfo(str(f),"./"+str(f.relative_to(root)))
    info.uid=info.gid=0;info.uname=info.gname="root"
    if info.isfile():
     with f.open("rb") as data:tf.addfile(info,data)
    else:tf.addfile(info)
  else:
   for name,data,mode in entries:
    info=tarfile.TarInfo("./"+name);info.uid=info.gid=0;info.uname=info.gname="root";info.mode=mode;info.size=len(data);tf.addfile(info,io.BytesIO(data))
 return buf.getvalue()
MOSDNS_FILES={
 "usr/libexec/tgeek-mosdns-releases.py":"root/usr/libexec/tgeek-mosdns-releases.py",
 "usr/libexec/tgeek-ui-apps":"root/usr/libexec/tgeek-ui-apps",
 "www/luci-static/resources/view/tgeek-ui/apps.js":"htdocs/luci-static/resources/view/tgeek-ui/apps.js",
}
def verify_mosdns_files(read):
 src=ROOT/"packages/luci-app-tgeek-ui"
 for path,source in MOSDNS_FILES.items():
  if read(path)!=(src/source).read_bytes():raise RuntimeError("MosDNS payload mismatch: "+path)
 print("Verified actual MosDNS package files against source")
def verify_switch_files(read,dest):
 for path in ("usr/libexec/tgeek-switch-rates.py","usr/libexec/tgeek-panel-rates","usr/libexec/tgeek-panel-rates-update","www/luci-static/resources/tgeek/panel.js","usr/share/rpcd/acl.d/tgeek-panel.json"):
  if read(path)!=(dest/path).read_bytes():raise RuntimeError("Switch rate payload mismatch: "+path)
 print("Verified actual switch rate package files")
WIRELESS_ENGINE_FILES=(
 "usr/share/tgeek-wireless-engine/adapters/asus.lua",
 "usr/share/tgeek-wireless-engine/adapters/common.lua",
 "usr/share/tgeek-wireless-engine/adapters/h3c.lua",
 "usr/share/tgeek-wireless-engine/adapters/init.lua",
 "usr/share/tgeek-wireless-engine/adapters/legacy-bridge.lua",
 "usr/share/tgeek-wireless-engine/adapters/linksys.lua",
 "usr/share/tgeek-wireless-engine/adapters/omada.lua",
 "usr/share/tgeek-wireless-engine/adapters/ruijie.lua",
 "usr/share/tgeek-wireless-engine/adapters/xiaomi.lua",
 "usr/share/tgeek-wireless-engine/cache.lua",
 "usr/share/tgeek-wireless-engine/collector.lua",
 "usr/share/tgeek-wireless-engine/config.lua",
 "usr/share/tgeek-wireless-engine/daemon.lua",
 "usr/share/tgeek-wireless-engine/normalizer.lua",
 "usr/share/tgeek-wireless-engine/projection.lua",
 "usr/share/tgeek-wireless-engine/recovery.lua",
 "usr/share/tgeek-wireless-engine/scheduler.lua",
 "usr/share/tgeek-wireless-engine/state-machine.lua",
 "usr/share/tgeek-wireless-engine/topology-bridge.lua",
 "usr/share/tgeek-wireless-engine/transport.lua",
 "usr/share/tgeek-wireless-engine/providers/asus.lua",
 "usr/share/tgeek-wireless-engine/providers/auto.lua",
 "usr/share/tgeek-wireless-engine/providers/h3c.lua",
 "usr/share/tgeek-wireless-engine/providers/init.lua",
 "usr/share/tgeek-wireless-engine/providers/linksys.lua",
 "usr/share/tgeek-wireless-engine/providers/omada.lua",
 "usr/share/tgeek-wireless-engine/providers/registry.lua",
 "usr/share/tgeek-wireless-engine/providers/ruijie.lua",
 "usr/share/tgeek-wireless-engine/providers/xiaomi.lua",
 "usr/share/tgeek-panel/topology-wireless-engine-bridge.lua",
 "usr/share/tgeek-panel/wireless-engine-protected.sha256",
 "usr/libexec/tgeek-wireless-engine-daemon.lua",
 "usr/libexec/tgeek-wireless-engine-mode",
 "etc/init.d/tgeek-wireless-engine",
 "usr/libexec/tgeek-topology-collect",
 "usr/libexec/tgeek-topology-normalize.lua",
)
def verify_wireless_engine_files(read,dest):
 if VERSION!="1.3.0":return
 for path in WIRELESS_ENGINE_FILES:
  if read(path)!=(dest/path).read_bytes():raise RuntimeError("Wireless engine payload mismatch: "+path)
 init=read("etc/init.d/tgeek-wireless-engine").decode()
 mode=read("usr/libexec/tgeek-wireless-engine-mode").decode()
 if "[ -f /etc/tgeek-panel/wireless-engine-enabled ] || return 0" not in init:raise RuntimeError("Wireless engine service is not opt-in")
 if 'rm -f "$MARKER"' not in mode:raise RuntimeError("Wireless engine legacy rollback path missing")
 if (dest/"etc/tgeek-panel/wireless-engine-enabled").exists():raise RuntimeError("Wireless engine must remain disabled in package payload")
 print("Verified independent wireless engine and opt-in rollback payload")

def ipk(name,dest,out):
 control=f"Package: {name}\nVersion: {VERSION}-1\nArchitecture: all\nDepends: {', '.join(DEPS[name])}\nSection: luci\nDescription: TGEEK native UI preview\n"
 if name=="luci-app-tgeek-ui":control+="Conflicts: luci-app-tgeek-panel\n"
 entries=[("control",control.encode(),0o644),("postinst",hook(name).encode(),0o755),("prerm",hook(name,True).encode(),0o755)]
 if name=="luci-app-tgeek-ui":entries.append(("conffiles",b"/etc/tgeek-panel/access-points.json\n/etc/tgeek-panel/switches.json\n/etc/tgeek-panel/topology.json\n",0o644))
 path=out/f"{name}_{VERSION}-1_all.ipk"
 path.write_bytes(archive(entries=[("debian-binary",b"2.0\n",0o644),("control.tar.gz",archive(entries=entries),0o644),("data.tar.gz",archive(root=dest),0o644)]))
 with tarfile.open(path) as tf:
  assert {m.name.lstrip("./") for m in tf}=={"debian-binary","control.tar.gz","data.tar.gz"}
  if name=="luci-app-tgeek-ui":
   with tarfile.open(fileobj=io.BytesIO(tf.extractfile("./data.tar.gz").read()),mode="r:gz") as data:
    verify_mosdns_files(lambda p:data.extractfile("./"+p).read())
    verify_switch_files(lambda p:data.extractfile("./"+p).read(),dest)
    verify_wireless_engine_files(lambda p:data.extractfile("./"+p).read(),dest)
    assert data.getmember("./usr/libexec/tgeek-ui-apps").mode & 0o111
def apk_pkg(name,dest,out,apk,key,keys,tmp):
 metadata=dest/"lib/apk/packages";metadata.mkdir(parents=True)
 listing=sorted("/"+str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file() or p.is_symlink())
 (metadata/(name+".list")).write_text("\n".join(listing)+"\n")
 if name=="luci-app-tgeek-ui":
  cfgs=["/etc/tgeek-panel/"+x+".json" for x in ("access-points","switches","topology")]
  (metadata/(name+".conffiles")).write_text("\n".join(cfgs)+"\n")
  (metadata/(name+".conffiles_static")).write_text("".join(p+" "+hashlib.sha256((dest/p.lstrip("/")).read_bytes()).hexdigest()+"\n" for p in cfgs))
 hooks=[]
 for event,remove in (("post-install",False),("post-upgrade",False),("pre-deinstall",True)):
  path=tmp/(event+".sh");path.write_text(hook(name,remove));path.chmod(0o755);hooks+=["--script",event+":"+str(path)]
 file=out/f"{name}-{VERSION}-r1.apk"
 run(apk,"mkpkg","--xattrs=no","--files",dest,"--output",file,"--info","name:"+name,"--info","version:"+VERSION+"-r1","--info","arch:noarch","--info","description:TGEEK native UI preview","--info","license:Apache-2.0","--info","depends:"+" ".join(DEPS[name])+((" !luci-app-tgeek-panel") if name=="luci-app-tgeek-ui" else ""),*hooks)
 run(apk,"--allow-untrusted","adbsign","--sign-key",key,file)
 run(apk,"--keys-dir",keys,"verify",file)
 if name=="luci-app-tgeek-ui":
  with tempfile.TemporaryDirectory(dir=tmp) as extracted:
   run(apk,"--keys-dir",keys,"extract","--destination",extracted,file)
   verify_mosdns_files(lambda p:(Path(extracted)/p).read_bytes())
   verify_switch_files(lambda p:(Path(extracted)/p).read_bytes(),dest)
   verify_wireless_engine_files(lambda p:(Path(extracted)/p).read_bytes(),dest)
   assert (Path(extracted)/"usr/libexec/tgeek-ui-apps").stat().st_mode & 0o111
 dump=subprocess.check_output([apk,"adbdump",str(file)],text=True)
 if any(l.strip().split(": ",1)[1]!="root" for l in dump.splitlines() if l.strip().startswith(("user: ","group: "))):
  raise RuntimeError("Non-root package ownership")
 (out/(file.name+".metadata.txt")).write_text(dump)
def main():
 p=argparse.ArgumentParser();p.add_argument("format",choices=["ipk","apk"]);p.add_argument("--apk");p.add_argument("--output",type=Path,required=True);p.add_argument("--key");p.add_argument("--keys");args=p.parse_args()
 out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
 if args.format=="apk" and not all((args.apk,args.key,args.keys)):p.error("APK tool and signing keys required")
 for name in DEPS:
  with tempfile.TemporaryDirectory() as t:
   tmp=Path(t);dest=tmp/"payload";dest.mkdir();payload(name,dest)
   if args.format=="ipk":ipk(name,dest,out)
   else:apk_pkg(name,dest,out,args.apk,args.key,args.keys,tmp)
 files=sorted(out.glob("*."+args.format))
 assert len(files)==2
 (out/"SHA256SUMS").write_text("".join(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in files))
 for f in files:print(f.name,f.stat().st_size)
if __name__=="__main__":main()
