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
 # Native port records only; logical counters are separately labelled.
 pp("function nicPanel(hardware, network, stale) {", "function portTiles(title, entries, network, stale, selectionKey) {\n    const box=E('div',{class:'tg-port-panel'});\n    const list=E('div',{class:'tg-port-grid'});\n    const detail=E('div',{class:'tg-port-detail','aria-live':'polite'});\n    const connected=p=>[true,1,'1'].includes(p.carrier);\n    const known=p=>connected(p)||[false,0,'0'].includes(p.carrier);\n    const state=p=>stale||!known(p)?'unknown':!connected(p)?'down':Number(p.speed)>=10000?'fast':Number(p.speed)>=2500?'multi':Number(p.speed)>=1000?'gig':Number(p.speed)>0?'slow':'unknown';\n    const speed=p=>!stale&&connected(p)&&Number(p.speed)>0?(Number(p.speed)>=1000?Number(p.speed)/1000+' GbE':p.speed+' Mbps'):'—';\n    let selected=entries.find(p=>p.name===portSelections.get(selectionKey))||entries[0];\n    function select(p){\n        if(!p)return;selected=p;portSelections.set(selectionKey,p.name);\n        for(const b of list.children)b.setAttribute('aria-pressed',String(b.dataset.port===p.name));\n        const links=network?network.details.filter(d=>d.device===p.name||d.l3===p.name||d.physicalLink?.nic===p.name||(d.bridgeLinks||[]).some(m=>m.name===p.name)):[];\n        const field=(label,value)=>E('div',{},[E('small',{},label),E('span',{},value||'—')]);\n        detail.replaceChildren(E('h4',{},p.name+' · 端口详情'),E('div',{class:'tg-port-fields'},[\n            field('链路',stale?'样本过期':!known(p)?'未知':connected(p)?'已连接':'未连接'),field('协商速率',speed(p)),field('双工',p.duplex==='full'?'全双工':p.duplex==='half'?'半双工':'—'),field('MAC',p.mac),field('驱动',p.driver)\n        ]),...links.map(d=>E('div',{class:'tg-port-logical'},[E('small',{},'关联逻辑接口 · '+d.name+' / '+(d.l3||d.device||'—')+'（非物理口独立计数）'),E('span',{},'↓ '+(!stale&&Number.isFinite(d.down)?formatRate(d.down*125000):'—')+'　↑ '+(!stale&&Number.isFinite(d.upload)?formatRate(d.upload*125000):'—')),E('small',{},'累计 RX '+formatBytes(d.rx)+' · TX '+formatBytes(d.tx))])));\n    }\n    for(const p of entries){\n        const b=E('button',{type:'button',class:'tg-port-tile tg-port-'+state(p),'data-port':p.name,'aria-pressed':'false',title:p.name+' · '+speed(p),click:()=>select(p)},[\n            E('span',{class:'tg-port-name'},p.name),E('span',{class:'tg-port-jack','aria-hidden':'true'},E('span')),E('small',{},speed(p))\n        ]);list.appendChild(b);\n    }\n    box.appendChild(E('h3',{},title));box.appendChild(list);\n    box.appendChild(E('div',{class:'tg-port-legend'},['10G+','2.5G+','1G','低于1G','未连接','未知'].map((x,i)=>E('span',{class:'tg-port-key tg-port-'+['fast','multi','gig','slow','down','unknown'][i]},x))));\n    box.appendChild(detail);if(selected)select(selected);else detail.appendChild(E('p',{},'未获得端口数据'));\n    return box;\n}\nconst portSelections=new Map();\nfunction nicPanel(hardware, network, stale) {")
 start=q.index("function nicPanel(hardware, network, stale) {")
 end=q.index("\nfunction parseLocalCpu",start)
 q=q[:start]+"""function nicPanel(hardware, network, stale) {
    const nics=hardware && Array.isArray(hardware.nics)?hardware.nics:[];
    const ports=network&&Array.isArray(network.portDetails)?network.portDetails:[];
    const records=nics.length?nics.map(n=>({...n,...(ports.find(p=>p.name===n.name)||{})})):ports;
    const physical=records.filter(n=>n.virtual===false||n.virtual===0);
    const virtual=records.filter(n=>n.virtual===true||n.virtual===1);
    const unknown=records.filter(n=>!physical.includes(n)&&!virtual.includes(n));
    return E('section',{class:'tgeek-box tgeek-nic-hardware'},[
        ...(physical.length?[portTiles('OpenWrt 设备网卡',physical,network,stale,'physical')]:[]),
        ...(virtual.length?[portTiles('OpenWrt 虚拟网卡',virtual,network,stale,'virtual')]:[]),
        ...(unknown.length?[portTiles('本机接口 · 硬件类型未确认',unknown,network,stale,'unknown')]:[]),
        ...(!records.length?[E('p',{},'等待网卡采样')]:[])
    ]);
}
"""+q[end:]
 pp("                    hostPorts.replaceChildren(E('h3', {}, 'PVE 宿主物理网卡 · '+data.host), ...ports.map(p => E('div',{class:'tgeek-nic-row'},[E('strong',{},p.name),E('span',{},(p.carrier===true||p.carrier===1||p.carrier==='1'?'已连接':'未连接')+' · '+(Number(p.speed)>0?p.speed+' Mbps':'速率未提供')+' · '+(p.duplex==='full'?'全双工':p.duplex==='half'?'半双工':'双工未提供'))])), ...(ports.length?[]:[E('p',{},'宿主未返回物理网卡数据')]));","                    hostPorts.replaceChildren(portTiles('PVE 宿主物理网卡 · '+data.host,ports,null,false,'pve'));")
 pp("function updateNetworkPanel(root, network, stale) {","function updateNetworkPanel(root, network, stale) {\n    if(!root)return;")
 pp("updateNetworkPanel(net, sampled, rateStale);","updateNetworkPanel(net, sampled, rateStale);\n                        const oldNic=root.querySelector('.tgeek-nic-hardware');\n                        if(oldNic&&root.closest('.tgeek-monitor-ports'))oldNic.replaceWith(nicPanel(this.hardwareData,sampled,rateStale));")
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
 patch(" place(tree,20,36);", " place(tree,20,36);\n"+" // Visual ranks only: no changes to discovered parent, link, or evidence.\n const depths=new Map(), layers=new Map(), leaves=[];\n function visitLayer(n,depth){\n  if(depths.has(n.id))return;\n  depths.set(n.id,depth);\n  const kids=children.get(n.id)||[];\n  if(n.kind==='client'&&!kids.length&&n!==root)leaves.push(n);\n  else {if(!layers.has(depth))layers.set(depth,[]);layers.get(depth).push(n);}\n  kids.forEach(c=>visitLayer(c,depth+1));\n }\n visitLayer(root,0);\n if(depths.size===positioned.size){\n  const maxDepth=Math.max(0,...layers.keys()),rows=[];\n  for(let depth=0;depth<=maxDepth;depth++)if(layers.has(depth))rows.push(layers.get(depth));\n  const infraWidth=Math.max(pitch,...rows.map(row=>row.length*pitch));\n  const capacity=Math.max(1,Math.floor(Math.max(infraWidth,availableWidth-40)/pitch));\n  for(let i=0;i<leaves.length;i+=capacity)rows.push(leaves.slice(i,i+capacity));\n  const width=Math.max(pitch,...rows.map(row=>row.length*pitch));\n  const fresh=new Map();\n  rows.forEach((row,rank)=>{\n   let x=20+(width-row.length*pitch)/2+pitch/2;\n   row.forEach(n=>{fresh.set(n.id,{...n,x,y:36+rank*levelStep+cardTop,zone:'main'});x+=pitch;});\n  });\n  // Route long edges outside intervening cards using alternating side gutters.\n  // Parent identifiers and evidence styles remain untouched.\n  let lane=0;\n  for(const n of fresh.values()){\n   const p=fresh.get(n.parent);if(!p||n.edgeHidden)continue;\n   const start=p.y+cardHeight-cardTop,end=n.y-cardTop;\n   if(end-start>levelStep-cardHeight+2){\n    const offset=5+(lane%5)*3;const side=lane++%2===0?offset:width+40-offset;\n    n.edge='M '+p.x+' '+start+' V '+(start+7)+' H '+side+' V '+(end-8)+' H '+n.x+' V '+end;\n   }\n  }\n  positioned.clear();for(const [id,n]of fresh)positioned.set(id,n);\n  tree.width=width;tree.height=Math.max(cardHeight,(rows.length-1)*levelStep+cardHeight);\n }\n")
 patch("  this.details=E('details',{open:''},", """  const toolbar=this.content.querySelector('.tgeek-nettop-toolbar');
  const controls=Array.from(toolbar.children);
  // Keep zoom, fit, fullscreen, refresh and the tools toggle in preview.
  const advanced=E('div',{class:'tg-topology-advanced',hidden:''});
  const toggle=E('button',{type:'button',class:'cbi-button','aria-expanded':'false',click:()=>{
   const open=advanced.hidden;advanced.hidden=!open;toggle.setAttribute('aria-expanded',String(open));toggle.textContent=open?'收起工具':'更多工具';
  }},'更多工具');
  controls.forEach((el,i)=>{if(![1,2,3,5,6,11].includes(i))advanced.appendChild(el);});
  toolbar.appendChild(toggle);toolbar.after(advanced);
  this.details=E('details',{open:''},""")
 topology.write_text(t)
 # Verify the generated scripts, not only the source wrappers.
 import subprocess
 for generated in (panel,topology,dashboard):
  subprocess.run(["node","--check",str(generated)],check=True)

 print("Embedded Panel r50:",len(list(a.output.rglob("*"))),"paths")
if __name__=="__main__":main()
