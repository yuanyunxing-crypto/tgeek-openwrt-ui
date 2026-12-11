#!/usr/bin/env python3
import argparse, hashlib, pathlib, tarfile, shutil, json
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
 replace("const extras = E('div', {class:'tgeek-panel tgeek-persistent-modules'}, [topology.render(), ...panel.renderExtras()]);","const extras = E('div', {class:'tgeek-panel tgeek-persistent-modules'}, scope === 'hardware' ? panel.renderExtras() : []);")
 replace("const root = E('div', {class:'tgeek-dashboard tgeek-layout-compact'}, [E('style', {}, css), inventoryNode, slot, extras]);","""const scoped = '.tgeek-ui-monitor .tgeek-overview-columns{grid-template-columns:minmax(0,1fr)!important;align-items:start!important}.tgeek-ui-monitor .tgeek-overview-column{height:auto!important}.tgeek-ui-monitor .tgeek-lan-list{height:auto!important;max-height:65vh!important}.tgeek-ui-monitor .tgeek-overview-column>.tgeek-box{flex:initial!important;height:auto!important}'+
          '.tgeek-monitor-hardware .tgeek-network-live,.tgeek-monitor-hardware .tgeek-nic-hardware,.tgeek-monitor-hardware .tgeek-overview-column:last-child{display:none!important}'+
          '.tgeek-monitor-devices .tgeek-inventory,.tgeek-monitor-devices .tgeek-overview-column:first-child{display:none!important}'+
          '.tgeek-monitor-ports .tgeek-inventory,.tgeek-monitor-ports .tgeek-overview-column:last-child,.tgeek-monitor-ports .tgeek-overview-column:first-child>.tgeek-box:not(.tgeek-nic-hardware):not(.tgeek-network-live){display:none!important}.tgeek-monitor-ports .tgeek-nic-hardware{order:-1}';
        const root = E('div', {class:'tgeek-dashboard tgeek-layout-compact'}, [E('style', {}, css+scoped), inventoryNode, slot, extras]);""")
 replace("const slot = E('div', {}, [panel.render(data[0], data[1], true)]);","const slot = E('div', {}, [panel.render(data[0], data[1], true)]);")
 replace("return panel.loadInitial().then(result => [result, {}]);","return Promise.all([panel.loadInitial(),panel.loadPveSample()]).then(([result,pve]) => [{...result,pveInitial:pve}, {}]);")
 replace("panel.diskDetails(data[0])","panel.diskDetails(data[0].pveInitial && data[0].pveInitial.ok ? {output:data[0].pveInitial.output,stale:false} : data[0])")
 dashboard.write_text(s)
 acl=a.output/"usr/share/rpcd/acl.d/tgeek-panel.json"
 grants=json.loads(acl.read_text())
 grants["tgeek-panel"]["read"]["ubus"]["tgeek-pve-pair"]=["sample"]
 acl.write_text(json.dumps(grants,indent=2)+"\n")
 panel=a.output/"www/luci-static/resources/tgeek/panel.js"
 q=panel.read_text()
 def pp(old,new):
  nonlocal q
  if q.count(old)!=1:raise ValueError("PVE integration anchor missing: "+old[:100])
  q=q.replace(old,new)
 pp("'require fs';","'require fs';\n'require rpc';")
 pp("const readPve = '/usr/libexec/tgeek-panel-pve';","const readPve = '/usr/libexec/tgeek-panel-pve';\nconst pveSample = rpc.declare({object:'tgeek-pve-pair',method:'sample',expect:{'':{}}});")
 pp("    loadInitial() {","    loadPveSample() { return pveSample().catch(()=>({ok:false,state:'rpc-failed',output:''})); },\n    loadInitial() {")
 pp("const pveNodes = pvePanel(stale ? null : output, this.pveTrend, now);","const initialPve = result && result.pveInitial;\n        const pveNodes = pvePanel(initialPve && initialPve.ok ? initialPve.output : stale ? null : output, this.pveTrend, now);")
 pp("return fs.exec(readPve, []).then(response => {\n                    const latest = response && response.code === 0 ? (response.stdout || '') : '';","return this.loadPveSample().then(response => {\n                    const latest = response && response.ok ? (response.output || '') : '';\n                    root.dispatchEvent(new CustomEvent('tgeek-pve-sample',{bubbles:true,detail:{state:response.state,host:response.host,at:Date.now()}}));")
 pp("if (updated.length && current) {\n                        current.replaceWith(updated[0]);","if (updated.length) {\n                        if(current) current.replaceWith(updated[0]);\n                        else {const col=root.querySelector('.tgeek-overview-column'); if(col)col.prepend(updated[0]);}")
 pp("this.rootNode = root;\n        this.startRateHeartbeat(root);","this.rootNode = root;\n        if(this.pveCpuPoll){poll.remove(this.pveCpuPoll);this.pveCpuPoll=null;}\n        this.startRateHeartbeat(root);")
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
 q=q.replace('实时传输速度见网络流量。','实时传输速度见本页网络流量。')
 pp("nicPanel(hardware,network,stale)\n", "...[nicPanel(hardware,network,stale)].filter(Boolean)\n")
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
   if(!this.fullscreenShell)choice.zoom=Math.max(.85,Math.min(2,(size.width-24)/choice.layout.width));""")
 patch("if(!this.fullscreenShell&&typeof window!=='undefined')this.viewport.style.setProperty('--tgeek-nettop-height',Math.round(Math.min(size.height,Math.max(280,this.layout.height*this.zoom+20)))+'px');","if(!this.fullscreenShell)this.viewport.style.removeProperty('--tgeek-nettop-height');")
 # The standalone viewport is the only outer frame. Do not draw a duplicate
 # SVG frame around the single logical/physical region; retain its caption.
 patch("""drawing.appendChild(svg('rect',{x:zone.x,y:zone.y,width:zone.width,height:zone.height,rx:12,fill:zone===l.zones[0]?'var(--background-color-high, #fbfdff)':'var(--background-color-medium, #f8fafc)',stroke:'var(--border-color-medium, #e7edf5)'}));""","""if(l.zones.length>1)drawing.appendChild(svg('rect',{x:zone.x,y:zone.y,width:zone.width,height:zone.height,rx:12,fill:zone===l.zones[0]?'var(--background-color-high, #fbfdff)':'var(--background-color-medium, #f8fafc)',stroke:'var(--border-color-medium, #e7edf5)'}));""")
 patch("this.surfaceOffset={x:Math.max(0,(w-rw)/2),y:Math.max(0,(h-rh)/2)};","this.surfaceOffset={x:Math.max(0,(w-rw)/2),y:this.fullscreenShell?Math.max(0,(h-rh)/2):8};")
 patch("height:'+Math.max(h,rh)+'px'","height:'+Math.max(h,rh+this.surfaceOffset.y+8)+'px'")
 topology.write_text(t)

 print("Embedded Panel r50:",len(list(a.output.rglob("*"))),"paths")
if __name__=="__main__":main()
