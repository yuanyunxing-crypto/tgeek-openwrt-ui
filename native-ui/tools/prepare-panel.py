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
          '.tgeek-monitor-ports .tgeek-inventory,.tgeek-monitor-ports .tgeek-overview-column:last-child,.tgeek-monitor-ports .tgeek-overview-column:first-child>.tgeek-box:not(.tgeek-nic-hardware):not(.tgeek-network-live){display:none!important}.tgeek-monitor-ports .tgeek-nic-hardware{order:-1}.tgeek-monitor-ports .tgeek-dashboard,.tgeek-monitor-ports .tgeek-panel,.tgeek-monitor-ports .tgeek-overview-columns,.tgeek-monitor-ports .tgeek-overview-column,.tgeek-monitor-ports .tgeek-nic-hardware,.tgeek-monitor-ports .tgeek-pve-host-ports,.tgeek-monitor-ports .tgeek-network-live,.tgeek-monitor-ports .tg-port-panel,.tgeek-monitor-ports .tg-port-detail,.tgeek-monitor-ports .tg-port-grid{height:auto!important;max-height:none!important;min-height:0!important;overflow:visible!important;flex-shrink:0!important}.tgeek-monitor-ports .tgeek-overview-column>.tgeek-box{flex:0 0 auto!important}.tgeek-monitor-ports .tgeek-net-cards,.tgeek-monitor-ports .tgeek-net-card{height:auto!important;max-height:none!important;overflow:visible!important}';
        const root = E('div', {class:'tgeek-dashboard tgeek-layout-compact'}, [E('style', {}, css+scoped+(scope === 'hardware' ? '@media(max-width:900px){html:has(.tgeek-monitor-hardware),body:has(.tgeek-monitor-hardware),.tgeek-monitor-hardware,.tgeek-monitor-hardware .tgeek-dashboard,.tgeek-monitor-hardware .tgeek-persistent-modules,.tgeek-monitor-hardware .tgfm-root,.tgeek-monitor-hardware .tgeek-mosdns-summary{overflow-anchor:none}}' : '')), inventoryNode, slot, extras]);""")
 replace("const slot = E('div', {}, [panel.render(data[0], data[1], true)]);","const slot = E('div', {}, [panel.render(data[0], data[1], true)]);")
 replace("return panel.loadInitial().then(result => [result, {}]);","return Promise.all([panel.loadInitial(),panel.loadPveEnvironment()]).then(([result,env]) => (env.supported&&env.enabled&&env.configured?panel.loadPveSample():Promise.resolve({ok:false,state:'disabled',output:''})).then(pve=>[{...result,pveInitial:pve,pveEnvironment:env},{}]));")
 replace("panel.diskDetails(data[0])","panel.diskDetails(data[0].pveInitial && data[0].pveInitial.ok ? {output:data[0].pveInitial.output,stale:false} : data[0])")
 replace("if (root.isConnected && Math.abs(window.scrollY - pageScroll) > 2)","if (!window.matchMedia('(max-width: 900px)').matches && root.isConnected && Math.abs(window.scrollY - pageScroll) > 2)")
 dashboard.write_text(s)
 acl=a.output/"usr/share/rpcd/acl.d/tgeek-panel.json"
 grants=json.loads(acl.read_text())
 grants["tgeek-panel"]["read"]["ubus"]["tgeek-pve-pair"]=["sample","status"]
 grants["tgeek-panel"]["read"].setdefault("file",{}).update({"/proc/sys/net/netfilter/nf_conntrack_count":["read"],"/proc/sys/net/netfilter/nf_conntrack_max":["read"]})
 grants["tgeek-panel"]["read"]["ubus"].setdefault("file",[])
 if "read" not in grants["tgeek-panel"]["read"]["ubus"]["file"]:grants["tgeek-panel"]["read"]["ubus"]["file"].append("read")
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
        ...(physical.length?[portTiles('物理网卡',physical,network,stale,'physical')]:[]),
        ...(virtual.length?[portTiles('OpenWrt 虚拟网卡',virtual,network,stale,'virtual')]:[]),
        ...(unknown.length?[portTiles('本机接口 · 硬件类型未确认',unknown,network,stale,'unknown')]:[]),
        ...(!records.length?[E('p',{},'等待网卡采样')]:[])
    ]);
}
"""+q[end:]
 pp("                    hostPorts.replaceChildren(E('h3', {}, 'PVE 宿主物理网卡 · '+data.host), ...ports.map(p => E('div',{class:'tgeek-nic-row'},[E('strong',{},p.name),E('span',{},(p.carrier===true||p.carrier===1||p.carrier==='1'?'已连接':'未连接')+' · '+(Number(p.speed)>0?p.speed+' Mbps':'速率未提供')+' · '+(p.duplex==='full'?'全双工':p.duplex==='half'?'半双工':'双工未提供'))])), ...(ports.length?[]:[E('p',{},'宿主未返回物理网卡数据')]));","                    hostPorts.replaceChildren(portTiles('PVE 宿主物理网卡 · '+data.host,ports,null,false,'pve'));")
 pp("function updateNetworkPanel(root, network, stale) {","function updateNetworkPanel(root, network, stale) {\n    if(!root)return;")
 pp("updateNetworkPanel(net, sampled, rateStale);","updateNetworkPanel(net, sampled, rateStale);\n                        const oldNic=root.querySelector('.tgeek-nic-hardware');\n                        if(oldNic&&root.closest('.tgeek-monitor-ports'))oldNic.replaceWith(nicPanel(this.hardwareData,sampled,rateStale));")
 pp("function portTiles(title, entries, network, stale, selectionKey) {","function portJack(color) {\n    const ns='http://www.w3.org/2000/svg';\n    function el(tag,attrs){const n=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,String(v)));return n;}\n    const svg=el('svg',{viewBox:'0 0 48 46',width:48,height:46,'aria-hidden':'true',focusable:'false'});\n    svg.style.cssText='display:block;width:48px;height:46px;flex:none;margin:0 auto';\n    svg.appendChild(el('rect',{x:1,y:1,width:46,height:44,rx:5,fill:color}));\n    svg.appendChild(el('path',{d:'M9 8 H39 V26 H32 V32 H16 V26 H9 Z',fill:'#243A31','fill-opacity':'.58'}));\n    for(let j=0;j<8;j++)svg.appendChild(el('rect',{x:11+j*3.5,y:10,width:2,height:7,fill:'#e4eee8','fill-opacity':'.85'}));\n    return svg;\n}\nconst portColors={fast:'#299cb0',multi:'#39b77d',gig:'#a5c94c',slow:'#d5a04c',down:'#9ca3af',unknown:'#b7bdc5'};\nfunction portTiles(title, entries, network, stale, selectionKey) {")
 pp("const box=E('div',{class:'tg-port-panel'});","const box=E('div',{class:'tg-port-panel'},[E('style',{}, \".tg-port-panel{margin:0 0 12px;min-width:0;font-weight:400}.tg-port-panel h3{font-size:15px;font-weight:500;margin:0 0 12px}.tg-port-panel .tg-port-grid{display:flex!important;justify-content:center;align-items:flex-start;flex-wrap:wrap;gap:10px;padding:15px 8px;background:var(--background-color-medium,#f5f7fa);border-radius:7px}.tg-port-panel .tg-port-tile{display:flex!important;flex-direction:column;align-items:center;justify-content:flex-start;gap:5px;box-sizing:border-box;width:76px;min-width:0;min-height:90px;padding:6px 3px;border:1px solid transparent;border-radius:6px;background:transparent!important;color:var(--text-color-highest,inherit);font:inherit;text-align:center;box-shadow:none;white-space:normal}.tg-port-panel .tg-port-tile[aria-pressed=true]{border-color:var(--primary-color-high,#2D5092);background:var(--background-color-high,#fff)!important}.tg-port-panel .tg-port-name{font-size:13px;font-weight:500;overflow-wrap:anywhere}.tg-port-panel .tg-port-tile small{font-size:11px;color:var(--text-color-medium,#64748b)}.tg-port-panel .tg-port-legend{display:flex!important;align-items:center;flex-wrap:wrap;gap:12px;margin:12px 0 14px;font-size:12px}.tg-port-panel .tg-port-key{display:inline-flex;align-items:center;gap:5px}.tg-port-panel .tg-port-key:before{display:none!important;content:none!important}.tg-port-panel .tg-port-fields{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:12px}.tg-port-panel .tg-port-fields>div,.tg-port-panel .tg-port-logical{display:flex;flex-direction:column;gap:4px;overflow-wrap:anywhere}.tg-port-panel .tg-port-fields small,.tg-port-panel .tg-port-logical small{font-size:11px;color:var(--text-color-medium,#64748b)}.tg-port-panel .tg-port-detail{border-top:1px solid var(--border-color-medium,#ddd);padding-top:12px}.tg-port-panel .tg-port-detail h4{font-size:14px;font-weight:500;margin:0 0 12px}.tg-port-panel .tg-port-logical{margin-top:10px}@media(max-width:480px){.tg-port-panel .tg-port-fields{grid-template-columns:repeat(2,minmax(0,1fr))}.tg-port-panel .tg-port-grid{gap:4px}.tg-port-panel .tg-port-tile{width:68px}}\")]);")
 pp("const list=E('div',{class:'tg-port-grid'});","const list=E('div',{class:'tg-port-grid',style:'display:flex;flex-wrap:wrap;justify-content:center;gap:10px;padding:15px 8px;background:var(--background-color-medium,#f5f7fa);border-radius:7px'});")
 pp("const speed=p=>!stale&&connected(p)&&Number(p.speed)>0?(Number(p.speed)>=1000?Number(p.speed)/1000+' GbE':p.speed+' Mbps'):'—';","const speed=p=>!stale&&connected(p)&&Number(p.speed)>0?(Number(p.speed)>=1000?Number(p.speed)/1000+' GbE':p.speed+' Mbps'):!stale&&known(p)&&!connected(p)?'未连接':'—';")
 pp("E('span',{class:'tg-port-name'},p.name),E('span',{class:'tg-port-jack','aria-hidden':'true'},E('span')),E('small',{},speed(p))","portJack(portColors[state(p)]),E('span',{class:'tg-port-name'},p.name),E('small',{},speed(p))")
 pp("E('span',{class:'tg-port-key tg-port-'+['fast','multi','gig','slow','down','unknown'][i]},x)","E('span',{class:'tg-port-key'},[E('span',{'aria-hidden':'true',style:'display:inline-block;width:10px;height:10px;border-radius:50%;background:'+portColors[['fast','multi','gig','slow','down','unknown'][i]]}),x])")
 pp("const links=network?network.details.filter(d=>","const links=network? (network.details||[]).filter(d=>")
 pp("function portTiles(title, entries, network, stale, selectionKey) {","function refreshPortPanel(current,next){\n    if(!current||!next)return;\n    const existing=Array.from(current.querySelectorAll('.tg-port-panel'));\n    const incoming=Array.from(next.querySelectorAll('.tg-port-panel'));\n    const sig=nodes=>nodes.map(p=>p.dataset.group+':'+Array.from(p.querySelectorAll('[data-port]')).map(b=>b.dataset.port).join(',')).join('|');\n    if(sig(existing)!==sig(incoming)||!existing.length){current.replaceWith(next);return;}\n    for(let i=0;i<existing.length;i++)existing[i]._tgUpdate(incoming[i]._tgSample);\n}\nfunction portTiles(title, entries, network, stale, selectionKey) {")
 pp("let selected=entries.find(p=>p.name===portSelections.get(selectionKey))||entries[0];","box.dataset.group=selectionKey;\n    let selected=entries.find(p=>p.name===portSelections.get(selectionKey))||entries[0];")
 pp("click:()=>select(p)","click:()=>select(entries.find(x=>x.name===p.name))")
 pp("detail.replaceChildren(E('h4',{},p.name+' · 端口详情'),E('div',{class:'tg-port-fields'},[","const next=E('div',{},[E('h4',{},p.name+' · 端口详情'),E('div',{class:'tg-port-fields'},[")
 pp("E('small',{},'累计 RX '+formatBytes(d.rx)+' · TX '+formatBytes(d.tx))])));","E('small',{},'累计 RX '+formatBytes(d.rx)+' · TX '+formatBytes(d.tx))]))]);\n        if(detail.innerHTML!==next.innerHTML)detail.replaceChildren(...Array.from(next.childNodes));")
 pp("box.appendChild(detail);if(selected)select(selected);else detail.appendChild(E('p',{},'未获得端口数据'));","box.appendChild(detail);if(selected)select(selected);else detail.appendChild(E('p',{},'未获得端口数据'));\n    box._tgSample={entries,network,stale};\n    box._tgUpdate=function(sample){entries=sample.entries;network=sample.network;stale=sample.stale;box._tgSample=sample;\n        for(const b of list.children){const p=entries.find(x=>x.name===b.dataset.port);if(!p)continue;const color=b.querySelector('svg rect');if(color)color.setAttribute('fill',portColors[state(p)]);b.className='tg-port-tile tg-port-'+state(p);b.title=p.name+' · '+speed(p);const label=b.querySelector('small');if(label&&label.textContent!==speed(p))label.textContent=speed(p);}\n        select(entries.find(p=>p.name===portSelections.get(selectionKey))||entries[0]);\n    };")
 pp("if(oldNic&&root.closest('.tgeek-monitor-ports'))oldNic.replaceWith(nicPanel(this.hardwareData,sampled,rateStale));","if(oldNic&&root.closest('.tgeek-monitor-ports'))refreshPortPanel(oldNic,nicPanel(this.hardwareData,sampled,rateStale));")
 pp("old.replaceWith(nicPanel(this.hardwareData, this.networkData || {interfaces:[],wanTotals:{},portDetails:[]}, !!this.dataStale));","refreshPortPanel(old,nicPanel(this.hardwareData, this.networkData || {interfaces:[],wanTotals:{},portDetails:[]}, !!this.dataStale));")
 pp("hostPorts.replaceChildren(portTiles('PVE 宿主物理网卡 · '+data.host,ports,null,false,'pve'));","const next=portTiles('PVE 宿主物理网卡 · '+data.host,ports,null,false,'pve');\n                        const previous=hostPorts.querySelector('.tg-port-panel');\n                        if(previous&&Array.from(previous.querySelectorAll('[data-port]')).map(b=>b.dataset.port).join('|')===ports.map(p=>p.name).join('|'))previous._tgUpdate(next._tgSample);else hostPorts.replaceChildren(next);")
 pp("const detail=E('div',{class:'tg-port-detail','aria-live':'polite'});","const detail=E('div',{class:'tg-port-detail',hidden:''});\n    box.appendChild(E('style',{}, \".tg-port-panel .tg-port-grid{padding:10px 8px!important;gap:8px!important;align-items:stretch!important}.tg-port-panel .tg-port-tile{width:130px;min-height:0;padding:8px 5px;gap:3px}.tg-port-panel .tg-port-tile svg{width:38px!important;height:37px!important}.tg-port-panel .tg-port-preview{display:flex;flex-direction:column;gap:3px;width:100%;font-size:11px;font-weight:400;line-height:1.4;text-align:center}.tg-port-panel .tg-port-preview span{display:block;overflow-wrap:anywhere}.tg-port-panel .tg-port-preview .tg-port-rx{color:var(--primary-color-high,#2D5092)}.tg-port-panel .tg-port-preview .tg-port-tx{color:var(--primary-color-high,#2D5092)}.tg-port-panel .tg-port-preview .tg-port-source{color:var(--text-color-medium,#64748b);font-size:10px}.tg-port-panel .tg-port-detail[hidden]{display:none!important}.tg-port-panel .tg-port-detail:not([hidden]){display:block!important}.tg-port-panel .tg-port-hint{margin:4px 0;color:var(--text-color-medium,#64748b);font-size:11px}@media(max-width:480px){.tg-port-panel .tg-port-tile{width:112px;max-width:100%}}\"));")
 pp("let selected=entries.find(p=>p.name===portSelections.get(selectionKey))||entries[0];","let selected=entries.find(p=>p.name===portSelections.get(selectionKey))||null;\n    const linksFor=p=>network?(network.details||[]).filter(d=>d.device===p.name||d.l3===p.name||d.physicalLink?.nic===p.name||(d.bridgeLinks||[]).some(m=>m.name===p.name)):[];\n    const linkState=p=>stale?'样本过期':!known(p)?'未知':connected(p)?'已连接':'未连接';\n    function preview(p){\n        const links=linksFor(p);const d=links.length===1?links[0]:null;\n        const rate=v=>!stale&&connected(p)&&Number.isFinite(v)&&v>=0?formatRate(v*125000):'—';\n        return [linkState(p),'↓ '+rate(d?d.down:NaN),'↑ '+rate(d?d.upload:NaN),d?'逻辑接口 · '+d.name:links.length>1?'多个关联接口 · 见详情':'暂无独立流量数据'];\n    }\n    function updatePreview(b,p){const v=preview(p);b.querySelectorAll('.tg-port-preview > span').forEach((n,i)=>{if(n.textContent!==v[i])n.textContent=v[i]});}\n    function toggle(p){if(!p)return;if(selected&&selected.name===p.name){selected=null;portSelections.delete(selectionKey);select(null);}else select(p);}")
 pp("if(!p)return;selected=p;portSelections.set(selectionKey,p.name);\n        for(const b of list.children)b.setAttribute('aria-pressed',String(b.dataset.port===p.name));","selected=p||null;detail.hidden=!p;\n        for(const b of list.children){const open=!!p&&b.dataset.port===p.name;b.setAttribute('aria-pressed',String(open));b.setAttribute('aria-expanded',String(open));}\n        if(!p){portSelections.delete(selectionKey);return;}\n        portSelections.set(selectionKey,p.name);")
 pp("click:()=>select(entries.find(x=>x.name===p.name))","click:()=>toggle(entries.find(x=>x.name===p.name))")
 pp("portJack(portColors[state(p)]),E('span',{class:'tg-port-name'},p.name),E('small',{},speed(p))","portJack(portColors[state(p)]),E('span',{class:'tg-port-name'},p.name),E('small',{},speed(p)),E('span',{class:'tg-port-preview'},preview(p).map((v,i)=>E('span',{class:['tg-port-link','tg-port-rx','tg-port-tx','tg-port-source'][i]},v)))")
 pp("box.appendChild(detail);if(selected)select(selected);else detail.appendChild(E('p',{},'未获得端口数据'));","box.appendChild(E('p',{class:'tg-port-hint'},entries.length?'点击网口展开详情，再次点击收起':'未获得端口数据'));box.appendChild(detail);select(selected);")
 pp("if(label&&label.textContent!==speed(p))label.textContent=speed(p);","if(label&&label.textContent!==speed(p))label.textContent=speed(p);updatePreview(b,p);")
 pp("select(entries.find(p=>p.name===portSelections.get(selectionKey))||entries[0]);","select(entries.find(p=>p.name===portSelections.get(selectionKey))||null);")
 pp("const pveSample = rpc.declare({object:'tgeek-pve-pair',method:'sample',expect:{'':{}}});","const pveSample = rpc.declare({object:'tgeek-pve-pair',method:'sample',expect:{'':{}}});\nconst pveEnvironment = rpc.declare({object:'tgeek-pve-pair',method:'status',expect:{'':{}}});")
 pp("    loadPveSample() {","    loadPveEnvironment() { return pveEnvironment().catch(()=>({supported:false,enabled:false,configured:false})); },\n    loadPveSample() {")
 pp("if (!this.pveCpuPoll) {","if (result?.pveEnvironment?.supported===true && result.pveEnvironment.enabled===true && result.pveEnvironment.configured===true && !this.pveCpuPoll) {")
 pp("root.appendChild(E('section',{class:'tgeek-box tgeek-pve-host-ports'},[]));","if(result?.pveEnvironment?.supported===true && result.pveEnvironment.enabled===true && result.pveEnvironment.configured===true)root.appendChild(E('section',{class:'tgeek-box tgeek-pve-host-ports'},[]));")
 pp("const pveNodes = pvePanel(initialPve && initialPve.ok ? initialPve.output : stale ? null : output, this.pveTrend, now);","const pveNodes = result?.pveEnvironment?.supported===true && result.pveEnvironment.enabled===true && result.pveEnvironment.configured===true ? pvePanel(initialPve && initialPve.ok ? initialPve.output : stale ? null : output, this.pveTrend, now) : [];")
 pp(",\n            E('footer', { class: 'tgeek-unified-footer' }, [\n                E('strong', {}, '钛极科技 · TGEEK'),\n                ' · 智生活 高效率 · ',\n                E('span', {}, [\n                    E('a', { href: 'https://www.tgeektech.com', target: '_blank', rel: 'noopener noreferrer' }, 'www.tgeektech.com'),\n                    ' · ',\n                    E('a', { href: 'mailto:support@tgeektech.com' }, 'support@tgeektech.com')\n                ])\n            ])", "")
 panel.write_text(q)
 # Gate every embedded PVE network path, including topology and legacy sensor reads.
 pve_script=a.output/"usr/libexec/tgeek-panel-pve"
 pve_src=pve_script.read_text()
 gate='case "$(sh /usr/libexec/tgeek-pve-environment 2>/dev/null)" in pve|qemu_candidate) ;; *) exit 0;; esac\n'
 if pve_src.count("pve_enabled=$(uci")!=1:raise ValueError("PVE shell gate anchor missing")
 pve_script.write_text(pve_src.replace("pve_enabled=$(uci",gate+"pve_enabled=$(uci"))
 pve_topology=a.output/"usr/libexec/tgeek-topology-pve.lua"
 pve_lua=pve_topology.read_text()
 pve_gate="local env=io.popen('sh /usr/libexec/tgeek-pve-environment 2>/dev/null');local kind=env and env:read('*l');if env then env:close() end;if kind~='pve' and kind~='qemu_candidate' then return end\n"
 if pve_lua.count("if config('pve_enabled')~='1'then return end")!=1:raise ValueError("PVE topology gate anchor missing")
 pve_topology.write_text(pve_lua.replace("if config('pve_enabled')~='1'then return end",pve_gate+"if config('pve_enabled')~='1'then return end"))

 # Passive Web/unmanaged fallback uses existing bounded traffic snapshot only.
 access_file=a.output/"usr/share/tgeek-panel/topology-access.lua"
 access_src=access_file.read_text()
 if not access_src.endswith("return M\n"):raise ValueError("access module anchor missing")
 access_file.write_text(access_src[:-len("return M\n")]+"-- Router-visible traffic proves activity, not downstream physical location.\nfunction M.inferPassiveAccess(out,contains)\n local map={};for _,n in ipairs(out.nodes)do map[n.id]=n end\n local rates={}\n local f=io.open('/tmp/tgeek-panel/traffic/devices.snapshot','rb')\n local up=io.open('/proc/uptime','r');local uptime=up and tonumber((up:read('*l') or ''):match('^[%d.]+'));if up then up:close() end\n if f then\n  local raw=f:read(49153) or '';f:close()\n  local stamp=tonumber(raw:match('TGEEK_DEVICE_SAMPLE\\t[%d.]+\\t([%d.]+)'))\n  if #raw<=49152 and uptime and stamp and uptime>=stamp and uptime-stamp<=15 and raw:find('TGEEK_DEVICE_STATUS\\tcomplete\\t',1,true) then\n   for m,rx,tx,at in raw:gmatch('TGEEK_DEVICE_RATE\\t([%x:]+)\\t([%d.]+)\\t([%d.]+)\\t([%d.]+)')do\n    rx,tx,at=tonumber(rx),tonumber(tx),tonumber(at)\n    if rx and tx and at==stamp and (rx>0 or tx>0) then rates[m:lower()]={rx=rx,tx=tx} end\n   end\n  end\n end\n local inferred=0\n for _,n in ipairs(out.nodes)do\n  local i=n.info or {};local rate=rates[(i.mac or ''):lower()]\n  if n.kind=='client' and rate then\n   i.passive_traffic_at=out.sampled_at;i.passive_rx_rate=rate.rx;i.passive_tx_rate=rate.tx\n   if n.state=='lease_only'or n.state=='static_only'or n.state=='unknown'or n.state=='asus_unverified' then n.state='recent' end\n  end\n  -- Keep actual port, current wireless and remembered attachment evidence.\n  if n.kind=='client' and n.link=='subnet' and not i.switch_port and not i.ap_association and not i.medium_conflict and not i.pve_vm and not i.pve_ambiguous and not i.manual_parent and i.connection_medium~='wireless' and (rate or n.state=='recent') then\n   local iface=map[i.subnet_access]\n   if iface and iface.info.role=='access' then\n    local candidates={}\n    for _,sw in ipairs(out.nodes)do\n     local si=sw.info or {};local at=tonumber(si.web_probe_at)\n     local currentWeb=sw.state=='web_online' and si.web_reachable==true and at and at<=out.sampled_at and out.sampled_at-at<=90\n     local currentManaged=sw.state=='sampled' and not si.synthetic and not si.historic_branch\n     local inferredSwitch=si.synthetic==true and si.inference_kind=='multiple_aps_same_lan'\n     if sw.kind=='switch' and (currentWeb or currentManaged or inferredSwitch) and (si.management_access==iface.id or sw.parent==iface.id) then\n      local same=inferredSwitch\n      for _,p in ipairs(list(iface.info.addresses))do\n       for _,a in ipairs(list(si.addresses))do if contains(p,a) then\n        for _,b in ipairs(list(i.addresses))do if contains(p,b) then same=true end end\n       end end\n      end\n      if same then candidates[#candidates+1]=sw end\n     end\n    end\n    if #candidates==1 then\n     n.parent=candidates[1].id;n.link='inference';i.display_switch=candidates[1].id;i.attachment_pending=true;i.passive_switch_inferred=true\n     n.evidence=(rate and '近期终端流量 + ' or '邻居近期应答 + ')..'同一 LAN 唯一交换机候选；仅展示推断，未确认物理端口或有线/无线介质'\n     inferred=inferred+1\n    elseif #candidates>1 then i.display_switch_candidates=#candidates end\n   end\n  end\n end\n out.counts.passive_switch_inferred=inferred\n return out\nend\n"+"return M\n")
 normalize_file=a.output/"usr/libexec/tgeek-topology-normalize.lua"
 normalize_src=normalize_file.read_text()
 access_anchor="result=access.inferApUplinks(result,previous);result=access.finalizeClients(result,evidence.contains)"
 if normalize_src.count(access_anchor)!=2:raise ValueError("passive access anchor missing")
 normalize_file.write_text(normalize_src.replace(access_anchor,"result=access.inferApUplinks(result,previous);result=access.inferPassiveAccess(result,evidence.contains);result=access.finalizeClients(result,evidence.contains)"))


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
   if(!this.fullscreenShell)choice.zoom=embeddedZoom(size.width,choice.layout.width,typeof window!=='undefined'&&window.innerWidth>900,this.embeddedFitRequested);""")
 patch("if(!this.fullscreenShell&&typeof window!=='undefined')this.viewport.style.setProperty('--tgeek-nettop-height',Math.round(Math.min(size.height,Math.max(280,this.layout.height*this.zoom+20)))+'px');","if(!this.fullscreenShell)this.viewport.style.removeProperty('--tgeek-nettop-height');")
 # The standalone viewport is the only outer frame. Do not draw a duplicate
 # SVG frame around the single logical/physical region; retain its caption.
 patch("""drawing.appendChild(svg('rect',{x:zone.x,y:zone.y,width:zone.width,height:zone.height,rx:12,fill:zone===l.zones[0]?'var(--background-color-high, #fbfdff)':'var(--background-color-medium, #f8fafc)',stroke:'var(--border-color-medium, #e7edf5)'}));""","""if(l.zones.length>1)drawing.appendChild(svg('rect',{x:zone.x,y:zone.y,width:zone.width,height:zone.height,rx:12,fill:zone===l.zones[0]?'var(--background-color-high, #fbfdff)':'var(--background-color-medium, #f8fafc)',stroke:'var(--border-color-medium, #e7edf5)'}));""")
 patch("this.surfaceOffset={x:Math.max(0,(w-rw)/2),y:Math.max(0,(h-rh)/2)};","this.surfaceOffset={x:Math.max(0,(w-rw)/2),y:this.fullscreenShell?Math.max(0,(h-rh)/2):8};")
 patch("height:'+Math.max(h,rh)+'px'","height:'+Math.max(h,rh+this.surfaceOffset.y+8)+'px'")
 patch("const pitch=cardWidth+8,gutter=12,levelStep=cardHeight+22,rowGap=12,weights=new Map();","const pitch=cardWidth+16,gutter=20,levelStep=cardHeight+32,rowGap=18,weights=new Map();")
 patch("const limit=Math.max(pitch,budget-(source.length>1?gutter:0));","const limit=Math.max(pitch,budget-(source.length>1?gutter:0));\n  // Each terminal group owns its own subtree and a dedicated left-side wiring lane.\n  if(source.every(c=>c.kind==='client'&&!(children.get(c.id)||[]).length)){\n   const columns=Math.max(1,Math.min(Math.ceil(source.length/2),Math.floor((limit-gutter)/pitch)));\n   const rows=[];\n   for(let i=0;i<source.length;i+=columns){const kids=source.slice(i,i+columns).map(c=>measure(c,pitch,false));rows.push({kids,width:kids.length*pitch,height:cardHeight});}\n   // One row for small groups when they fit; otherwise two or more as space requires.\n   if(source.length<=4&&source.length*pitch+gutter<=limit){const kids=source.map(c=>measure(c,pitch,false));rows.splice(0,rows.length,{kids,width:kids.length*pitch,height:cardHeight});}\n   return {n,rows,wrap:rows.length>1,width:Math.max(...rows.map(r=>r.width))+gutter,height:levelStep+rows.length*cardHeight+(rows.length-1)*rowGap};\n  }")
 patch("const share=logicalView&&(bareRouter||['vm_router','hypervisor'].includes(n.kind))&&width>=items.length*pitch;","const share=width>=items.length*pitch;")
 patch("const switchBranch=item.kind==='switch'||item.info.manual_icon==='switch';\n    const terminals=switchBranch?(children.get(item.id)||[]).filter(kid=>!children.has(kid.id)).length:0;\n    const leafWidth=terminals>1?terminals*pitch+gutter:0;","const terminals=(children.get(item.id)||[]).filter(kid=>kid.kind==='client'&&!children.has(kid.id)).length;\n    const leafWidth=terminals>1?Math.min(terminals,Math.max(1,Math.floor((width-gutter)/pitch)))*pitch+gutter:0;")
 patch("row=rows.find(row=>row.width+child.width<=width&&row.height>=child.height);","row=rows.find(row=>row.width+child.width<=width);")
 patch("const bus=parent.x,join=n.y-cardTop-9;","const bus=parent.left+6,join=n.y-cardTop-12;")
 patch("let childLeft=left+inset+(box.width-inset-row.width)/2;","const spare=Math.max(0,box.width-inset-row.width),gap=row.kids.length>1?spare/row.kids.length:0;\n   let childLeft=left+inset+(row.kids.length>1?gap/2:spare/2);")
 patch("childLeft+=child.width;","childLeft+=child.width+gap;")
 patch("const tree=measure(root,Math.max(pitch+gutter,availableWidth-40)),positioned=new Map();","const tree=measure(root,Math.max(pitch+gutter,availableWidth-40)),positioned=new Map();\n if(tree.width<availableWidth-40)tree.width=availableWidth-40;")
 patch("  this.details=E('details',{open:''},","  const toolbar=this.content.querySelector('.tgeek-nettop-toolbar');\n  const controls=Array.from(toolbar.children);\n  const advanced=E('div',{class:'tg-topology-advanced',hidden:''});\n  const toggle=E('button',{type:'button',class:'cbi-button','aria-expanded':'false',click:()=>{\n   const open=advanced.hidden;advanced.hidden=!open;toggle.setAttribute('aria-expanded',String(open));toggle.textContent=open?'收起':'更多';\n  }},'更多');\n  controls.forEach((el,i)=>{if(![1,2,3,5,6,11].includes(i))advanced.appendChild(el);});\n  controls[5].textContent='适应';controls[6].textContent='全屏';\n  const compact=E('small',{class:'tg-compact-status',role:'status'},'采集中');\n  const title=E('span',{class:'tg-compact-title'},'网络拓扑');\n  toolbar.prepend(title);toolbar.append(toggle,compact);toolbar.after(advanced);\n  const info=E('div',{class:'tg-topology-info'});\n  const legend=Array.from(this.content.children).find(e=>e!==this.mediumSummary&&e.classList.contains('tgeek-nettop-legend'));\n  const notes=this.content.querySelector('.tgeek-nettop-notes');\n  info.append(this.message,this.mediumSummary,this.pveSummary);if(legend)info.appendChild(legend);if(notes)info.appendChild(notes);\n  advanced.appendChild(info);\n  const syncStatus=()=>{const msg=this.message.textContent||'';const warning=/过期|不可用|失败|无法/.test(msg);const at=this.data?.sampled_at;compact.textContent=warning?'采样异常':this.collecting||this.busy?'采集中':Number.isFinite(at)?'采样 '+new Date(at*1000).toLocaleTimeString():'采集中';compact.title=msg;compact.dataset.warning=String(warning);};\n  new MutationObserver(syncStatus).observe(this.message,{childList:true,characterData:true,subtree:true});syncStatus();\n  this.content.prepend(E('style',{},\".tgeek-nettop .tg-compact-title{font-size:15px;font-weight:500;white-space:nowrap;margin-right:8px}.tgeek-nettop .tg-compact-status{margin-left:auto;min-width:0;max-width:230px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:11px;color:var(--text-color-medium,#64748b)}.tgeek-nettop .tg-compact-status[data-warning=true]{color:var(--error-color-high,#b45309)}.tgeek-nettop .tgeek-nettop-toolbar{gap:5px!important;margin:0 0 6px!important;flex-wrap:nowrap!important;overflow-x:auto;align-items:center}.tgeek-nettop .tgeek-nettop-toolbar>button{flex:none;min-height:30px;padding:4px 8px;white-space:nowrap!important;font-weight:400}.tgeek-nettop .tg-topology-advanced[hidden]{display:none!important}.tgeek-nettop .tg-topology-advanced:not([hidden]){display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:6px}.tgeek-nettop .tg-topology-info{flex:1 1 100%;display:grid;gap:3px;min-width:0}.tgeek-nettop .tg-topology-info small{font-size:11px;line-height:1.5}.tgeek-nettop>details>summary{display:none!important}.tgeek-nettop-fullscreen .tgeek-nettop-tools-open .tg-topology-advanced:not([hidden]){display:flex!important}@media(max-width:900px){.tgeek-nettop .tg-compact-title{font-size:13px;margin-right:2px}.tgeek-nettop .tg-compact-status{display:none}.tgeek-nettop .tgeek-nettop-toolbar>button{min-height:36px!important;padding:3px 7px}}\"));\n  this.details=E('details',{open:''},")
 patch("function adaptiveLayout(","function embeddedZoom(width,layoutWidth,desktop,fitRequested){\n return desktop&&!fitRequested?.85:Math.max(.85,Math.min(2,(width-24)/layoutWidth));\n}\nfunction adaptiveLayout(")
 patch("  if(!this.data)return;this.autoFit=true;this.draw(true);","  if(!this.data)return;if(!this.fullscreenShell)this.embeddedFitRequested=true;this.autoFit=true;this.draw(true);")
 topology.write_text(t)

 # Web switch HTTP authentication; no credential exposure in RPC status or process arguments.
 web_file=a.output/"www/luci-static/resources/tgeek/switches.js"
 web_src=web_file.read_text()
 if web_src.count("'web_fdb','terminal_ports'];")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("'web_fdb','terminal_ports'];","'web_fdb','terminal_ports','web_auth'];")
 if web_src.count("'Web 管理 · 导入 MAC 表'")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("'Web 管理 · 导入 MAC 表'","'Web 管理 · 账号认证 / MAC 表'")
 if web_src.count("   const fdb=E('textarea'")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("   const fdb=E('textarea'","   const webAuth=E('select',{},[E('option',{value:'none'},'无需认证 / 手动导入'),E('option',{value:'http'},'HTTP Basic / Digest 自动协商')]);\n   webAuth.value=row.web_auth||'none';\n   const webUser=field('username','text','Web 登录账号');\n   const webPassword=field('password','password',row.web_has_password?'留空保留已保存密码':'Web 登录密码');\n   webPassword.value='';\n   const webCredentials=E('div',{},[inputRow('Web 用户名',webUser),inputRow('Web 密码',webPassword),E('p',{},'仅对同一内网管理地址发起只读 HTTP 认证请求，不跳转。HTTP 明文认证有风险，优先 HTTPS。普通网页登录表单需要对应品牌/型号适配，暂不支持自动表单登录。')]);\n   const authToggle=()=>{webCredentials.hidden=webAuth.value!=='http';};\n   webAuth.addEventListener('change',authToggle);authToggle();\n   const fdb=E('textarea'")
 if web_src.count("inputRow('管理网址',webUrl),login,inputRow('MAC 表',fdb)")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("inputRow('管理网址',webUrl),login,inputRow('MAC 表',fdb)","inputRow('管理网址',webUrl),inputRow('Web 认证',webAuth),webCredentials,login,inputRow('MAC 表（可选）',fdb)")
 if web_src.count("save(ip,label.value.trim(),method,username.value,password.value,\n     privacy.value,community.value,enabled.checked,webUrl.value.trim(),fdb.value,terminalPorts.value)")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("save(ip,label.value.trim(),method,username.value,password.value,\n     privacy.value,community.value,enabled.checked,webUrl.value.trim(),fdb.value,terminalPorts.value)","save(ip,label.value.trim(),method,method==='web'?webUser.value.trim():username.value,method==='web'?webPassword.value:password.value,\n     privacy.value,community.value,enabled.checked,method==='web'?(webUrl.value.trim()||'http://'+ip):webUrl.value.trim(),fdb.value,terminalPorts.value,webAuth.value)")
 if web_src.count("const url=new URL(webUrl.value.trim());")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("const url=new URL(webUrl.value.trim());","const url=new URL(webUrl.value.trim()||'http://'+address.value.trim());")
 web_file.write_text(web_src)
 web_file=a.output/"usr/share/tgeek-panel/switch-config.lua"
 web_src=web_file.read_text()
 if web_src.count("  local url=type(v.web_url)=='string' and v.web_url or ''")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("  local url=type(v.web_url)=='string' and v.web_url or ''","  n.web_auth=v.web_auth or 'none'\n  if n.web_auth~='none' and n.web_auth~='http' then return end\n  if n.web_auth=='http' then\n   local ix,iy=tonumber(x),tonumber(y)\n   if not (ix==10 or ix==172 and iy>=16 and iy<=31 or ix==192 and iy==168) then return end\n   if type(v.username)~='string' or #v.username<1 or #v.username>128 or v.username:find('[:%c]') then return end\n   if type(v.password)~='string' or #v.password<1 or #v.password>256 or v.password:find('%c') then return end\n   n.username=v.username;n.password=v.password\n  end\n  local url=type(v.web_url)=='string' and v.web_url or ''")
 web_file.write_text(web_src)
 web_file=a.output/"usr/libexec/rpcd/tgeek.switches"
 web_src=web_file.read_text()
 if web_src.count("\"terminal_ports\":\"\"},\"remove\"")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("\"terminal_ports\":\"\"},\"remove\"","\"terminal_ports\":\"\",\"web_auth\":\"\"},\"remove\"")
 if web_src.count("web_url=n.web_url,web_fdb=n.web_fdb")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("web_url=n.web_url,web_fdb=n.web_fdb","web_url=n.web_url,web_auth=n.web_auth,web_has_password=n.version=='web' and n.password~=nil or nil,web_fdb=n.web_fdb")
 if web_src.count(" if entry.version=='web'then entry.web_at=os.time()end")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace(" if entry.version=='web'then entry.web_at=os.time()end"," if entry.version=='web'then\n  entry.web_at=old and old.web_fdb==entry.web_fdb and old.web_at or os.time()\n  if entry.web_auth=='none' then entry.username=nil;entry.password=nil end\n end")
 web_file.write_text(web_src)
 web_file=a.output/"usr/libexec/tgeek-topology-switches.lua"
 web_src=web_file.read_text()
 if web_src.count("  write(job..'/url',n.web_url)")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("  write(job..'/url',n.web_url)","  write(job..'/url',n.web_url)\n  if n.web_auth=='http' then\n   local function quote(v)return '\"'..v:gsub('\\\\','\\\\\\\\'):gsub('\"','\\\\\"')..'\"'end\n   write(job..'/http-auth.conf','anyauth\\nuser = '..quote(n.username..':'..n.password)..'\\n')\n  end")
 web_file.write_text(web_src)
 web_file=a.output/"usr/libexec/tgeek-topology-collect"
 web_src=web_file.read_text()
 if web_src.count("            code=$(curl --silent --insecure --connect-timeout 2 --max-time 4 --max-redirs 0 \\\n                --output /dev/null --write-out '%{http_code}' \"$url\" 2>/dev/null) || code=000")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("            code=$(curl --silent --insecure --connect-timeout 2 --max-time 4 --max-redirs 0 \\\n                --output /dev/null --write-out '%{http_code}' \"$url\" 2>/dev/null) || code=000","            auth=none\n            if [ -s \"$job/http-auth.conf\" ]; then\n                auth=requested\n                code=$(curl -q --config \"$job/http-auth.conf\" --silent --connect-timeout 2 --max-time 4 --max-redirs 0 --noproxy '*' \\\n                    --output /dev/null --write-out '%{http_code}' \"$url\" 2>/dev/null) || code=000\n                rm -f \"$job/http-auth.conf\"\n            else\n                code=$(curl -q --silent --insecure --connect-timeout 2 --max-time 4 --max-redirs 0 --noproxy '*' \\\n                    --output /dev/null --write-out '%{http_code}' \"$url\" 2>/dev/null) || code=000\n            fi")
 if web_src.count("        printf '{\"status\":\"%s\",\"http_status\":%s}\\n' \"$state\" \"$code\" > \"$job/probe\"")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("        printf '{\"status\":\"%s\",\"http_status\":%s}\\n' \"$state\" \"$code\" > \"$job/probe\"","        printf '{\"status\":\"%s\",\"http_status\":%s,\"auth\":\"%s\"}\\n' \"$state\" \"$code\" \"${auth:-none}\" > \"$job/probe\"")
 web_file.write_text(web_src)
 web_file=a.output/"usr/share/tgeek-panel/topology-snmp.lua"
 web_src=web_file.read_text()
 if web_src.count("  sw.web_http_status=tonumber(probe.http_status)")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("  sw.web_http_status=tonumber(probe.http_status)","  sw.web_http_status=tonumber(probe.http_status)\n  sw.web_auth_requested=probe.auth=='requested'")
 if web_src.count("web_http_status=s.web_http_status,web_probe_at=s.web_probe_at")!=1:raise ValueError("Web switch patch anchor missing")
 web_src=web_src.replace("web_http_status=s.web_http_status,web_probe_at=s.web_probe_at","web_http_status=s.web_http_status,web_auth_requested=s.web_auth_requested,web_probe_at=s.web_probe_at")
 web_file.write_text(web_src)
 # Terminal throughput follows the existing 2-second view-scoped worker.
 rates_update=a.output/"usr/libexec/tgeek-panel-rates-update"
 rates_src=rates_update.read_text()
 for old,new in [("-- Conntrack estimates cost more as the table grows. Keep aggregate NIC\n-- sampling on its independent 2-second cadence; sample device estimates every\n-- 5 seconds normally and every 10 seconds when the conntrack table is large.\nlocal flowInterval=5","-- Sample terminal counters on every 2-second worker tick in normal load.\n-- A large conntrack table retains the existing 10-second protection.\nlocal flowInterval=2"),("if (flowUnlocked==0 or flowUnlocked==true) and due(dir..'/device-trigger-at',flowInterval) then","if (flowUnlocked==0 or flowUnlocked==true) and due(dir..'/device-trigger-at',flowInterval==2 and 1.8 or flowInterval) then")]:
  if rates_src.count(old)!=1:raise ValueError("terminal sampling anchor missing")
  rates_src=rates_src.replace(old,new)
 rates_update.write_text(rates_src)

 # Preserve last observed terminal path, including unresolved-medium and inferred paths.
 memory_file=a.output/"usr/share/tgeek-panel/topology-access.lua"
 memory_src=memory_file.read_text()
 if memory_src.count("local function observedParent(n,map,now,maxAge)\n local parent=map[n.parent]\n if not parent or n.info.medium_conflict then return end\n local at=math.max(tonumber(n.info.association_at)or 0,tonumber(n.info.medium_at)or 0,\n  tonumber(n.info.switch_fdb_at)or 0,tonumber(n.info.web_fdb_at)or 0,tonumber(n.info.local_fdb_at)or 0)\n local fresh=at>0 and at<=now and now-at<=(maxAge or 90)\n local wirelessAt=math.max(tonumber(n.info.association_at)or 0,tonumber(n.info.medium_at)or 0)\n local wirelessFresh=wirelessAt>0 and wirelessAt<=now and now-wirelessAt<=(maxAge or 90)\n -- A fresh station association is stronger than a terminal MAC learned by\n -- the LAN bridge or switch behind its AP.\n if wirelessFresh and (n.info.connection_medium=='wireless' or n.link=='wireless') then\n  if n.link=='wireless' and (parent.kind=='wifi' or parent.kind=='group' and (parent.info.medium_group or parent.info.medium_ap_pending)) then return 'wireless' end\n  return nil,'wireless'\n end\n -- A mapped switch port is a confirmed last attachment path even when FDB\n -- alone cannot identify whether an AP or endpoint is downstream.\n local switchPort=map[n.info.switch_port]\n if fresh and switchPort and switchPort.kind=='switch_port' then return nil,'learned' end\n local localPort=type(n.info.local_port)=='string'and map['if:'..n.info.local_port]\n if fresh and n.link=='learned' and localPort then return nil,'learned' end\n if n.link=='wireless' and fresh and (parent.kind=='wifi' or parent.kind=='group' and (parent.info.medium_group or parent.info.medium_ap_pending)) then return 'wireless' end\n if n.link=='learned' and fresh and n.info.connection_medium=='wired' then return 'wired' end\n if n.info.switch_port and fresh and n.info.connection_medium=='wired' then return 'wired' end\nend\n")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("local function observedParent(n,map,now,maxAge)\n local parent=map[n.parent]\n if not parent or n.info.medium_conflict then return end\n local at=math.max(tonumber(n.info.association_at)or 0,tonumber(n.info.medium_at)or 0,\n  tonumber(n.info.switch_fdb_at)or 0,tonumber(n.info.web_fdb_at)or 0,tonumber(n.info.local_fdb_at)or 0)\n local fresh=at>0 and at<=now and now-at<=(maxAge or 90)\n local wirelessAt=math.max(tonumber(n.info.association_at)or 0,tonumber(n.info.medium_at)or 0)\n local wirelessFresh=wirelessAt>0 and wirelessAt<=now and now-wirelessAt<=(maxAge or 90)\n -- A fresh station association is stronger than a terminal MAC learned by\n -- the LAN bridge or switch behind its AP.\n if wirelessFresh and (n.info.connection_medium=='wireless' or n.link=='wireless') then\n  if n.link=='wireless' and (parent.kind=='wifi' or parent.kind=='group' and (parent.info.medium_group or parent.info.medium_ap_pending)) then return 'wireless' end\n  return nil,'wireless'\n end\n -- A mapped switch port is a confirmed last attachment path even when FDB\n -- alone cannot identify whether an AP or endpoint is downstream.\n local switchPort=map[n.info.switch_port]\n if fresh and switchPort and switchPort.kind=='switch_port' then return nil,'learned' end\n local localPort=type(n.info.local_port)=='string'and map['if:'..n.info.local_port]\n if fresh and n.link=='learned' and localPort then return nil,'learned' end\n if n.link=='wireless' and fresh and (parent.kind=='wifi' or parent.kind=='group' and (parent.info.medium_group or parent.info.medium_ap_pending)) then return 'wireless' end\n if n.link=='learned' and fresh and n.info.connection_medium=='wired' then return 'wired' end\n if n.info.switch_port and fresh and n.info.connection_medium=='wired' then return 'wired' end\nend\n","-- Remember a proven downstream path separately from the terminal medium.\nlocal function observedParent(n,map,now,maxAge)\n local i=n.info or {};local p=map[n.parent]\n if not p or n.link=='remembered'or i.medium_conflict or i.ap_parent_conflict then return end\n local function fresh(at,limit)\n  at=tonumber(at);return at and at>0 and at<=now and now-at<=(limit or maxAge or 90) and at or nil\n end\n local a=fresh(i.association_at) or fresh(i.medium_at)\n if n.link=='wireless' and p.kind=='wifi' and a and (i.ap_association or i.connection_medium=='wireless') then\n  return 'wireless','wireless',a\n end\n -- Generic Wi-Fi / wired groups are not concrete AP or port identities.\n local sw=map[i.switch_port]\n local fdb=fresh(i.switch_fdb_at) or fresh(i.local_fdb_at)\n -- A manually imported Web table has an original timestamp, not a new\n -- observation on each read; only remember it within its existing validity.\n if i.web_fdb_at then fdb=fresh(i.web_fdb_at,86400) end\n local lp=type(i.local_port)=='string'and map['if:'..i.local_port]\n local function under(anchor)\n  if not anchor then return false end\n  local x,seen=p,{}\n  while x and not seen[x.id] do\n   if x.id==anchor.id then return true end;seen[x.id]=true;x=map[x.parent]\n  end\n  return false\n end\n if fdb and n.link~='wireless' and ((sw and sw.kind=='switch_port' and under(sw)) or (lp and under(lp))) then\n  return i.connection_medium=='wired' and 'wired'or 'unknown','learned',fdb\n end\n if n.link=='learned' and a and i.connection_medium=='wired' and (p.kind=='wifi'or p.kind=='switch_port'or p.kind=='network_device') then\n  return 'wired','learned',a\n end\n -- A display-only unique switch candidate has a weaker, explicitly marked\n -- path, but is still useful as last-known location when the client sleeps.\n local active=n.state=='recent'or n.state=='associated'or n.state=='associated_unverified'\n local candidate=p.kind=='switch' and (i.passive_switch_inferred or i.display_switch==p.id)\n if candidate and active and (n.link=='inference'or n.link=='subnet') then\n  return 'unknown','inferred',fresh(i.passive_traffic_at) or now\n end\n if p.kind=='group'and p.info.shared_downstream and active and i.shared_downstream_id==p.id then\n  return 'unknown','inferred',now\n end\nend\n")
 if memory_src.count("   local oldMedium,oldLearned=observedParent(last,old,previous.sampled_at,2592000)\n   local priorSources=last.info.last_attachment_sources or last.info.medium_sources\n   local independent=false\n   for _,source in ipairs(list(priorSources))do\n    if type(source)=='string'and not source:find('ASUS 客户端表',1,true)then independent=true end\n   end\n   local savedAt,savedMedium=last.info.last_attachment_at,last.info.last_attachment_medium\n   if priorSources and not independent then oldMedium=nil;oldLearned=nil;savedAt=nil;savedMedium=nil end\n   local observedAt=math.max(tonumber(last.info.association_at)or 0,tonumber(last.info.medium_at)or 0,\n    tonumber(last.info.switch_fdb_at)or 0,tonumber(last.info.web_fdb_at)or 0,tonumber(last.info.local_fdb_at)or 0)\n   if observedAt<=0 or observedAt>previous.sampled_at or previous.sampled_at-observedAt>2592000 then observedAt=nil end\n   local at=savedAt or ((oldMedium or oldLearned)and observedAt)\n   local medium=savedMedium or oldMedium\n   local newMedium,newLearned\n   if n then newMedium,newLearned=observedParent(n,current,out.sampled_at)end\n   -- A wireless client is also learned by the LAN bridge behind its AP.\n   -- Require current, independent activity as well as wired port evidence\n   -- before letting an AP report and a remaining FDB entry move that client.\n   local confirmed=newMedium or newLearned\n   if confirmed and medium=='wireless' and newMedium~='wireless'then\n    local seen=n.info.medium_at\n    confirmed=newMedium=='wired' and n.state=='recent' and type(seen)=='number'\n     and seen>at and seen<=out.sampled_at and out.sampled_at-seen<=90\n   end\n")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("   local oldMedium,oldLearned=observedParent(last,old,previous.sampled_at,2592000)\n   local priorSources=last.info.last_attachment_sources or last.info.medium_sources\n   local independent=false\n   for _,source in ipairs(list(priorSources))do\n    if type(source)=='string'and not source:find('ASUS 客户端表',1,true)then independent=true end\n   end\n   local savedAt,savedMedium=last.info.last_attachment_at,last.info.last_attachment_medium\n   if priorSources and not independent then oldMedium=nil;oldLearned=nil;savedAt=nil;savedMedium=nil end\n   local observedAt=math.max(tonumber(last.info.association_at)or 0,tonumber(last.info.medium_at)or 0,\n    tonumber(last.info.switch_fdb_at)or 0,tonumber(last.info.web_fdb_at)or 0,tonumber(last.info.local_fdb_at)or 0)\n   if observedAt<=0 or observedAt>previous.sampled_at or previous.sampled_at-observedAt>2592000 then observedAt=nil end\n   local at=savedAt or ((oldMedium or oldLearned)and observedAt)\n   local medium=savedMedium or oldMedium\n   local newMedium,newLearned\n   if n then newMedium,newLearned=observedParent(n,current,out.sampled_at)end\n   -- A wireless client is also learned by the LAN bridge behind its AP.\n   -- Require current, independent activity as well as wired port evidence\n   -- before letting an AP report and a remaining FDB entry move that client.\n   local confirmed=newMedium or newLearned\n   if confirmed and medium=='wireless' and newMedium~='wireless'then\n    local seen=n.info.medium_at\n    confirmed=newMedium=='wired' and n.state=='recent' and type(seen)=='number'\n     and seen>at and seen<=out.sampled_at and out.sampled_at-seen<=90\n   end\n","   local oldMedium,oldKind,observedAt=observedParent(last,old,previous.sampled_at,2592000)\n   local at=last.info.last_attachment_at or observedAt\n   local medium=last.info.last_attachment_medium or oldMedium\n   local kind=last.info.last_attachment_kind or oldKind or (medium=='wireless' and 'wireless'or 'learned')\n   local newMedium,newKind,newAt\n   if n then newMedium,newKind,newAt=observedParent(n,current,out.sampled_at)end\n   local confirmed=newKind~=nil and newAt~=nil and (not at or newAt>at)\n   -- A weak same-LAN candidate cannot displace a known AP/port. A current\n   -- FDB behind an AP alone also cannot prove that a Wi-Fi client moved.\n   if confirmed and kind~='inferred' and newKind=='inferred' then confirmed=false end\n   if confirmed and medium=='wireless' and newMedium~='wireless' then\n    local seen=n.info.medium_at\n    confirmed=newMedium=='wired' and n.info.confirmed_terminal_port==true and n.state=='recent' and type(seen)=='number'\n     and (not at or seen>at) and seen<=out.sampled_at and out.sampled_at-seen<=90\n   end\n   -- An unchanged imported MAC table must not refresh the remembered time.\n")
 if memory_src.count("     n.info.last_attachment_sources=last.info.last_attachment_sources or last.info.medium_sources")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("     n.info.last_attachment_sources=last.info.last_attachment_sources or last.info.medium_sources","     n.info.last_attachment_kind=kind\n     n.info.last_attachment_sources=last.info.last_attachment_sources or last.info.medium_sources or last.info.sources")
 if memory_src.count("     n.parent=last.parent;n.link='remembered';n.evidence='上次接入依据：保留最后一次已确认的父节点和接入方式，直到发现新的近期有效证据'")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("     n.parent=last.parent;n.link='remembered';n.evidence='上次接入依据：保留最后一次已确认的父节点和接入方式，直到发现新的近期有效证据'","     n.parent=last.parent;n.link='remembered';n.evidence=kind=='inferred' and '上次推断链路：保留最后一次有活动依据的候选节点，未确认物理端口或介质' or '上次接入依据：保留最后一次有证据的父节点，直到发现新的近期有效证据'")
 if memory_src.count("   if n and (n.kind=='group'or n.kind=='switch')then n.info.historic_branch=true end")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("   if n and (n.kind=='group'or n.kind=='switch')then n.info.historic_branch=true end","   if n and n.state=='history_only'and (n.kind=='group'or n.kind=='switch')then n.info.historic_branch=true end")
 if memory_src.count("elseif i.terminal_replaced_by and not i.static_binding and not i.is_static and not active then")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("elseif i.terminal_replaced_by and not i.static_binding and not i.is_static and not active then","elseif i.terminal_replaced_by and not lease and not i.static_binding and not i.is_static and not active then")
 memory_file.write_text(memory_src)
 memory_file=a.output/"usr/share/tgeek-panel/topology-evidence.lua"
 memory_src=memory_file.read_text()
 if memory_src.count("  local id='group:shared:'..port.id;local existing=map[id]")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("  local id='group:shared:'..port.id;local existing=map[id]","  local id='group:shared:'..port.id;local existing=map[id];local remembered=0")
 if memory_src.count("   for _,n in ipairs(out.nodes)do if n.parent==id then n.parent=port.id;n.info.shared_downstream_id=nil end end")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("   for _,n in ipairs(out.nodes)do if n.parent==id then n.parent=port.id;n.info.shared_downstream_id=nil end end","   for _,n in ipairs(out.nodes)do if n.parent==id then if n.link=='remembered'then remembered=remembered+1 else n.parent=port.id;n.info.shared_downstream_id=nil end end end")
 if memory_src.count("   out.nodes[#out.nodes+1]=group;map[id]=group")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("   out.nodes[#out.nodes+1]=group;map[id]=group","   if existing then for k in pairs(existing)do existing[k]=nil end;for k,v in pairs(group)do existing[k]=v end;group=existing else out.nodes[#out.nodes+1]=group end;map[id]=group")
 if memory_src.count("  else\n   port.info.downstream_terminal_count=total")!=1:raise ValueError("attachment memory anchor missing")
 memory_src=memory_src.replace("  else\n   port.info.downstream_terminal_count=total","  else\n   if existing and remembered>0 then remove[id]=nil;map[id]=existing;existing.state='history_only';existing.link='remembered';existing.info.historic_branch=true;existing.evidence='上次共享下游节点；本轮暂无足够活动证据' end\n   port.info.downstream_terminal_count=total")
 memory_file.write_text(memory_src)
 normalize_file=a.output/"usr/libexec/tgeek-topology-normalize.lua"
 normalize_src=normalize_file.read_text()
 memory_anchor="result=access.remember(result,previous);result=access.inferApUplinks(result,previous);result=access.inferPassiveAccess(result,evidence.contains);result=access.finalizeClients(result,evidence.contains)"
 if normalize_src.count(memory_anchor)!=2:raise ValueError("attachment memory order anchor missing")
 normalize_file.write_text(normalize_src.replace(memory_anchor,"result=access.inferApUplinks(result,previous);result=access.inferPassiveAccess(result,evidence.contains);result=access.remember(result,previous);result=access.finalizeClients(result,evidence.contains)"))
 history_view=a.output/"www/luci-static/resources/tgeek/topology.js"
 history_js=history_view.read_text()
 history_anchor="badge:last==='wireless'?'Wi-Fi · 上次':last==='wired'?'有线 · 上次':'上次链路'"
 if history_js.count(history_anchor)!=1:raise ValueError("history badge anchor missing")
 history_view.write_text(history_js.replace(history_anchor,"badge:last==='wireless'?'Wi-Fi · 上次':last==='wired'?'有线 · 上次':i.last_attachment_kind==='inferred'?'待辨 · 上次推断':'待辨 · 上次链路'"))
 memory_file=a.output/"usr/share/tgeek-panel/topology-access.lua"
 memory_src=memory_file.read_text()
 if memory_src.count("     n.info.last_attachment_kind=kind")!=1:raise ValueError("history lease anchor missing")
 memory_file.write_text(memory_src.replace("     n.info.last_attachment_kind=kind","     n.info.last_attachment_kind=kind\n     -- If the DHCP source failed, retain its last known unexpired lease only;\n     -- a readable source that no longer lists the lease remains authoritative.\n     if (out.partial or not (out.capabilities or {}).dhcp) and not n.info.lease_until then\n      local lease=last.info.lease_until\n      if lease==0 or type(lease)=='number'and lease>out.sampled_at then n.info.lease_until=lease end\n     end\n     n.info.last_attachment_vlan_parent=last.info.last_attachment_vlan_parent or (last.parent==last.info.switch_port and last.info.logical_vlan_parent or nil)\n     n.info.last_attachment_port=last.info.last_attachment_port or (last.parent==last.info.switch_port and last.info.switch_port or nil)\n     n.info.last_attachment_vlan=last.info.last_attachment_vlan or last.info.vlan"))
 history_view=a.output/"www/luci-static/resources/tgeek/topology.js"
 history_js=history_view.read_text()
 for old,new in [("const legacyShared=nodes.filter(n=>n.info?.shared_downstream&&!(n.info?.concurrent_inference&&Number(n.info.active_clients)>1));","const legacyShared=nodes.filter(n=>n.info?.shared_downstream&&!(n.info?.concurrent_inference&&Number(n.info.active_clients)>1)&&!nodes.some(c=>c.parent===n.id&&c.link==='remembered'));"),(" // The logical tree belongs to OpenWrt. Show each confirmed carrier on"," // Retain the same logical VLAN port for a remembered physical port when\n // that VLAN still exists; never use a conflicting current FDB candidate.\n if(logicalView)for(const n of nodes.slice())if(n.kind==='client'&&n.link==='remembered'&&n.parent===n.info.last_attachment_port&&map.has(n.info.last_attachment_vlan_parent)&&map.has(n.info.last_attachment_port)){\n  const original=map.get(n.info.last_attachment_port),vid=n.info.last_attachment_vlan_parent,id='view:'+vid+':port:'+original.id;\n  add({...original,id,parent:vid,info:{...original.info,vlan:n.info.last_attachment_vlan},link:'membership'});n.parent=id;\n }\n // The logical tree belongs to OpenWrt. Show each confirmed carrier on")]:
  if history_js.count(old)!=1:raise ValueError("history projection anchor missing")
  history_js=history_js.replace(old,new)
 history_view.write_text(history_js)

 # Keep flow monitoring DOM stable and move source annotations into the existing fold.
 overview_file=a.output/"www/luci-static/resources/tgeek/overview.js"
 overview_src=overview_file.read_text()
 if overview_src.count("return baseclass.extend({")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("return baseclass.extend({","// Presentation-only reconciliation. Keep controls, details, charts and scroll\n// containers mounted; stable keys prevent a changing rank from reusing another\n// device's click handler. Existing E() handlers remain valid for stable keys.\nfunction viewKey(n) {\n    if(n.nodeType!==1)return '';\n    return n.getAttribute('data-tg-view-key')||n.getAttribute('aria-label')||\n        (n.localName==='option'?n.getAttribute('value')||'option:all':'')||\n        (n.localName==='button'?'action:'+n.textContent:'')||'';\n}\nfunction sameView(a,b) {\n    return a.nodeType===b.nodeType && (a.nodeType!==1||\n        a.localName===b.localName&&a.namespaceURI===b.namespaceURI&&\n        viewKey(a)===viewKey(b)&&a.getAttribute('class')===b.getAttribute('class'));\n}\nfunction patchView(a,b) {\n    if(a.nodeType===3){if(a.nodeValue!==b.nodeValue)a.nodeValue=b.nodeValue;return;}\n    if(a.nodeType!==1)return;\n    const keepOpen=a.localName==='details', select=a.localName==='select',nextValue=select?b.value:null;\n    for(const attr of Array.from(a.attributes))if(!(keepOpen&&attr.name==='open')&&!b.hasAttribute(attr.name))a.removeAttribute(attr.name);\n    for(const attr of Array.from(b.attributes))if(!(keepOpen&&attr.name==='open')&&a.getAttribute(attr.name)!==attr.value)a.setAttribute(attr.name,attr.value);\n    if(b.onclick&&a.onclick!==b.onclick)a.onclick=b.onclick;\n    const old=Array.from(a.childNodes),used=new Set();\n    let cursor=a.firstChild;\n    for(const child of Array.from(b.childNodes)){\n        let match=old.find(n=>!used.has(n)&&sameView(n,child));\n        if(match){used.add(match);patchView(match,child);if(match!==cursor)a.insertBefore(match,cursor);cursor=match.nextSibling;}\n        else {a.insertBefore(child,cursor);cursor=child.nextSibling;}\n    }\n    for(const n of old)if(!used.has(n)&&n.parentNode===a)n.remove();\n    if(select&&a.value!==nextValue&&Array.from(a.options).some(o=>o.value===nextValue))a.value=nextValue;\n}\nfunction captureReading(root) {\n    const mobile=window.matchMedia('(max-width: 900px)').matches;\n    const page=document.scrollingElement;\n    const pageTop=page?page.scrollTop:window.scrollY;\n    const candidates=mobile?[]:Array.from(root.querySelectorAll('[data-tg-view-key]')).filter(n=>n.getClientRects().length);\n    const anchor=candidates.find(n=>{const r=n.getBoundingClientRect();return r.top>=0&&r.top<window.innerHeight&&r.height>0;});\n    const nested=Array.from(root.querySelectorAll('.tgfm-rank,.tgfm-scroll,.tgfm-detail-scroll,.tgfm-chart-card')).map(n=>{\n        const r=n.getBoundingClientRect();\n        const row=Array.from(n.children).find(c=>c.getBoundingClientRect().bottom>r.top&&c.getClientRects().length);\n        return {n,top:n.scrollTop,left:n.scrollLeft,row,offset:row?row.getBoundingClientRect().top-r.top:0};\n    });\n    return {anchor,top:anchor?anchor.getBoundingClientRect().top:0,nested,mobile,page,pageTop};\n}\nfunction restoreReading(saved) {\n    for(const s of saved.nested)if(s.n.isConnected){\n        const top=!saved.mobile&&s.row&&s.row.isConnected?s.n.scrollTop+s.row.getBoundingClientRect().top-s.n.getBoundingClientRect().top-s.offset:s.top;\n        if(Math.abs(s.n.scrollTop-top)>1)s.n.scrollTop=top;\n        if(Math.abs(s.n.scrollLeft-s.left)>1)s.n.scrollLeft=s.left;\n    }\n    if(saved.mobile){\n        // A ranked item can move on every sample; never follow it down the page.\n        return;\n    }\n    if(saved.anchor&&saved.anchor.isConnected){\n        const delta=saved.anchor.getBoundingClientRect().top-saved.top;\n        if(Math.abs(delta)>2)window.scrollBy({top:delta,left:0,behavior:'instant'});\n    }\n}\n\nreturn baseclass.extend({")
 if overview_src.count("class:'tgfm-rank-row',type:'button',title:'点击筛选 '+g.key")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("class:'tgfm-rank-row',type:'button',title:'点击筛选 '+g.key","class:'tgfm-rank-row','data-tg-view-key':'rank:'+g.key,type:'button',title:'点击筛选 '+g.key")
 if overview_src.count("const y=position(i,name),g=svg('g',{},[]);")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("const y=position(i,name),g=svg('g',{},[]);","const y=position(i,name),g=svg('g',{'data-tg-view-key':'stage:'+i+':'+name},[]);")
 if overview_src.count("const path=svg('path',{d:'M '")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("const path=svg('path',{d:'M '","const path=svg('path',{'data-tg-view-key':'path:'+i+':'+JSON.stringify(p.stages),d:'M '")
 if overview_src.count("const fraction=count/total, arc=svg('circle',{cx:140")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("const fraction=count/total, arc=svg('circle',{cx:140","const fraction=count/total, arc=svg('circle',{'data-tg-view-key':'arc:'+name,cx:140")
 if overview_src.count("data.map(([name,count],i)=>E('div',{title:name}")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("data.map(([name,count],i)=>E('div',{title:name}","data.map(([name,count],i)=>E('div',{'data-tg-view-key':'legend:'+name,title:name}")
 if overview_src.count("return {source:'proxy',ip:label(c.ip)")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("return {source:'proxy',ip:label(c.ip)","return {source:'proxy',viewKey:key,ip:label(c.ip)")
 if overview_src.count("return {source:'oaf',ip:label(c.ip)")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("return {source:'oaf',ip:label(c.ip)","return {source:'oaf',viewKey:JSON.stringify([mac,c.id||c.appid||c.name||c.appname,c.ip]),ip:label(c.ip)")
 if overview_src.count("return E('div',{class:'tgfm-scroll'},[drawing,E('small',{},'展示前 ")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("return E('div',{class:'tgfm-scroll'},[drawing,E('small',{},'展示前 ","return E('div',{class:'tgfm-scroll'},[drawing,E('small',{class:'tgfm-graph-note'},'展示前 ")
 if overview_src.count("        this.tick=()=>{if(this.root.isConnected")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("        this.tick=()=>{if(this.root.isConnected","        // Defer only painting, not sampling, during touch/momentum scrolling\n        // or an open select. A single pending paint uses the newest frame.\n        this.lastInteraction=0;this.touching=false;this.pendingPaint=false;\n        const interacted=()=>{this.lastInteraction=Date.now();if(this.pendingPaint)this.schedulePaint();};\n        document.addEventListener('scroll',interacted,{capture:true,passive:true});\n        document.addEventListener('touchstart',()=>{this.touching=true;interacted();},{passive:true});\n        document.addEventListener('touchend',()=>{this.touching=false;interacted();},{passive:true});\n        document.addEventListener('touchcancel',()=>{this.touching=false;interacted();},{passive:true});\n        this.root.addEventListener('focusout',()=>{if(this.pendingPaint)this.schedulePaint();});\n        this.tick=()=>{if(this.root.isConnected")
 if overview_src.count("    draw() {\n        const change=()=>this.draw();")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("    draw() {\n        const change=()=>this.draw();","    schedulePaint() {\n        if(this.paintTimer)return;\n        this.paintTimer=setTimeout(()=>{\n            this.paintTimer=null;\n            if(!this.root||!this.root.isConnected||document.hidden){this.pendingPaint=false;return;}\n            if(this.pendingPaint)this.draw();\n        },240);\n    },\n    draw(user=false) {\n        const active=document.activeElement;\n        if(!user&&this.root&&this.root.isConnected&&(this.touching||Date.now()-this.lastInteraction<350||\n            active&&active.localName==='select'&&this.root.contains(active))){\n            this.pendingPaint=true;this.schedulePaint();return;\n        }\n        this.pendingPaint=false;\n        const change=()=>this.draw(true);")
 if overview_src.count("        if(this.device&&!devices.includes(this.device))this.device='';")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("        if(this.device&&!devices.includes(this.device))this.device='';","        if(this.device&&!devices.includes(this.device))devices.push(this.device);")
 if overview_src.count("const ranking=E('section',{class:'tgfm-chart-card'},[")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("const ranking=E('section',{class:'tgfm-chart-card'},[","const ranking=E('section',{class:'tgfm-chart-card','data-tg-view-key':'ranking'},[")
 if overview_src.count("const donutCard=E('section',{class:'tgfm-chart-card'},[")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("const donutCard=E('section',{class:'tgfm-chart-card'},[","const donutCard=E('section',{class:'tgfm-chart-card','data-tg-view-key':'distribution'},[")
 if overview_src.count("const topology=E('section',{class:'tgfm-chart-card'},[")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("const topology=E('section',{class:'tgfm-chart-card'},[","const topology=E('section',{class:'tgfm-chart-card','data-tg-view-key':'graph'},[")
 if overview_src.count("            graph(rows,this.mode,selectDevice,this.tab==='topology'),\n            E('div',{class:'tgfm-interface-list'},list(this.proxy&&this.proxy.interfaces).map(i=>E('small',{},(label(i.name)||'接口')+' · '+(label(i.device)||'未知设备')+' · '+(i.up?'已启用':'未启用'))))]);")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("            graph(rows,this.mode,selectDevice,this.tab==='topology'),\n            E('div',{class:'tgfm-interface-list'},list(this.proxy&&this.proxy.interfaces).map(i=>E('small',{},(label(i.name)||'接口')+' · '+(label(i.device)||'未知设备')+' · '+(i.up?'已启用':'未启用'))))]);","            graph(rows,this.mode,selectDevice,this.tab==='topology')]);\n        const graphNote=topology.querySelector('.tgfm-graph-note');\n        const interfaceNote=E('div',{class:'tgfm-interface-list'},list(this.proxy&&this.proxy.interfaces).map(i=>E('small',{},(label(i.name)||'接口')+' · '+(label(i.device)||'未知设备')+' · '+(i.up?'已启用':'未启用'))));")
 if overview_src.count("class:'tgfm-detail-item'},[")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("class:'tgfm-detail-item'},[","class:'tgfm-detail-item','data-tg-view-key':'detail:'+r.source+':'+r.viewKey},[")
 if overview_src.count("E('div',{class:'tgfm-controls'},[")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("E('div',{class:'tgfm-controls'},[","E('div',{class:'tgfm-controls','data-tg-view-key':'controls'},[")
 if overview_src.count("            E('p',{},(hasFlows?'已显示：'+sources.map(x=>x[1]).join(' · '):(Object.values(this.frames).some(f=>f&&f.seen)?'当前没有新的有效观测记录；已安装模块将继续自动采样。':'暂无可读的访问/流量模块数据，未安装或不可用模块已自动隐藏。'))+(this.paused?' · 已暂停':'')),\n            ...((hasFlows||Object.values(this.frames).some(f=>f&&f.seen))?[E('p',{class:'tgfm-sample-status'},this.status)]:[]),")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("            E('p',{},(hasFlows?'已显示：'+sources.map(x=>x[1]).join(' · '):(Object.values(this.frames).some(f=>f&&f.seen)?'当前没有新的有效观测记录；已安装模块将继续自动采样。':'暂无可读的访问/流量模块数据，未安装或不可用模块已自动隐藏。'))+(this.paused?' · 已暂停':'')),\n            ...((hasFlows||Object.values(this.frames).some(f=>f&&f.seen))?[E('p',{class:'tgfm-sample-status'},this.status)]:[]),","            ...(!hasFlows?[E('p',{'data-tg-view-key':'empty'},Object.values(this.frames).some(f=>f&&f.seen)?'当前没有新的有效观测记录；已安装模块将继续自动采样。':'暂无可读的访问/流量模块数据。')]:[]),\n            E('p',{class:'tgfm-brief-status','data-tg-view-key':'status',role:'status'},\n                this.paused?'已暂停':Object.values(this.frames).some(f=>f&&(f.status==='error'||f.status==='stale'))?'部分数据暂不可用 · 查看来源说明':'实时监控'),")
 if overview_src.count("E('div',{class:'tgfm-metric'},[E('small',{},title)")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("E('div',{class:'tgfm-metric'},[E('small',{},title)","E('div',{class:'tgfm-metric','data-tg-view-key':'metric:'+title},[E('small',{},title)")
 if overview_src.count("E('summary',{},'数据来源与统计范围'),\n                E('small',{},'两个来源独立展示")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("E('summary',{},'数据来源与统计范围'),\n                E('small',{},'两个来源独立展示","E('summary',{},'数据来源与统计说明'),\n                E('small',{},'已显示：'+(sources.map(x=>x[1]).join(' · ')||'暂无')+(this.paused?' · 已暂停':'')),\n                E('small',{},this.status),\n                ...(graphNote?[graphNote]:[]),interfaceNote,\n                E('small',{},'两个来源独立展示")
 if overview_src.count("        // Capture at commit time: scrolling may continue while collection is in flight.\n        const context=JSON.stringify([this.source,this.device,this.showAll===true]);\n        const selectors=['.tgfm-rank','.tgfm-scroll','.tgfm-detail-scroll','.tgfm-dns-ranks','.tgfm-chart-card'];\n        const saved=[];\n        if(this.scrollContext===context && this.body.querySelectorAll) {\n            for(const selector of selectors) {\n                const nodes=this.body.querySelectorAll(selector);\n                saved.push([selector,Array.from(nodes,node=>[node.scrollTop,node.scrollLeft])]);\n            }\n        }\n        this.body.replaceChildren(next);\n        this.scrollContext=context;\n        // Restore after insertion so browser layout can clamp to the current content size.\n        for(const [selector,positions] of saved) {\n            const nodes=this.body.querySelectorAll(selector);\n            positions.forEach(([top,left],i)=>{\n                if(nodes[i]) {nodes[i].scrollTop=top;nodes[i].scrollLeft=left;}\n            });\n        }")!=1:raise ValueError("overview presentation anchor missing")
 overview_src=overview_src.replace("        // Capture at commit time: scrolling may continue while collection is in flight.\n        const context=JSON.stringify([this.source,this.device,this.showAll===true]);\n        const selectors=['.tgfm-rank','.tgfm-scroll','.tgfm-detail-scroll','.tgfm-dns-ranks','.tgfm-chart-card'];\n        const saved=[];\n        if(this.scrollContext===context && this.body.querySelectorAll) {\n            for(const selector of selectors) {\n                const nodes=this.body.querySelectorAll(selector);\n                saved.push([selector,Array.from(nodes,node=>[node.scrollTop,node.scrollLeft])]);\n            }\n        }\n        this.body.replaceChildren(next);\n        this.scrollContext=context;\n        // Restore after insertion so browser layout can clamp to the current content size.\n        for(const [selector,positions] of saved) {\n            const nodes=this.body.querySelectorAll(selector);\n            positions.forEach(([top,left],i)=>{\n                if(nodes[i]) {nodes[i].scrollTop=top;nodes[i].scrollLeft=left;}\n            });\n        }","        const context=JSON.stringify([this.source,this.device,this.showAll===true,this.mode,this.tab]);\n        const same=this.scrollContext===context;\n        const previous=this.body.firstElementChild;\n        const saved=!user&&same&&previous&&this.body.isConnected?captureReading(previous):null;\n        if(window.matchMedia('(max-width: 900px)').matches)this.body.style.setProperty('overflow-anchor','none');\n        else this.body.style.removeProperty('overflow-anchor');\n        if(previous)patchView(previous,next);else this.body.appendChild(next);\n        this.scrollContext=context;\n        if(saved)restoreReading(saved);\n        // A user-selected filter may intentionally reset inner scrolling.\n        if(user&&!same)for(const n of this.body.querySelectorAll('.tgfm-rank,.tgfm-scroll,.tgfm-detail-scroll')){n.scrollTop=0;n.scrollLeft=0;}")
 if overview_src.count("function captureReading(root) {")!=1:raise ValueError("mobile layout helper anchor missing")
 overview_src=overview_src.replace("function captureReading(root) {","// Mobile reading geometry: preserve the expanded detail's document position\n// without scrolling the page or changing data, filters or sampling.\nfunction mobileDetailLayout(body,user) {\n    const mobile=window.matchMedia('(max-width: 900px)').matches;\n    const detail=body.querySelector('.tgfm-detail');\n    const keep=mobile&&!user&&detail&&detail.open&&body.getBoundingClientRect().top<window.innerHeight;\n    const selectors=['.tgfm-controls','.tgfm-metrics','.tgfm-analytics-grid'];\n    const nodes=selectors.map(sel=>[sel,body.querySelector(sel)]);\n    if(!keep){\n        body.style.removeProperty('min-height');\n        for(const [,n] of nodes)if(n)n.style.removeProperty('min-height');\n        return null;\n    }\n    const height=Math.ceil(body.getBoundingClientRect().height);\n    return {height,sections:nodes.map(([sel,n])=>[sel,n?Math.ceil(n.getBoundingClientRect().height):0])};\n}\nfunction retainMobileDetailLayout(body,saved) {\n    if(!saved)return;\n    body.style.minHeight=saved.height+'px';\n    for(const [sel,height] of saved.sections){\n        const node=body.querySelector(sel);\n        if(node&&height>0)node.style.minHeight=height+'px';\n    }\n}\nfunction captureReading(root) {")
 if overview_src.count("        if(previous)patchView(previous,next);else this.body.appendChild(next);")!=1:raise ValueError("mobile layout commit anchor missing")
 overview_src=overview_src.replace("        if(previous)patchView(previous,next);else this.body.appendChild(next);","        const readingLayout=mobileDetailLayout(this.body,user);\n        if(previous)patchView(previous,next);else this.body.appendChild(next);\n        retainMobileDetailLayout(this.body,readingLayout);")
 if overview_src.count("toggle:e=>{this.detailOpen=e.target.open;}")!=1:raise ValueError("detail toggle anchor missing")
 overview_src=overview_src.replace("toggle:e=>{this.detailOpen=e.target.open;}","toggle:e=>{this.detailOpen=e.target.open;if(!this.detailOpen)mobileDetailLayout(this.body,true);}")
 overview_file.write_text(overview_src)

 # Mobile overview: avoid redundant DOM writes in the separately sampled MosDNS card.
 mos_file=a.output/"www/luci-static/resources/tgeek/mosdns-summary.js"
 mos_src=mos_file.read_text()
 for old,new in (("if(valueNode)valueNode.textContent=value;","if(valueNode&&valueNode.textContent!==value)valueNode.textContent=value;"),("if(subNode)subNode.textContent=sub;","if(subNode&&subNode.textContent!==sub)subNode.textContent=sub;")):
  if mos_src.count(old)!=1:raise ValueError("MosDNS presentation anchor missing")
  mos_src=mos_src.replace(old,new)
 mos_file.write_text(mos_src)

 # Match logical interface tiles to physical-port styling, preserving live data selectors.
 logical_file=a.output/"www/luci-static/resources/tgeek/panel.js"
 logical_src=logical_file.read_text()
 if logical_src.count("        return E('section', { class: 'tgeek-net-card', 'data-ifname': d.name }, [\n            E('div', { class: 'tgeek-card-heading' }, [E('h4', {}, role + ' · ' + (d.l3 || d.name)),\n                E('small', {}, online ? '已连接' : '未连接')]),")!=1:raise ValueError("logical interface UI anchor missing")
 logical_src=logical_src.replace("        return E('section', { class: 'tgeek-net-card', 'data-ifname': d.name }, [\n            E('div', { class: 'tgeek-card-heading' }, [E('h4', {}, role + ' · ' + (d.l3 || d.name)),\n                E('small', {}, online ? '已连接' : '未连接')]),","        return E('section', { class: 'tgeek-net-card tg-logical-card', 'data-ifname': d.name, 'data-logical-state':online?'up':'down' }, [\n            E('div', { class: 'tgeek-card-heading' }, [E('div',{class:'tg-logical-icon','aria-hidden':'true'},E('span',{class:'tg-logical-symbol'},role)),E('h4',{class:'tg-logical-device',title:logicalDeviceLabel(d)},logicalDeviceLabel(d)),E('small',{},online?'已连接':'未连接')]),")
 if logical_src.count("    const defaultOpen=['cpu-local-cores','cpu-pve-cores','cpu-local-trend','cpu-pve-trend'].includes(key)||key.startsWith('net-');")!=1:raise ValueError("logical interface UI anchor missing")
 logical_src=logical_src.replace("    const defaultOpen=['cpu-local-cores','cpu-pve-cores','cpu-local-trend','cpu-pve-trend'].includes(key)||key.startsWith('net-');","    const defaultOpen=['cpu-local-cores','cpu-pve-cores','cpu-local-trend','cpu-pve-trend'].includes(key);")
 if logical_src.count("        if (headingStatus) headingStatus.textContent = d.up === 'true' ? '已连接' : '未连接';")!=1:raise ValueError("logical interface UI anchor missing")
 logical_src=logical_src.replace("        if (headingStatus) headingStatus.textContent = d.up === 'true' ? '已连接' : '未连接';","        if (headingStatus) headingStatus.textContent = d.up === 'true' ? '已连接' : '未连接';\n        if(card.classList.contains('tg-logical-card')){card.dataset.logicalState=d.up==='true'?'up':'down';const device=card.querySelector('.tg-logical-device');if(device){const label=logicalDeviceLabel(d);if(device.textContent!==label)device.textContent=label;device.title=label;}}")
 if logical_src.count("E('small',{class:'tgeek-net-subline'},(d.ipv4||d.l3||d.name)+' · '+duration),")!=1:raise ValueError("logical IPv4 preview anchor missing")
 logical_src=logical_src.replace("E('small',{class:'tgeek-net-subline'},(d.ipv4||d.l3||d.name)+' · '+duration),","E('small',{class:'tg-logical-ip'},d.ipv4||'IPv4 未提供'),\n            E('small',{class:'tgeek-net-subline'},duration),")
 if logical_src.count("            subline.textContent = (d.ipv4 || d.l3 || d.name) + ' · ' + duration;")!=1:raise ValueError("logical IPv4 preview anchor missing")
 logical_src=logical_src.replace("            subline.textContent = (d.ipv4 || d.l3 || d.name) + ' · ' + duration;","            subline.textContent = card.classList.contains('tg-logical-card') ? duration : (d.ipv4 || d.l3 || d.name) + ' · ' + duration;\n            const ip=card.querySelector('.tg-logical-ip');if(ip){const value=d.ipv4||'IPv4 未提供';if(ip.textContent!==value)ip.textContent=value;}")
 if logical_src.count("function updateNetworkPanel(root, network, stale) {")!=1:raise ValueError("logical label anchor missing")
 logical_src=logical_src.replace("function updateNetworkPanel(root, network, stale) {","function logicalDeviceLabel(d) {\n    const role=d.isWan?'WAN':'LAN', logical=d.l3||d.device||d.name;\n    const names=[...new Set([logical,d.physicalLink?.nic||d.device].filter(Boolean))];\n    const name=String(d.name||'');\n    if(name.toUpperCase()!==role&&!names.includes(name))names.unshift(name);\n    return names.join(' / ');\n}\nfunction updateNetworkPanel(root, network, stale) {")
 logical_file.write_text(logical_src)

 # Compact hardware overview interface projection, using existing snapshots only.
 overview_panel=a.output/"www/luci-static/resources/tgeek/panel.js"
 overview_panel_src=overview_panel.read_text()
 if overview_panel_src.count("function updateNetworkPanel(root, network, stale) {")!=1:raise ValueError("overview interface anchor missing")
 overview_panel_src=overview_panel_src.replace("function updateNetworkPanel(root, network, stale) {","// Read-only projection of the same logical-interface snapshot; no additional RPC.\nfunction overviewInterfaces(root,network,stale) {\n    if(!root)return;\n    const list=root.querySelector('.tg-overview-if-list');\n    if(!list)return;\n    const seen=new Set();\n    const entries=(network?.details||[]).filter(d=>{\n        if(!d.isWan)return true;\n        if(!d.l3||seen.has(d.l3))return false;\n        seen.add(d.l3);return true;\n    });\n    const existing=new Map(Array.from(list.children).map(n=>[n.dataset.ifname,n]));\n    for(const d of entries){\n        let row=existing.get(d.name);\n        if(!row){\n            row=E('div',{class:'tg-overview-if','data-ifname':d.name},[\n                E('span',{class:'tg-overview-if-role'}),\n                E('div',{class:'tg-overview-if-info'},[E('span',{class:'tg-overview-if-name'}),E('small',{class:'tg-overview-if-ip'})]),\n                E('div',{class:'tg-overview-if-rates'},[E('span',{class:'tg-overview-if-down'}),E('span',{class:'tg-overview-if-up'})])\n            ]);list.appendChild(row);\n        }\n        existing.delete(d.name);\n        const set=(selector,value)=>{const n=row.querySelector(selector);if(n.textContent!==value)n.textContent=value;};\n        const state=stale?'stale':d.up==='true'?'up':'down';\n        if(row.dataset.state!==state)row.dataset.state=state;\n        row.title=state==='stale'?'样本过期':state==='up'?'已连接':'未连接';\n        set('.tg-overview-if-role',d.isWan?'WAN':'LAN');\n        set('.tg-overview-if-name',d.name+' · '+(d.l3||d.device||d.name));\n        set('.tg-overview-if-ip',d.ipv4||'IPv4 未提供');\n        set('.tg-overview-if-down','↓ '+(!stale&&Number.isFinite(d.down)?formatRate(d.down*125000):'—'));\n        set('.tg-overview-if-up','↑ '+(!stale&&Number.isFinite(d.upload)?formatRate(d.upload*125000):'—'));\n    }\n    for(const row of existing.values())row.remove();\n    const empty=root.querySelector('.tg-overview-if-empty');if(empty)empty.hidden=entries.length>0;\n}\n\nfunction updateNetworkPanel(root, network, stale) {")
 if overview_panel_src.count("    renderExtras() {")!=1:raise ValueError("overview interface anchor missing")
 overview_panel_src=overview_panel_src.replace("    renderExtras() {","    renderOverviewInterfaces() {\n        const box=E('section',{class:'tg-overview-interfaces'},[\n            E('h3',{},'逻辑接口'),\n            E('div',{class:'tg-overview-if-list'}),\n            E('small',{class:'tg-overview-if-empty'},'等待接口数据')\n        ]);\n        this.overviewInterfaceNode=box;\n        overviewInterfaces(box,this.networkData,!!this.dataStale||rateSnapshotStale(this.rateOutput||this.fastRateOutput||'',this.rateError));\n        return box;\n    },\n    renderExtras() {")
 if overview_panel_src.count("                    this.networkData = sampled;\n                    this.rateOutput = combined;")!=1:raise ValueError("overview interface anchor missing")
 overview_panel_src=overview_panel_src.replace("                    this.networkData = sampled;\n                    this.rateOutput = combined;","                    this.networkData = sampled;\n                    this.rateOutput = combined;\n                    if(this.overviewInterfaceNode?.isConnected)overviewInterfaces(this.overviewInterfaceNode,sampled,rateStale);")
 overview_panel.write_text(overview_panel_src)
 overview_dashboard=a.output/"www/luci-static/resources/view/tgeek/dashboard.js"
 overview_dashboard_src=overview_dashboard.read_text()
 overview_dashboard_anchor="const inventoryNode = inventory(data[1] || {}, temperatures, uptimeNode);"
 if overview_dashboard_src.count(overview_dashboard_anchor)!=1:raise ValueError("overview inventory anchor missing")
 overview_dashboard.write_text(overview_dashboard_src.replace(overview_dashboard_anchor,overview_dashboard_anchor+"\n        if(scope === 'hardware')inventoryNode.querySelector('.tgeek-storage-column').appendChild(panel.renderOverviewInterfaces());"))

 # Merge disk temperature presentation by actual device identity; preserve raw source detail.
 disk_ui_file=a.output/"www/luci-static/resources/tgeek/panel.js"
 disk_ui_src=disk_ui_file.read_text()
 if disk_ui_src.count("E('div', {class:'tgeek-disk-row'}, [\n            E('span', {}, d.bus + ' · ' + d.device + ' · ' + d.model),")!=1:raise ValueError("disk compact UI anchor missing")
 disk_ui_src=disk_ui_src.replace("E('div', {class:'tgeek-disk-row'}, [\n            E('span', {}, d.bus + ' · ' + d.device + ' · ' + d.model),","E('div', {class:'tgeek-disk-row','data-disk-device':d.device}, [\n            E('span', {}, d.bus + ' · ' + d.device + ' · ' + d.model),")
 disk_ui_file.write_text(disk_ui_src)
 disk_ui_file=a.output/"www/luci-static/resources/view/tgeek/dashboard.js"
 disk_ui_src=disk_ui_file.read_text()
 if disk_ui_src.count("function diskHardware(data) {")!=1:raise ValueError("disk compact UI anchor missing")
 disk_ui_src=disk_ui_src.replace("function diskHardware(data) {","// Presentation-only local disk identity matching.\nfunction compactDiskTemperatures(root) {\n    const column=root.querySelector('.tgeek-storage-column');\n    if(!column)return;\n    const source=column.querySelector('.tgeek-inventory-temperatures');\n    const cards=Array.from(column.querySelectorAll('.tgeek-disk-item[data-disk-name]'));\n    const fallback=column.querySelector('.tg-disk-unmapped');\n    if(!source||!fallback)return;\n    const scope=source.firstElementChild?.firstElementChild?.textContent||'';\n    const host=scope.startsWith('PVE 宿主机');\n    const rows=Array.from(source.querySelectorAll('.tgeek-disk-row'));\n    const used=new Set();\n    for(const card of cards){\n        const name=card.dataset.diskName,nvme=/^(nvme\\d+)n\\d+$/.exec(name);\n        const matches=host?[]:rows.filter(row=>{\n            const device=row.dataset.diskDevice;\n            if(device===name)return true;\n            if(!nvme||device!==nvme[1])return false;\n            return cards.filter(c=>/^(nvme\\d+)n\\d+$/.exec(c.dataset.diskName)?.[1]===nvme[1]).length===1;\n        });\n        const temp=card.querySelector('.tg-disk-temp');\n        const row=matches.length===1?matches[0]:null;\n        if(row)used.add(row);\n        const value=row?.querySelector('strong')?.textContent||'—';\n        if(temp.textContent!==value)temp.textContent=value;\n        temp.title=row?scope+' · '+(row.querySelector('span')?.textContent||''):'暂无对应设备温度';\n    }\n    const unmatched=rows.filter(row=>!used.has(row));\n    const content=unmatched.map(row=>E('div',{class:'tg-disk-unmapped-row'},[\n        E('span',{},(host?'PVE 宿主 · ':'')+(row.dataset.diskDevice||row.querySelector('span')?.textContent||'磁盘')),\n        E('span',{},row.querySelector('strong')?.textContent||'—')\n    ]));\n    const key=JSON.stringify(content.map(n=>n.textContent));\n    if(fallback.dataset.content!==key){fallback.replaceChildren(...content);fallback.dataset.content=key;}\n    fallback.hidden=!unmatched.length;\n}\n\nfunction diskHardware(data) {")
 if disk_ui_src.count("E('div', {class:'tgeek-disk-item'}, [E('strong', {}, d.model || d.name),\n            E('span', {}, '/dev/' + d.name + ' · ' + capacity(d.bytes)),\n            E('small', {}, d.bus + ' · ' + d.kind)])))")!=1:raise ValueError("disk compact UI anchor missing")
 disk_ui_src=disk_ui_src.replace("E('div', {class:'tgeek-disk-item'}, [E('strong', {}, d.model || d.name),\n            E('span', {}, '/dev/' + d.name + ' · ' + capacity(d.bytes)),\n            E('small', {}, d.bus + ' · ' + d.kind)])))","E('div', {class:'tgeek-disk-item','data-disk-name':d.name,title:'/dev/'+d.name+' · '+d.bus+' · '+d.kind}, [\n            E('strong', {class:'tg-disk-model'}, d.model || d.name),\n            E('div',{class:'tg-disk-summary'},[E('span',{},capacity(d.bytes)),E('span',{class:'tg-disk-temp'},'—')])])))")
 if disk_ui_src.count("    if (disks) disks.replaceChildren(diskHardware(data));")!=1:raise ValueError("disk compact UI anchor missing")
 disk_ui_src=disk_ui_src.replace("    if (disks) disks.replaceChildren(diskHardware(data));","    if (disks) disks.replaceChildren(diskHardware(data));\n    compactDiskTemperatures(root);")
 if disk_ui_src.count("E('div', {class:'tgeek-disk-hardware-list'}, [diskHardware(data)]), temperatures])")!=1:raise ValueError("disk compact UI anchor missing")
 disk_ui_src=disk_ui_src.replace("E('div', {class:'tgeek-disk-hardware-list'}, [diskHardware(data)]), temperatures])","E('div', {class:'tgeek-disk-hardware-list'}, [diskHardware(data)]), E('div',{class:'tg-disk-unmapped',hidden:''}), E('details',{class:'tg-disk-source'},[E('summary',{},'磁盘来源与详情'),temperatures])])")
 if disk_ui_src.count("const inventoryNode = inventory(data[1] || {}, temperatures, uptimeNode);")!=1:raise ValueError("disk compact UI anchor missing")
 disk_ui_src=disk_ui_src.replace("const inventoryNode = inventory(data[1] || {}, temperatures, uptimeNode);","const inventoryNode = inventory(data[1] || {}, temperatures, uptimeNode);\n        compactDiskTemperatures(inventoryNode);\n        new MutationObserver(()=>compactDiskTemperatures(inventoryNode)).observe(temperatures,{childList:true,subtree:true,characterData:true});")
 disk_ui_file.write_text(disk_ui_src)
 # Compact status on the dedicated interfaces page; preserve error and stale semantics.
 port_status=panel.read_text()
 if port_status.count("sampled ? '接口/无线每 2 秒 · CPU/温度每 5 秒 · 设备流量估算每 5 秒（连接表较大时 10 秒） · 前端每 2 秒同步 · 样本 ' + sampled + ' · ' + (age <= 12 ? '数据新鲜' : '速率已清空') + ' · 累计最多 30 天，重启清零' :")!=1:raise ValueError("port status anchor missing")
 port_status=port_status.replace("sampled ? '接口/无线每 2 秒 · CPU/温度每 5 秒 · 设备流量估算每 5 秒（连接表较大时 10 秒） · 前端每 2 秒同步 · 样本 ' + sampled + ' · ' + (age <= 12 ? '数据新鲜' : '速率已清空') + ' · 累计最多 30 天，重启清零' :","sampled ? (this.rootNode?.closest('.tgeek-monitor-ports') ? '样本 ' + sampled + ' · ' + (age <= 12 ? '数据新鲜' : '速率已清空') : '接口/无线每 2 秒 · CPU/温度每 5 秒 · 设备流量估算每 5 秒（连接表较大时 10 秒） · 前端每 2 秒同步 · 样本 ' + sampled + ' · ' + (age <= 12 ? '数据新鲜' : '速率已清空') + ' · 累计最多 30 天，重启清零') :")
 if port_status.count("'接口详情 · 累计 / 链路'")!=1:raise ValueError("port detail label anchor missing")
 port_status=port_status.replace("'接口详情 · 累计 / 链路'","'接口详情'")
 panel.write_text(port_status)
 # Keep the existing lazy worker alive briefly across navigation; no new sampling loop.
 warm_worker=a.output/"usr/libexec/tgeek-panel-trafficd"
 warm_src=warm_worker.read_text()
 if warm_src.count('[ $((now - touched)) -le 6 ] || exit 0')!=1:raise ValueError("traffic worker idle anchor missing")
 warm_worker.write_text(warm_src.replace('[ $((now - touched)) -le 6 ] || exit 0','[ $((now - touched)) -le 60 ] || exit 0').replace('exits after the page stops reading for 6s','exits after the page stops reading for 60s'))
 warm_dash=dashboard.read_text()
 if warm_dash.count('panel.render(data[0], data[1], true)')!=1:raise ValueError("device scope anchor missing")
 dashboard.write_text(warm_dash.replace('panel.render(data[0], data[1], true)','panel.render(data[0], data[1], true, scope)'))
 warm_panel=panel.read_text()
 for old,new in [
  ("    render(result, hardware, hardwareOnly) {","    render(result, hardware, hardwareOnly, scope) {"),
  ("function deviceRates(output, state) {","function startDeviceWarmRead(owner,root,scope){\n if(scope!=='devices')return;\n const baseline=Number(owner.dataSampledAt)||0;\n const deadline=Date.now()+12000;\n const callback=owner.devicePoll;\n function tick(){\n  if(!root.isConnected||document.hidden||owner.devicePoll!==callback||Date.now()>=deadline)return;\n  if(!owner.dataStale&&!owner.dataError&&Number(owner.dataSampledAt)>baseline)return;\n  Promise.resolve(callback()).finally(()=>{\n   if(root.isConnected&&!document.hidden&&owner.devicePoll===callback&&Date.now()<deadline)\n    setTimeout(tick,1000);\n  });\n }\n setTimeout(tick,1000);\n}\nfunction deviceRates(output, state) {"),
  ("        poll.add(this.devicePoll, 5);","        poll.add(this.devicePoll, 5);\\n        startDeviceWarmRead(this,root,scope);".replace("\\n","\n"))]:
  if warm_panel.count(old)!=1:raise ValueError("device warm read anchor missing: "+old)
  warm_panel=warm_panel.replace(old,new)
 panel.write_text(warm_panel)
 # Mobile port view: preserve detail nodes, never retain measured heights.
 reading_panel=panel.read_text()
 for old,new in [
  ("function refreshPortPanel(current,next){","// Mobile detail text reconciliation: no measured-height or page-scroll writes.\nfunction mobilePortReading(node){\n    return !!(node&&node.isConnected&&node.closest('.tgeek-monitor-ports')&&window.matchMedia('(max-width: 900px)').matches);\n}\nfunction patchPortDetail(current,next){\n    if(current.nodeType!==next.nodeType||current.nodeName!==next.nodeName)return false;\n    if(current.nodeType===3){if(current.nodeValue!==next.nodeValue)current.nodeValue=next.nodeValue;return true;}\n    if(current.nodeType!==1)return true;\n    if(current.childNodes.length!==next.childNodes.length)return false;\n    for(const attr of Array.from(current.attributes))if(!next.hasAttribute(attr.name))current.removeAttribute(attr.name);\n    for(const attr of Array.from(next.attributes))if(current.getAttribute(attr.name)!==attr.value)current.setAttribute(attr.name,attr.value);\n    for(let i=0;i<current.childNodes.length;i++)if(!patchPortDetail(current.childNodes[i],next.childNodes[i]))return false;\n    return true;\n}\nfunction refreshPortPanel(current,next){"),
  ("if(detail.innerHTML!==next.innerHTML)detail.replaceChildren(...Array.from(next.childNodes));","if(detail.innerHTML!==next.innerHTML){\n            if(!mobilePortReading(detail)||detail.childNodes.length!==next.childNodes.length||!Array.from(detail.childNodes).every((n,i)=>patchPortDetail(n,next.childNodes[i])))detail.replaceChildren(...Array.from(next.childNodes));\n        }")]:
  if reading_panel.count(old)!=1:raise ValueError("mobile port reading anchor missing: "+old)
  reading_panel=reading_panel.replace(old,new)
 panel.write_text(reading_panel)
 # Guest NICs: merge verified host uplinks and guest-only byte rates.
 guest_src=panel.read_text()
 for old,new in [["function networkSample(output, previous) {","// Only use fresh, uniquely attached guest MAC evidence. Never copy host traffic.\nfunction guestUplink(p,data){\n    const t=data?.topology;\n    if(!t?.available||t.config_fresh!==true||t.partial===true||!Array.isArray(t.guests)||!Array.isArray(t.interfaces))return null;\n    const mac=String(p.mac||'').toLowerCase();\n    if(!/^(?:[0-9a-f]{2}:){5}[0-9a-f]{2}$/.test(mac)||mac==='00:00:00:00:00:00')return null;\n    const matches=t.guests.flatMap(g=>(g.nics||[]).filter(n=>String(n.mac||'').toLowerCase()===mac).map(n=>({g,n})));\n    if(matches.length!==1)return null;\n    const {g,n}=matches[0];if(g.type!=='qemu'||n.attached!==true||n.disabled===true)return null;\n    const byName=new Map(t.interfaces.map(i=>[i.name,i]));\n    const bridge=byName.get(n.bridge);\n    if(bridge?.kind!=='bridge'||!Array.isArray(bridge.members)||!bridge.members.includes(n.host_interface))return null;\n    const ports=Array.isArray(data.ports)?data.ports:[];\n    // Resolve direct physical members or a VLAN lower link. No bond/OVS or ambiguous inference.\n    const candidates=new Set();let ambiguous=false;\n    for(const name of bridge.members){\n        if(name===n.host_interface)continue;\n        const member=byName.get(name);\n        if(!member){ambiguous=true;continue;}\n        if(member.physical===true){candidates.add(name);continue;}\n        if(member.kind==='vlan'&&byName.get(member.lower)?.physical===true){candidates.add(member.lower);continue;}\n        if(/^(?:tap|fwpr|veth)\\d+[ip]\\d+$/.test(name))continue;\n        ambiguous=true;\n    }\n    const base={bridge:n.bridge,nic:null,speed:null,carrier:null,duplex:null};\n    if(ambiguous||candidates.size!==1)return base;\n    const name=[...candidates][0], found=ports.filter(x=>x.name===name);\n    if(found.length!==1)return base;\n    const port=found[0];\n    // Legacy vm_links, when resolved, must agree with live topology.\n    const legacy=(data.vm_links||[]).filter(x=>String(x.mac||'').toLowerCase()===mac&&x.resolved===true);\n    if(legacy.length>1||legacy.some(x=>x.nic!==name||x.bridge!==n.bridge||x.vmid!==g.vmid))return base;\n    return {...base,nic:name,speed:Number(port.speed)>0?Number(port.speed):null,carrier:port.carrier,duplex:port.duplex};\n}\nfunction guestPortRecords(records,network,data){\n    return records.map(p=>{\n        if(p.virtual!==true&&p.virtual!==1)return p;\n        const local=network?.guestPorts?.get(p.name);\n        const same=local&&String(p.mac||'').toLowerCase()===local.mac;\n        const q=same?{...p,carrier:local.carrier,guestRx:local.rxRate,guestTx:local.txRate}: {...p};\n        return {...q,guest:true,uplink:guestUplink(q,data)};\n    });\n}\nfunction guestSample(output,previous,counters){\n    const records=new Map();\n    for(const line of String(output||'').split('\\n')){\n        const [tag,name,mac,index,carrier,rx,tx,time]=line.split('\\t');\n        if(tag!=='TGEEK_GUEST_NIC'||!name||!mac||!index||!/^\\d+$/.test(rx||'')||!/^\\d+$/.test(tx||'')||!time)continue;\n        const at=Number(time),r=Number(rx),t=Number(tx);if(!Number.isFinite(at)||!Number.isSafeInteger(r)||!Number.isSafeInteger(t))continue;\n        const key='@guest:'+name,old=previous[key],row={mac,index,carrier,time:at,rx:r,tx:t,rxRate:null,txRate:null};\n        if(old&&old.mac===mac&&old.index===index&&r>=old.rx&&t>=old.tx){\n            const dt=at-old.time;\n            if(dt>0&&dt<=12){row.rxRate=(r-old.rx)/dt;row.txRate=(t-old.tx)/dt;}\n            else if(dt===0&&r===old.rx&&t===old.tx){row.rxRate=old.rxRate;row.txRate=old.txRate;}\n        }\n        counters[key]=row;records.set(name,row);\n    }\n    return records;\n}\nfunction portPveData(response){\n    if(!response?.ok)return null;\n    try{const line=String(response.output||'').split('\\n').find(x=>x.startsWith('TGEEK_PVE\\t'));return line?JSON.parse(line.slice(10)):null;}catch(e){return null;}\n}\nfunction networkSample(output, previous) {"],["return { interfaces, ports, counters, wanTotals, details, portDetails };","return { interfaces, ports, counters, wanTotals, details, portDetails, guestPorts:guestSample(output,previous,counters) };"],["        ['TGEEK_BRIDGE_'],","        ['TGEEK_BRIDGE_'],\n        ['TGEEK_GUEST_NIC\\t'],"],["function nicPanel(hardware, network, stale) {","function nicPanel(hardware, network, stale, pveData=null) {"],["const virtual=records.filter(n=>n.virtual===true||n.virtual===1);","const virtual=guestPortRecords(records.filter(n=>n.virtual===true||n.virtual===1),network,pveData);"],["const unknown=records.filter(n=>!physical.includes(n)&&!virtual.includes(n));","const unknown=records.filter(n=>!physical.includes(n)&&n.virtual!==true&&n.virtual!==1);"],["const speed=p=>!stale&&connected(p)&&Number(p.speed)>0?","const speed=p=>p.guest&&p.uplink?.nic&&!stale? (p.uplink.carrier===true&&p.uplink.speed? (p.uplink.speed>=1000?p.uplink.speed/1000+' GbE':p.uplink.speed+' Mbps')+' · 宿主':p.uplink.carrier===false?'宿主未连接':'宿主速率未知'):!stale&&connected(p)&&Number(p.speed)>0?"],["const state=p=>stale||!known(p)?'unknown':!connected(p)?'down':Number(p.speed)>=10000?'fast':Number(p.speed)>=2500?'multi':Number(p.speed)>=1000?'gig':Number(p.speed)>0?'slow':'unknown';","const state=p=>stale||!known(p)?'unknown':!connected(p)?'down':p.guest&&p.uplink?.nic?(p.uplink.carrier===false?'down':p.uplink.carrier!==true?'unknown':p.uplink.speed>=10000?'fast':p.uplink.speed>=2500?'multi':p.uplink.speed>=1000?'gig':p.uplink.speed>0?'slow':'unknown'):Number(p.speed)>=10000?'fast':Number(p.speed)>=2500?'multi':Number(p.speed)>=1000?'gig':Number(p.speed)>0?'slow':'unknown';"],["        const links=linksFor(p);const d=links.length===1?links[0]:null;","        const links=linksFor(p);const d=links.length===1?links[0]:null;\n        if(p.guest){const rate=v=>!stale&&Number.isFinite(v)&&v>=0?formatRate(v):'—';return [linkState(p),'↓ '+rate(p.guestRx),'↑ '+rate(p.guestTx),[d?'逻辑接口 · '+d.name:'虚拟网卡独立计数',p.uplink?.bridge,p.uplink?.nic?'宿主 · '+p.uplink.nic:p.uplink?'物理链路未确认':'宿主未关联'].filter(Boolean).join(' · ')];}"],["field('链路',stale?'样本过期':!known(p)?'未知':connected(p)?'已连接':'未连接'),field('协商速率',speed(p)),field('双工',p.duplex==='full'?'全双工':p.duplex==='half'?'半双工':'—'),field('MAC',p.mac),field('驱动',p.driver)","field('链路',stale?'样本过期':!known(p)?'未知':connected(p)?'已连接':'未连接'),field(p.guest&&p.uplink?.nic?'宿主协商速率':'协商速率',speed(p)),field(p.guest&&p.uplink?.nic?'宿主双工':'双工',(p.guest&&p.uplink?.nic?p.uplink.duplex:p.duplex)==='full'?'全双工':(p.guest&&p.uplink?.nic?p.uplink.duplex:p.duplex)==='half'?'半双工':'—'),field('MAC',p.mac),field('驱动',p.driver),...(p.guest?[field('PVE 网桥',p.uplink?.bridge),field('宿主物理网卡',p.uplink?.nic),field('虚拟网卡实时接收',!stale&&Number.isFinite(p.guestRx)?formatRate(p.guestRx):'—'),field('虚拟网卡实时发送',!stale&&Number.isFinite(p.guestTx)?formatRate(p.guestTx):'—')]:[])"],["const initialPve = result && result.pveInitial;","const initialPve = result && result.pveInitial;\n        this.portPveData=scope==='ports'?portPveData(initialPve):null;\n        this.portPveAt=Date.now();"],["nicPanel(hardware,network,stale)","nicPanel(hardware,network,stale,this.portPveData)"],["nicPanel(this.hardwareData,sampled,rateStale)","nicPanel(this.hardwareData,sampled,rateStale,Date.now()-this.portPveAt<=15000?this.portPveData:null)"],["nicPanel(this.hardwareData, this.networkData || {interfaces:[],wanTotals:{},portDetails:[]}, !!this.dataStale)","nicPanel(this.hardwareData, this.networkData || {interfaces:[],wanTotals:{},portDetails:[]}, !!this.dataStale,Date.now()-this.portPveAt<=15000?this.portPveData:null)"],["if(result?.pveEnvironment?.supported===true && result.pveEnvironment.enabled===true && result.pveEnvironment.configured===true)root.appendChild(E('section',{class:'tgeek-box tgeek-pve-host-ports'},[]));","// Host NICs are shown only as verified guest uplink metadata."],["                this.pveTrend.lastError = true;","                this.pveTrend.lastError = true;\n                this.portPveData=null;\n                const nic=root.querySelector('.tgeek-nic-hardware');if(nic&&scope==='ports')refreshPortPanel(nic,nicPanel(this.hardwareData,this.networkData,rateSnapshotStale(this.fastRateOutput||'',this.rateError)));"],["                    const diskTemperatureNode = this.diskTemperatureNode;","                    if(scope==='ports'){this.portPveData=data;this.portPveAt=Date.now();const nic=root.querySelector('.tgeek-nic-hardware');if(nic)refreshPortPanel(nic,nicPanel(this.hardwareData,this.networkData,rateSnapshotStale(this.fastRateOutput||'',this.rateError),data));}\n                    const diskTemperatureNode = this.diskTemperatureNode;"]]:
  if guest_src.count(old)!=1:raise ValueError("guest NIC anchor missing: "+old[:150])
  guest_src=guest_src.replace(old,new)
 panel.write_text(guest_src)
 guest_sampler=a.output/"usr/libexec/tgeek-panel-rates-sample"
 guest_sampler.write_text(guest_sampler.read_text()+"\n"+"-- Guest NIC counters: read only device-backed virtual NICs, never host counters.\nlocal guestPaths=call('ls -d /sys/class/net/*/device 2>/dev/null',8192) or ''\nlocal guestCount=0\nfor path in guestPaths:gmatch('[^\\r\\n]+') do\n local name=path:match('^/sys/class/net/([%w_.:-]+)/device$')\n if name and guestCount<32 then\n  local driver=(call('readlink -f '..path..'/driver 2>/dev/null',1024) or ''):gsub('%s+$','')\n  if driver:match('/virtio[^/]*$') or driver:match('/vmxnet[^/]*$') or driver:match('/xen[^/]*$') or driver:match('/hv_[^/]*$') then\n   guestCount=guestCount+1\n   local base='/sys/class/net/'..name\n   local mac=(read(base..'/address') or ''):lower()\n   local idx=read(base..'/ifindex') or ''\n   local carrier=read(base..'/carrier') or ''\n   local rx=read(base..'/statistics/rx_bytes') or ''\n   local tx=read(base..'/statistics/tx_bytes') or ''\n   if mac~='' and idx~='' and rx:match('^%d+$') and tx:match('^%d+$') then\n    io.write(table.concat({'TGEEK_GUEST_NIC',name,mac,idx,carrier,rx,tx,string.format('%.2f',uptime)},'\\t'),'\\n')\n   end\n  end\n end\nend\n")
 # Preserve AP uplink history separately from ordinary clients.
 ap_memory=a.output/"usr/share/tgeek-panel/topology-access.lua"
 ap_text=ap_memory.read_text()
 if not ap_text.endswith("return M\n"):raise ValueError("AP memory module anchor")
 ap_memory.write_text(ap_text[:-len("return M\n")]+"-- AP uplink memory is separate from endpoint association memory.\nfunction M.rememberApUplinks(out,previous)\n if type(out)~='table' or type(out.sampled_at)~='number' then return out end\n local now=out.sampled_at\n local map,old={},{}\n local function identity(n)\n  local i=n.info or {}\n  local m=tostring(i.ap_management_mac or i.chassis_id or i.mac or ''):lower()\n  if m=='' then return nil end\n  return m\n end\n local counts,oldCounts={},{}\n for _,n in ipairs(out.nodes or {})do\n  map[n.id]=n\n  if n.kind=='wifi' then local m=identity(n);if m then counts[m]=(counts[m] or 0)+1 end end\n end\n local validPrevious=type(previous)=='table' and type(previous.sampled_at)=='number' and previous.sampled_at<=now\n if validPrevious then for _,n in ipairs(previous.nodes or {})do\n  if n.kind=='wifi' then local m=identity(n);if m then old[m]=n;oldCounts[m]=(oldCounts[m] or 0)+1 end end\n end end\n local function fresh(at,stamp)\n  return type(at)=='number' and at>0 and at<=stamp and stamp-at<=90\n end\n local function observed(n,index,stamp)\n  local i=n.info or {};local parent=index[n.parent]\n  local port=index[i.ap_uplink_port] or parent\n  if not port or port.kind~='switch_port' or port.parent==nil or port.state=='down' or (port.info or {}).port_mapping=='bridge_only' then return nil end\n  if i.ap_uplink_lldp==true and fresh(i.ap_uplink_lldp_at,stamp) then return port.id,port.parent,i.ap_uplink_lldp_at,'lldp' end\n  if i.ap_uplink_fdb==true and fresh(i.ap_uplink_fdb_at,stamp) and not tostring(i.ap_uplink_evidence_source or ''):find('Web',1,true) then return port.id,port.parent,i.ap_uplink_fdb_at,'fdb' end\n  if parent==port and n.link=='learned' and i.switch_port==port.id and fresh(i.switch_fdb_at,stamp) then return port.id,port.parent,i.switch_fdb_at,'fdb' end\n  if parent==port and n.link=='lldp' and fresh(i.lldp_at,stamp) then return port.id,port.parent,i.lldp_at,'lldp' end\n  if i.ap_uplink_inferred==true and fresh(i.ap_uplink_inferred_at,stamp) and tonumber(i.ap_uplink_candidate_samples or 0)>=2 then return port.id,port.parent,i.ap_uplink_inferred_at,'inferred' end\n end\n local oldIndex={}\n if validPrevious then for _,n in ipairs(previous.nodes or {})do oldIndex[n.id]=n end end\n for _,n in ipairs(out.nodes or {})do if n.kind=='wifi' then\n  local i=n.info or {};n.info=i\n  local m=identity(n)\n  local prior=m and counts[m]==1 and oldCounts[m]==1 and old[m] or nil\n  local pi=prior and prior.info or {}\n  local saved,sw,at,kind=pi.last_ap_uplink_port,pi.last_ap_uplink_switch,pi.last_ap_uplink_at,pi.last_ap_uplink_kind\n  if prior and not saved then saved,sw,at,kind=observed(prior,oldIndex,previous.sampled_at) end\n  if type(at)~='number' or at>now or now-at>2592000 then saved=nil;sw=nil;at=nil;kind=nil end\n  local current,cs,ct,ck=observed(n,map,now)\n  local parent=map[n.parent]\n  local manual=map[i.manual_parent]\n  local manualExplicit=manual and (manual.kind=='switch_port' or manual.kind=='wifi')\n  local mesh=parent and parent.kind=='wifi' and n.link=='wireless' and i.backhaul==true and fresh(i.sampled_at,now) and (not at or i.sampled_at>at)\n  if manualExplicit or mesh then\n   -- Never overwrite an explicit assignment or a fresh wireless backhaul.\n  else\n   local accept=current and (not saved or (ct>=at and current==saved) or (ct>at and (ck~='inferred' or kind=='inferred')))\n   if accept then saved,sw,at,kind=current,cs,ct,ck end\n   if saved then\n    i.last_ap_uplink_port=saved;i.last_ap_uplink_switch=sw;i.last_ap_uplink_at=at;i.last_ap_uplink_kind=kind\n    local port=map[saved]\n    local safe=port and port.kind=='switch_port' and port.parent==sw and (port.info or {}).port_mapping~='bridge_only'\n    local seen={[n.id]=true};local walk=safe and port or nil\n    while walk do if seen[walk.id] then safe=false;break end;seen[walk.id]=true;walk=map[walk.parent] end\n    if safe and not accept then\n     n.parent=saved;n.link='remembered';i.ap_uplink_port=saved;i.ap_uplink_switch=sw;i.ap_uplink_remembered=true\n     i.ap_uplink_fdb=nil;i.ap_uplink_lldp=nil;i.ap_uplink_inferred=nil;i.ap_uplink_pending=nil\n     n.evidence='AP 上次定位：保留最后一次有依据的交换机端口；本轮未取得足够的新上联证据'\n    end\n   end\n  end\n end end\n return out\nend\n"+"return M\n")
 ap_norm=a.output/"usr/libexec/tgeek-topology-normalize.lua"
 ap_text=ap_norm.read_text()
 ap_anchor="result=access.inferApUplinks(result,previous);result=access.inferPassiveAccess"
 if ap_text.count(ap_anchor)!=2:raise ValueError("AP memory normalize anchor")
 ap_norm.write_text(ap_text.replace(ap_anchor,"result=access.inferApUplinks(result,previous);result=access.rememberApUplinks(result,previous);result=access.inferPassiveAccess"))
 ap_view=topology.read_text()
 ap_anchor="  if(n.kind==='wifi'&&i.ap_uplink_lldp){"
 if ap_view.count(ap_anchor)!=1:raise ValueError("AP memory view anchor")
 ap_view=ap_view.replace(ap_anchor,"  if(n.kind==='wifi'&&i.ap_uplink_remembered){const port=this.layout.map.get(i.last_ap_uplink_port);info.push(E('span',{},'AP 上次定位：'+(port?port.label:'交换机端口')+' · '+new Date(i.last_ap_uplink_at*1000).toLocaleString()+' · 本轮未确认上联'));}\n"+ap_anchor)
 topology.write_text(ap_view)
 # V1.2.22: opt-in per-terminal switch port measurements, independent of the
 # existing topology, interface, conntrack and wireless sampling schedules.
 rate_reader=a.output/"usr/libexec/tgeek-panel-rates"
 rr=rate_reader.read_text()
 def exact(source,old,new):
  if source.count(old)!=1:raise ValueError("switch rate integration anchor: "+old[:100])
  return source.replace(old,new)
 rr=exact(rr,'mv -f "$dir/reader-at.tmp" "$dir/reader-at"','''mv -f "$dir/reader-at.tmp" "$dir/reader-at"
# Only the terminal page activates the new optional SNMP sampler.
switch_scope=0
if [ "$#" -eq 1 ] && [ "$1" = devices ]; then
    switch_scope=1
    date +%s > "$dir/switch-reader-at.$$"
    mv -f "$dir/switch-reader-at.$$" "$dir/switch-reader-at"
fi
switch_snapshot() {
    [ "$switch_scope" -eq 1 ] || return 0
    printf 'TGEEK_SWITCH_SAMPLE\\t1\\n'
    if [ -s "$dir/switch.snapshot" ] && [ -r /etc/tgeek-panel/switches.json ] &&
       ! [ /etc/tgeek-panel/switches.json -nt "$dir/switch.snapshot" ]; then
        cat "$dir/switch.snapshot"
    fi
    return 0
}''')
 rr=exact(rr,'    printf \'TGEEK_RATE_NOW\\t%s\\n\' "${uptime_now:-0}"\n    exit 0','    switch_snapshot\n    printf \'TGEEK_RATE_NOW\\t%s\\n\' "${uptime_now:-0}"\n    exit 0')
 rr=exact(rr,'printf \'TGEEK_RATE_CACHE\\t%s\\t%s\\n\' "$sampled" "$age"','switch_snapshot\nprintf \'TGEEK_RATE_CACHE\\t%s\\t%s\\n\' "$sampled" "$age"')
 rate_reader.write_text(rr)
 rate_update=a.output/"usr/libexec/tgeek-panel-rates-update"
 ru=rate_update.read_text()
 ru+="""
-- A separate worker; never perform SNMP in this fast interface sampler.
local switchReader=tonumber(read(dir..'/switch-reader-at'))
local switchConfig=read('/etc/tgeek-panel/switches.json')
if switchReader and now>=switchReader and now-switchReader<=6
 and switchConfig and #switchConfig<=16384 and switchConfig:match('"address"')
 and due(dir..'/switch-trigger-at',10) then
 os.execute('python3 /usr/libexec/tgeek-switch-rates.py </dev/null >/dev/null 2>&1 &')
end
"""
 rate_update.write_text(ru)
 acl=a.output/"usr/share/rpcd/acl.d/tgeek-panel.json"
 av=json.loads(acl.read_text())
 av["tgeek-panel"]["read"]["file"]["/usr/libexec/tgeek-panel-rates devices"]=["exec"]
 acl.write_text(json.dumps(av,indent=2)+"\n")
 q=panel.read_text()
 q=exact(q,"        ['TGEEK_BRIDGE_'],","        ['TGEEK_BRIDGE_'],\n        ['TGEEK_SWITCH_SAMPLE\\t', 'TGEEK_SWITCH_RATE\\t'],")
 q=exact(q,"function lanDevices(output, flowState, stale) {",'''function switchDeviceRates(output) {
    const rates=new Map(), duplicates=new Set();
    const now=Number((output.match(/^TGEEK_RATE_NOW\\t(\\d+(?:\\.\\d+)?)$/m)||[])[1]);
    if(!Number.isFinite(now))return rates;
    for(const line of output.split('\\n')){
        const [tag,mac,down,up,at,interval,port,scope]=line.split('\\t');
        if(tag!=='TGEEK_SWITCH_RATE'||!(/^[0-9a-f]{2}(:[0-9a-f]{2}){5}$/).test(mac||'')||
           !(/^\\d+\\.\\d+\\.\\d+\\.\\d+\\/\\d+$/).test(port||''))continue;
        const rx=Number(down),tx=Number(up),age=now-Number(at),dt=Number(interval);
        if([down,up,at,interval].some(v=>!v||!(/^\\d+(?:\\.\\d+)?$/).test(v))||
           ![rx,tx,age,dt].every(Number.isFinite)||Math.min(rx,tx,age)<0||age>25||dt<3||dt>40)continue;
        if(rates.has(mac)||duplicates.has(mac)){rates.delete(mac);duplicates.add(mac);continue;}
        rates.set(mac,{rate:[rx,tx],source:(scope==='confirmed'?'SNMP端口实测':'SNMP端口实测（候选关联，非独立终端计数）')+' · '+port.replace('/','/ifIndex ')+' · '+Math.round(dt)+' 秒平均'});
    }
    return rates;
}
function lanDevices(output, flowState, stale) {''')
 q=exact(q,"    const ranked = [...devices.values()].map(device => {\n        const delta = rates.get(device.mac);","    const switchRates=stale?new Map():switchDeviceRates(output);\n    const ranked = [...devices.values()].map(device => {\n        const originalDelta = rates.get(device.mac);\n        const originalSource = sources.get(device.mac) || '';\n        const measured = !device.wireless&&!originalSource.startsWith('hostapd AP 终端计数')?switchRates.get(device.mac):null;\n        const delta = measured?measured.rate:originalDelta;")
 q=exact(q,"        const recentTraffic = delta && delta[0] + delta[1] > 0;","        const recentTraffic = originalDelta && originalDelta[0] + originalDelta[1] > 0;")
 q=exact(q,"        const source = sources.get(device.mac) || '';","        const source = measured?measured.source:originalSource;")
 q=exact(q,"source.startsWith('conntrack估算')) ?","source.startsWith('conntrack估算') || source.startsWith('SNMP端口实测')) ?")
 q=exact(q,"return { rows: ranked, ready, elapsed, online: ranked.filter(d => d.status === '在线').length };","return { rows: ranked, ready:ready||ranked.some(d=>d.speedSource.startsWith('SNMP端口实测')), elapsed, online: ranked.filter(d => d.status === '在线').length };")
 q=exact(q,"        return fs.exec(readRates, []).then(response => {","        return fs.exec(readRates, this.switchRateScope==='devices'?['devices']:[]).then(response => {")
 q=exact(q,"            const hasDeviceSnapshot = response.stdout.includes('TGEEK_DEVICE_SAMPLE\\t') ||","            const hasDeviceSnapshot = response.stdout.includes('TGEEK_SWITCH_SAMPLE\\t') || response.stdout.includes('TGEEK_DEVICE_SAMPLE\\t') ||")
 q=exact(q,"        this.startRateHeartbeat(root);","        this.switchRateScope=scope;\n        this.startRateHeartbeat(root);")
 panel.write_text(q)
 # V1.2.23: protect AP forwarding paths without changing topology layout.
 boundary_file=a.output/"usr/share/tgeek-panel/topology-access.lua"
 boundary=boundary_file.read_text()
 if not boundary.endswith('return M\n'):raise ValueError('AP boundary module anchor')
 boundary_file.write_text(boundary[:-len('return M\n')]+"-- FDB locates a forwarding path, never proves an endpoint is wired.\nfunction M.guardApPortBoundary(out)\n local map,apPorts={},{}\n for _,n in ipairs(out.nodes)do map[n.id]=n end\n local function add(port)\n  if map[port] and map[port].kind=='switch_port' then apPorts[port]=true end\n end\n for _,n in ipairs(out.nodes)do\n  local i=n.info or {}\n  if n.kind=='wifi' then\n   add(n.parent);add(i.ap_uplink_port);add(i.last_ap_uplink_port)\n  elseif n.kind=='client' and (i.ap_association or i.connection_medium=='wireless' or i.last_attachment_medium=='wireless') then\n   add(i.switch_port)\n  end\n end\n for _,n in ipairs(out.nodes)do\n  local i=n.info or {};local p=map[n.parent]\n  if n.kind=='client' and not i.manual_parent and not i.pve_vm and not i.pve_ambiguous\n   and n.link~='wireless' and n.link~='remembered' and not i.ap_association\n   and map[i.switch_port] and map[i.switch_port].kind=='switch_port' and apPorts[i.switch_port] and p and (p.id==i.switch_port or p.kind=='group' and p.parent==i.switch_port) then\n   p=map[i.switch_port]\n   -- Keep the FDB path, but put an unassociated endpoint in a clearly\n   -- labelled shared downstream group, not directly on the switch jack.\n   local id='group:'..p.id..':ap-pending'\n   if not map[id] and #out.nodes<192 then\n    local g={id=id,parent=p.id,kind='group',label='AP 下游 · 接入待辨',state='unknown',link='inference',\n      evidence='该端口已有 AP 或无线终端上联证据；未取得此终端的 AP 关联，不判断实际接入方式',\n      info={medium_ap_pending=true,shared_downstream=true}}\n    out.nodes[#out.nodes+1]=g;map[id]=g\n   end\n   if map[id] then n.parent=id;n.link='inference' end\n   i.connection_medium='unresolved';i.confirmed_terminal_port=nil;i.confirmed_terminal_port_id=nil\n   i.attachment_pending=true\n   n.evidence='FDB 定位到 AP 下游转发端口；缺少该终端当前无线关联，不能认定为物理直连'\n  elseif n.kind=='client' and n.link=='remembered' and i.last_attachment_medium=='wireless' then\n   i.connection_medium='wireless';i.confirmed_terminal_port=nil;i.confirmed_terminal_port_id=nil\n  end\n end\n return out\nend\n"+'return M\n')
 boundary_norm=a.output/"usr/libexec/tgeek-topology-normalize.lua"
 bn=boundary_norm.read_text()
 anchor='result=access.remember(result,previous);result=access.finalizeClients(result,evidence.contains)'
 if bn.count(anchor)!=2:raise ValueError('AP boundary normalization anchor')
 boundary_norm.write_text(bn.replace(anchor,'result=access.guardApPortBoundary(result);result=access.remember(result,previous);result=access.guardApPortBoundary(result);result=access.finalizeClients(result,evidence.contains)'))
 # Apply the verified r50 vendor-specific anchors, leaving other adapters intact.
 for change in json.loads((pathlib.Path(__file__).parent/"vendor-wireless-1.2.23.json").read_text()):
  f=a.output/change["path"];src=f.read_text()
  if src.count(change["old"])!=1:raise ValueError("vendor wireless anchor: "+change["path"])
  f.write_text(src.replace(change["old"],change["new"]))
 # V1.2.24: explicit NX54 selection and conservative cross-vendor MAC imports.
 for change in json.loads((pathlib.Path(__file__).parent/"device-compat-1.2.24.json").read_text()):
  f=a.output/change["path"];src=f.read_text()
  if src.count(change["old"])!=1:raise ValueError("device compatibility anchor: "+change["path"]+" "+change["old"][:80])
  f.write_text(src.replace(change["old"],change["new"]))
 # Standalone device and topology layout only; retain original polling and data.
 for change in json.loads((pathlib.Path(__file__).parent/"compact-layout-1.2.24.json").read_text()):
  f=a.output/change["path"];src=f.read_text()
  if src.count(change["old"])!=1:raise ValueError("compact layout anchor: "+change["path"]+" "+change["old"][:80])
  f.write_text(src.replace(change["old"],change["new"]))
 # Keep the extra metadata invisible outside the standalone device page.
 f=dashboard;src=f.read_text();anchor_css="const scoped = "
 if src.count(anchor_css)!=1:raise ValueError("compact CSS anchor")
 css=".tg-lan-extra{display:none}"+(pathlib.Path(__file__).parent/"compact-devices-1.2.24.css").read_text()
 f.write_text(src.replace(anchor_css,anchor_css+json.dumps(css)+"+"))
 # r4: explicit current endpoint media can invalidate obsolete wireless history.
 media_access=a.output/"usr/share/tgeek-panel/topology-access.lua"
 media_src=media_access.read_text()
 old="   if type(at)=='number' and at<=out.sampled_at and not confirmed and (n or count<96)then"
 new="""   local engineAt=n and tonumber(n.info.engine_medium_at)
   if engineAt and engineAt<=out.sampled_at and out.sampled_at-engineAt<=90
    and engineAt>=(tonumber(at)or 0) and (n.info.engine_medium=='wired'or n.info.engine_medium=='unknown') then confirmed=true end
"""+old
 if media_src.count(old)!=1:raise ValueError("r4 history guard anchor missing")
 media_access.write_text(media_src.replace(old,new))
 # V1.3.2: last location is independent of lease/online status and never expires by age.
 location_access=a.output/"usr/share/tgeek-panel/topology-access.lua"
 location_src=location_access.read_text()
 def location_replace(old,new):
  nonlocal location_src
  if location_src.count(old)!=1:raise ValueError("location memory anchor missing: "+old[:80])
  location_src=location_src.replace(old,new)
 location_replace("observedParent(last,old,previous.sampled_at,2592000)","observedParent(last,old,previous.sampled_at,math.huge)")
 location_replace("and (n.info.engine_medium=='wired'or n.info.engine_medium=='unknown') then confirmed=true end","and medium=='wireless' and n.info.engine_medium=='wired' then confirmed=true end")
 location_replace("if confirmed and kind~='inferred' and newKind=='inferred' then confirmed=false end","if confirmed and newKind=='inferred' and (kind~='inferred' or n.parent~=last.parent) then confirmed=false end")
 location_replace("return 'unknown','inferred',fresh(i.passive_traffic_at) or now","return i.connection_medium=='wired' and 'wired' or 'unknown','inferred',fresh(i.passive_traffic_at) or now")
 location_replace("if type(at)=='number' and at<=out.sampled_at and not confirmed and (n or count<96)then","if type(at)=='number' and at<=out.sampled_at and not confirmed and (n or count<96) and not (n and (n.info.manual_parent or n.info.pve_vm or n.info.pve_ambiguous)) then")
 location_replace("     n.info.last_attachment_at=at;n.info.last_attachment_medium=medium","     n.info.last_attachment_at=at;n.info.last_attachment_medium=medium\n     if medium=='wired' then n.info.connection_medium='wired' end")
 location_replace("function M.remember(out,previous)","M.locationEvidence=observedParent\nfunction M.remember(out,previous)")
 location_access.write_text(location_src)
 # Protect confirmed guest NIC edges in both topology projections.
 physical_view=a.output/"www/luci-static/resources/tgeek/topology.js"
 physical_src=physical_view.read_text()
 old="  if(!observed||n.parent!==ownerRoot)continue;"
 new="  if(!observed)continue;"
 if physical_src.count(old)!=1:raise ValueError("PVE observed edge anchor missing")
 physical_src=physical_src.replace(old,new)
 old="  (arr(n.logical).length&&guest&&n.info.pve_local||!n.info.docker_carrier&&(arr(n.logical).length||n.info.role&&!n.info.carrier_role)));"
 new="  !n.info.docker_carrier&&!['docker_network','docker_service','tunnel'].includes(n.kind)&&!/^docker|^veth/.test(n.device||'')&&(arr(n.logical).length&&guest&&n.info.pve_local||arr(n.logical).length||n.info.role&&!n.info.carrier_role));"
 if physical_src.count(old)!=1:raise ValueError("PVE carrier isolation anchor missing")
 physical_src=physical_src.replace(old,new)
 old=" if(logicalView)for(const [id,edge]of confirmedApPorts){"
 new=" for(const [id,edge]of confirmedApPorts){"
 if physical_src.count(old)!=1:raise ValueError("AP projection anchor missing")
 physical_src=physical_src.replace(old,new)
 physical_view.write_text(physical_src)
 # V1.3.1-r3: retain all explicit AP MAC aliases for physical uplink lookup.
 ap_file=a.output/"usr/share/tgeek-panel/topology-ap.lua"
 ap_src=ap_file.read_text()
 old="n.info.ap_source=s.source;n.info.experimental=true;n.info.sampled_at=s.at"
 new=old+";n.info.ap_mac_aliases=obj(a.macs)"
 if ap_src.count(old)!=1:raise ValueError("AP alias anchor missing")
 ap_file.write_text(ap_src.replace(old,new))
 snmp_file=a.output/"usr/share/tgeek-panel/topology-snmp.lua"
 snmp_src=snmp_file.read_text()
 old="addAlias(info.ap_management_mac);addAlias(info.chassis_id)"
 new=old+";addAlias(info.mac);for _,m in ipairs(info.ap_mac_aliases or {})do addAlias(m)end"
 if snmp_src.count(old)!=1:raise ValueError("SNMP AP alias anchor missing")
 snmp_src=snmp_src.replace(old,new)
 # A partial unrelated subsystem must not veto explicit fresh SNMP evidence.
 start=snmp_src.index("function M.linkApNodes")
 tail=snmp_src[start:]
 old=" if out.partial==true then return out end\n"
 if tail.count(old)!=1:raise ValueError("SNMP partial guard anchor missing")
 tail=tail.replace(old,"",1)
 snmp_file.write_text(snmp_src[:start]+tail)
 # Install the optional, manual SKS3200 model before calculating the
 # protected topology digest. Existing switch protocols remain unchanged.
 from sks3200_integration import attach as attach_sks3200
 attach_sks3200(a.output)
 # V1.3.0 independent wireless engine: install beside the verified Panel,
 # but do not enable it or replace the legacy collector by default.
 protected_rel=[
  "usr/libexec/tgeek-topology-switches.lua",
  "usr/libexec/tgeek-topology-pve.lua",
  "usr/share/tgeek-panel/topology-access.lua",
  "usr/share/tgeek-panel/topology-pve.lua",
  "usr/share/tgeek-panel/topology-snmp.lua",
  "usr/share/tgeek-panel/topology-wireless.lua",
 ]
 from topology_boundary_fix import attach_access, attach_ui
 attach_access(a.output)
 protected_before={rel:hashlib.sha256((a.output/rel).read_bytes()).hexdigest() for rel in protected_rel}
 protected_manifest=a.output/"usr/share/tgeek-panel/wireless-engine-protected.sha256"
 protected_manifest.parent.mkdir(parents=True,exist_ok=True)
 protected_manifest.write_text("".join(digest+"  /"+rel+"\n" for rel,digest in protected_before.items()))
 engine_src=pathlib.Path(__file__).resolve().parents[1]/"wireless-engine"
 engine_dst=a.output/"usr/share/tgeek-wireless-engine"
 for source in engine_src.rglob("*.lua"):
  rel=source.relative_to(engine_src)
  target=engine_dst/rel
  target.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(source,target)
 daemon=a.output/"usr/libexec/tgeek-wireless-engine-daemon.lua"
 daemon.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(engine_src/"daemon.lua",daemon);daemon.chmod(0o755)
 shutil.copy2(engine_src/"topology-bridge.lua",a.output/"usr/share/tgeek-panel/topology-wireless-engine-bridge.lua")
 mode_src=engine_src/"tgeek-wireless-engine-mode"
 mode_dst=a.output/"usr/libexec/tgeek-wireless-engine-mode"
 shutil.copy2(mode_src,mode_dst);mode_dst.chmod(0o755)
 init_src=engine_src/"init.d/tgeek-wireless-engine"
 init_dst=a.output/"etc/init.d/tgeek-wireless-engine"
 init_dst.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(init_src,init_dst);init_dst.chmod(0o755)
 ap_merge=a.output/"usr/share/tgeek-panel/topology-ap.lua"
 ap_text=ap_merge.read_text()
 old_controller="""if a.controller and n.kind=='router' then
      n.info.linksys_controller={source='领势 JNAP 登录成功',at=s.at};n.evidence='领势控制器本轮 JNAP 登录成功';ids[id]=n
     else"""
 new_controller="""if a.controller and n.kind=='router' then
      if a.controller_protocol and a.controller_protocol~='linksys' then
       n.info.ap_controller={vendor=txt(a.controller_protocol),source=s.source,at=s.at};n.evidence='AP 控制器本轮管理接口认证成功'
      else
       n.info.linksys_controller={source='领势 JNAP 登录成功',at=s.at};n.evidence='领势控制器本轮 JNAP 登录成功'
      end
      ids[id]=n
     else"""
 if ap_text.count(old_controller)!=1:raise ValueError("V1.3.0 generic AP controller anchor missing")
 ap_merge.write_text(ap_text.replace(old_controller,new_controller))
 collect=a.output/"usr/libexec/tgeek-topology-collect"
 collect_text=collect.read_text()
 old_wireless='''lua /usr/libexec/tgeek-topology-wireless.lua "$work" prepare 2>/dev/null || :
for job in "$work"/wireless-[0-3]; do
    [ -d "$job" ] || continue
    timeout 18 lua /usr/libexec/tgeek-topology-wireless.lua "$job" collect &
done'''
 new_wireless='''if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then
    [ ! -s /var/run/tgeek-wireless/engine.json ] || head -c 131073 /var/run/tgeek-wireless/engine.json > "$work/wireless-engine"
else
    lua /usr/libexec/tgeek-topology-wireless.lua "$work" prepare 2>/dev/null || :
    for job in "$work"/wireless-[0-3]; do
        [ -d "$job" ] || continue
        timeout 18 lua /usr/libexec/tgeek-topology-wireless.lua "$job" collect &
    done
fi'''
 if collect_text.count(old_wireless)!=1:raise ValueError("V1.3.0 topology collector anchor missing")
 collect.write_text(collect_text.replace(old_wireless,new_wireless))
 normalize=a.output/"usr/libexec/tgeek-topology-normalize.lua"
 normalize_text=normalize.read_text()
 anchor_ap="result=ap.merge(result,apSnapshots,evidence.contains)"
 if normalize_text.count(anchor_ap)!=1:raise ValueError("V1.3.0 topology bridge anchor missing")
 bridge_code='''local engineProjection=parse('wireless-engine',131072)
if engineProjection then
 local bridge=dofile('/usr/share/tgeek-panel/topology-wireless-engine-bridge.lua')
 local converted=bridge.snapshot(engineProjection,s.at)
 if converted then
  apSnapshots[#apSnapshots+1]=converted
  local diag={address=converted.controller_address or '',kind='v1.3.0',state=converted.valid and 'readable' or 'unavailable',source='TGEEK V1.3.0 unified wireless engine'}
  wirelessDiagnostics[#wirelessDiagnostics+1]=diag
  result.ap_sources[#result.ap_sources+1]=diag
 end
end
'''
 normalize_text=normalize_text.replace(anchor_ap,bridge_code+anchor_ap)
 media_anchor='result=access.guardApPortBoundary(result);result=access.remember(result,previous);result=access.guardApPortBoundary(result);result=access.finalizeClients(result,evidence.contains)'
 if normalize_text.count(media_anchor)!=2:raise ValueError("r4 media integration anchor missing")
 normalize_text=normalize_text.replace(media_anchor,'result=access.guardApPortBoundary(result);if engineProjection then result=dofile("/usr/share/tgeek-panel/topology-wireless-engine-bridge.lua").applyMedia(result,engineProjection) end;result=access.remember(result,previous);result=access.guardApPortBoundary(result);if engineProjection then result=dofile("/usr/share/tgeek-panel/topology-wireless-engine-bridge.lua").applyMedia(result,engineProjection) end;result=access.finalizeClients(result,evidence.contains)')
 # Persistent endpoint history is used solely by remember(), never by live
 # PVE, rate sampling, AP uplink inference or interface discovery.
 previous_anchor="local previous=parse('previous',196608);local interval="
 if normalize_text.count(previous_anchor)!=1:raise ValueError("location previous anchor missing")
 location_load="""local previous=parse('previous',196608)
local location=dofile('/usr/share/tgeek-wireless-engine/location-memory.lua')
local locationPath='/etc/tgeek-panel/location-memory.json'
local locationLedger=location.load(locationPath,json)
local locationDirty=false
local locationOK,locationPrior=pcall(location.previous,previous,locationLedger,result.sampled_at,access)
if not locationOK then locationPrior=previous end
local interval="""
 normalize_text=normalize_text.replace(previous_anchor,location_load)
 if normalize_text.count("access.remember(result,previous)")!=2:raise ValueError("location remember anchor missing")
 normalize_text=normalize_text.replace("access.remember(result,previous)","access.remember(result,locationPrior)")
 # Capture evidence before pruning expired offline endpoints. This is pure
 # in-memory merging; the final successful sample commits the ledger once.
 old="result=access.finalizeClients(result,evidence.contains)"
 if normalize_text.count(old)<3:raise ValueError("location display filter anchor missing")
 normalize_text=normalize_text.replace("end;"+old,"end;local locationChanged;locationLedger,locationChanged=location.merge(locationLedger,result,access);locationDirty=locationDirty or locationChanged;"+old)

 old="os.exit(1)else print(body)end"
 if normalize_text.count(old)!=1:raise ValueError("location persistence anchor missing")
 normalize_text=normalize_text.replace(old,"os.exit(1)else pcall(location.save,locationPath,json,locationLedger,result,access,locationDirty);print(body)end")
 normalize.write_text(normalize_text)
 for rel,expected in protected_before.items():
  actual=hashlib.sha256((a.output/rel).read_bytes()).hexdigest()
  if actual!=expected:raise ValueError("V1.3.0 wireless integration changed protected topology source: "+rel)
 # Explicit opt-in only: no post-install service enable command.
 import subprocess
 for generated in (collect,normalize,init_dst,mode_dst):
  if generated.suffix==".lua":continue
  subprocess.run(["sh","-n",str(generated)],check=True)
 # Verify the generated scripts, not only the source wrappers.
 import subprocess
 for generated in (panel,topology,dashboard,overview_file,a.output/"www/luci-static/resources/tgeek/switches.js"):
  subprocess.run(["node","--check",str(generated)],check=True)

 # V1.3.3-r2: replace the legacy subtree-width allocator after all prior patches.
 topology_src=topology.read_text()
 layout_start=topology_src.index(" const pitch=cardWidth",topology_src.index("function layoutNodes("))
 layout_end=topology_src.index(" place(tree,20,36);",layout_start)+len(" place(tree,20,36);")
 layout_body=(pathlib.Path(__file__).parent/"topology-layer-layout.js").read_text()
 # Route same-row WAN links independently from the next layer's bus.
 edge_curve="'M '+from.x+' '+(from.y+49)+' C '+from.x+' '+(from.y+85)+', '+to.x+' '+(to.y-70)+', '+to.x+' '+(to.y-33)"
 if topology_src.count(edge_curve)!=1:raise ValueError("WAN path anchor missing")
 topology_src=topology_src[:layout_start]+layout_body+topology_src[layout_end:]
 topology_src=topology_src.replace(edge_curve,"sameRowUplink(from,to)||"+edge_curve)
 topology_src=topology_src.replace("function layoutNodes(","function sameRowUplink(from,to){\n if(to.id!=='view:internet'||from.y!==to.y)return null;\n const direction=Math.sign(to.x-from.x);\n if(Math.abs(to.x-from.x)===cardWidth+24)\n  return 'M '+(from.x+direction*cardWidth/2)+' '+(from.y-cardTop+cardHeight/2)+' H '+(to.x-direction*cardWidth/2);\n const top=from.y-cardTop;\n const span=Math.round(Math.abs(to.x-from.x)/(cardWidth+24));\n const offset=Math.min(24,10+7*(span-2));\n const entry=to.x-direction*Math.min(40,8*(span-2));\n return 'M '+(from.x+direction*cardWidth/4)+' '+top+' V '+(top-offset)+' H '+entry+' V '+top;\n}\n"+"function layoutNodes(",1)
 topology.write_text(topology_src)
 subprocess.run(["node","--check",str(topology)],check=True)

 # V1.3.3-r3: classified wireless connection editor, using the existing RPC.
 wireless_view=a.output/"www/luci-static/resources/tgeek/wireless.js"
 wireless_view.write_text((pathlib.Path(__file__).parent/"wireless-classified.js").read_text())
 subprocess.run(["node","--check",str(wireless_view)],check=True)
 cfg_file=a.output/"usr/share/tgeek-panel/wireless-config.lua"
 cfg_src=cfg_file.read_text()
 # Some verified Panel snapshots already accept diagnostic-only Magic.
 if "vendor~='h3c-magic'" not in cfg_src and "vendor=='h3c-magic'" not in cfg_src:
  old="vendor~='xiaomi'then"
  if cfg_src.count(old)!=1:raise ValueError("Magic config vendor anchor missing")
  cfg_src=cfg_src.replace(old,"vendor~='xiaomi'and vendor~='h3c-magic'then")
  old=" if kind=='http'then\n  n.username="
  if cfg_src.count(old)!=1:raise ValueError("Magic config credentials anchor missing")
  cfg_src=cfg_src.replace(old," if kind=='http'and vendor=='h3c-magic'then\n  n.mesh_credentials=false\n elseif kind=='http'then\n  n.username=")
  cfg_file.write_text(cfg_src)
 # Enforce brand/protocol pairs at the RPC boundary, not only in the editor.
 cfg_src=cfg_file.read_text()
 old=" local https=kind=='omada'or c.https==true;"
 if cfg_src.count(old)!=1:raise ValueError("wireless protocol guard anchor missing")
 cfg_src=cfg_src.replace(old," if kind=='snmp'and vendor~='auto'and vendor~='h3c'or kind=='ssh'and vendor~='auto'and vendor~='h3c'and vendor~='ruijie'then return nil,'品牌与读取方式不匹配'end\n"+old)
 cfg_file.write_text(cfg_src)
 rpc_file=a.output/"usr/libexec/rpcd/tgeek.wireless"
 rpc_src=rpc_file.read_text()
 # Reload only the opt-in TGEEK collector after successful configuration writes.
 old="rows=kept;status();return"
 if rpc_src.count(old)!=1:raise ValueError("wireless remove anchor missing")
 rpc_src=rpc_src.replace(old,"rows=kept;os.execute('if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then /etc/init.d/tgeek-wireless-engine restart >/dev/null 2>&1 & fi');status();return")
 old="local saved,err=cfg.write(rows,original);if not saved then reply({error=err});return end"
 if rpc_src.count(old)!=1:raise ValueError("wireless save anchor missing")
 rpc_src=rpc_src.replace(old,old+"\nos.execute('if [ -f /etc/tgeek-panel/wireless-engine-enabled ]; then /etc/init.d/tgeek-wireless-engine restart >/dev/null 2>&1 & fi')")
 rpc_file.write_text(rpc_src)
 # Reuse the native WAN projection for each local PVE uplink.
 src=topology.read_text()
 start=src.index("  const wan=interfaces.filter(n=>n.info.pve_local")
 end=src.index("\n }\n // The physical topology",start)
 src=src[:start]+src[end:]
 anchor="   if(!guest&&n.info.role==='uplink')add("
 if src.count(anchor)!=1:raise ValueError("WAN projection anchor changed")
 src=src.replace(anchor,r"""   const guestWan=guest&&n.info.pve_local&&(n.info.role==='uplink'||arr(n.logical).some(name=>/^wan\d*$/.test(name)));
   if(guestWan){
    n.parent=ownerRoot;
    n.link='membership';
    if(n.info.role!=='uplink'){
     n.info.role='uplink';
     n.info.role_evidence='OpenWrt 已配置的 WAN 接口名；当前上联状态看接口与路由';
    }
   }
   if(guestWan||(!guest&&n.info.role==='uplink'))add(""")
 src=src.replace("(n.kind==='upstream'||n.info.role==='uplink'&&n.parent==='view:wan-group')","n.kind==='upstream'")
 topology.write_text(src)
 attach_ui(a.output)
 subprocess.run(["node","--check",str(topology)],check=True)
 print("Embedded Panel r50:",len(list(a.output.rglob("*"))),"paths")
if __name__=="__main__":main()
