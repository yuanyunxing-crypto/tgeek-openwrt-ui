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
 panel=a.output/"www/luci-static/resources/tgeek/panel.js"
 q=panel.read_text()
 anchor="const diskTemperatureNode = this.diskTemperatureNode;"
 if q.count(anchor)!=1:raise ValueError("PVE port update anchor missing")
 q=q.replace(anchor,"""// Keep host ports separate from guest NICs, in the physical port page.
                    const hostPorts = root.querySelector('.tgeek-pve-host-ports');
                    if (hostPorts) {
                        const ports = Array.isArray(data.ports) ? data.ports : [];
                        hostPorts.replaceChildren(E('h3', {}, 'PVE 宿主物理网卡 · '+data.host), ...ports.map(p => E('div',{class:'tgeek-nic-row'},[E('strong',{},p.name),E('span',{},(p.carrier===true||p.carrier===1||p.carrier==='1'?'已连接':'未连接')+' · '+(Number(p.speed)>0?p.speed+' Mbps':'速率未提供')+' · '+(p.duplex==='full'?'全双工':p.duplex==='half'?'半双工':'双工未提供'))])), ...(ports.length?[]:[E('p',{},'宿主未返回物理网卡数据')]));
                    }
                    const diskTemperatureNode = this.diskTemperatureNode;""")
 anchor="this.rootNode = root;"
 if q.count(anchor)!=1:raise ValueError("PVE root anchor missing")
 q=q.replace(anchor,"""root.appendChild(E('section',{class:'tgeek-box tgeek-pve-host-ports'},[]));
        this.rootNode = root;""")
 panel.write_text(q)

 # The standalone topology now fits the actual LuCI content viewport, not the
 # old dashboard's compact card or the entire browser width.
 topology=a.output/"www/luci-static/resources/tgeek/topology.js"
 t=topology.read_text()
 def patch(old,new):
  nonlocal t
  if t.count(old)!=1:raise ValueError("r50 topology anchor missing: "+old[:100])
  t=t.replace(old,new)
 patch("const height=this.fullscreenShell?(this.viewport.clientHeight||390):typeof window!=='undefined'?Math.max(280,window.innerHeight-240):(this.viewport.clientHeight||390);","const height=this.viewport.clientHeight||390;")
 patch("""const choice=typeof window!=='undefined'
    ?previewLayout(...args,window.innerWidth,window.innerHeight,!!this.fullscreenShell,this.collapsedNodes):adaptiveLayout(...args,!!this.fullscreenShell,this.collapsedNodes);""","""const choice=adaptiveLayout(...args,!!this.fullscreenShell||this.sharedDesktopLayout(),this.collapsedNodes);
   if(!this.fullscreenShell)choice.zoom=Math.max(.85,Math.min(1.6,(size.width-24)/choice.layout.width,(size.height-24)/choice.layout.height));""")
 patch("if(!this.fullscreenShell&&typeof window!=='undefined')this.viewport.style.setProperty('--tgeek-nettop-height',Math.round(Math.min(size.height,Math.max(280,this.layout.height*this.zoom+20)))+'px');","if(!this.fullscreenShell)this.viewport.style.removeProperty('--tgeek-nettop-height');")
 topology.write_text(t)

 print("Embedded Panel r50:",len(list(a.output.rglob("*"))),"paths")
if __name__=="__main__":main()
