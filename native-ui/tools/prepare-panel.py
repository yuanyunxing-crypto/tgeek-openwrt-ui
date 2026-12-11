#!/usr/bin/env python3
import argparse, hashlib, pathlib, tarfile, shutil
EXPECTED="3b8c3dca4d7c450e4d614fd1f3257125ece7345e7bd017b46fa8768e596d3872"
def main():
 p=argparse.ArgumentParser();p.add_argument("archive",type=pathlib.Path);p.add_argument("output",type=pathlib.Path);a=p.parse_args()
 assert hashlib.sha256(a.archive.read_bytes()).hexdigest()==EXPECTED
 a.output.mkdir(parents=True,exist_ok=True)
 with tarfile.open(a.archive,"r:gz") as t:
  for m in t:
   name=pathlib.PurePosixPath(m.name)
   if name.is_absolute() or ".." in name.parts:raise ValueError("unsafe archive")
   if name.parts[:2]!=("source","root"):continue
   rel=pathlib.Path(*name.parts[2:])
   if not rel.parts:continue
   target=a.output/rel
   if m.isdir():target.mkdir(parents=True,exist_ok=True);continue
   if not m.isfile():raise ValueError("unexpected archive member "+m.name)
   target.parent.mkdir(parents=True,exist_ok=True)
   with t.extractfile(m) as src,target.open("wb") as out:shutil.copyfileobj(src,out)
   target.chmod(m.mode&0o777)
 (a.output/"usr/share/luci/menu.d/tgeek-dashboard.json").unlink()
 dashboard=a.output/"www/luci-static/resources/view/tgeek/dashboard.js"
 s=dashboard.read_text()
 def replace(old,new):
  nonlocal s
  if s.count(old)!=1:raise ValueError("r50 integration anchor missing: "+old[:100])
  s=s.replace(old,new)
 replace("render: function(data) {","render: function(data, scope) {\n        scope = scope || 'hardware';")
 replace("const extras = E('div', {class:'tgeek-panel tgeek-persistent-modules'}, [topology.render(), ...panel.renderExtras()]);","const extras = E('div', {class:'tgeek-panel tgeek-persistent-modules'}, scope === 'traffic' ? panel.renderExtras() : []);")
 replace("const root = E('div', {class:'tgeek-dashboard tgeek-layout-compact'}, [E('style', {}, css), inventoryNode, slot, extras]);","""const scoped = '.tgeek-ui-monitor .tgeek-overview-columns{grid-template-columns:minmax(0,1fr)!important;align-items:start!important}.tgeek-ui-monitor .tgeek-overview-column{height:auto!important}.tgeek-ui-monitor .tgeek-lan-list{height:auto!important;max-height:65vh!important}.tgeek-ui-monitor .tgeek-overview-column>.tgeek-box{flex:initial!important;height:auto!important}'+
          '.tgeek-monitor-hardware .tgeek-network-live,.tgeek-monitor-hardware .tgeek-nic-hardware,.tgeek-monitor-hardware .tgeek-overview-column:last-child{display:none!important}'+
          '.tgeek-monitor-devices .tgeek-inventory,.tgeek-monitor-devices .tgeek-overview-column:first-child{display:none!important}'+
          '.tgeek-monitor-ports .tgeek-inventory,.tgeek-monitor-ports .tgeek-overview-column:last-child,.tgeek-monitor-ports .tgeek-overview-column:first-child>.tgeek-box:not(.tgeek-nic-hardware){display:none!important}'+
          '.tgeek-monitor-traffic .tgeek-inventory,.tgeek-monitor-traffic .tgeek-overview-column:last-child,.tgeek-monitor-traffic .tgeek-overview-column:first-child>.tgeek-box:not(.tgeek-network-live){display:none!important}';
        const root = E('div', {class:'tgeek-dashboard tgeek-layout-compact'}, [E('style', {}, css+scoped), inventoryNode, slot, extras]);""")
 dashboard.write_text(s)
 print("Embedded Panel r50:",len(list(a.output.rglob("*"))),"paths")
if __name__=="__main__":main()
