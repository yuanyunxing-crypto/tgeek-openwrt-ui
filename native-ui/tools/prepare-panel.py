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
        const root = E('div', {class:'tgeek-dashboard tgeek-layout-compact'}, [E('style', {}, css+scoped), inventoryNode, slot, extras]);""")
 replace("const slot = E('div', {}, [panel.render(data[0], data[1], true)]);","const slot = E('div', {}, [panel.render(data[0], data[1], true)]);")
 replace("return panel.loadInitial().then(result => [result, {}]);","return Promise.all([panel.loadInitial(),panel.loadPveEnvironment()]).then(([result,env]) => (env.supported&&env.enabled&&env.configured?panel.loadPveSample():Promise.resolve({ok:false,state:'disabled',output:''})).then(pve=>[{...result,pveInitial:pve,pveEnvironment:env},{}]));")
 replace("panel.diskDetails(data[0])","panel.diskDetails(data[0].pveInitial && data[0].pveInitial.ok ? {output:data[0].pveInitial.output,stale:false} : data[0])")
 dashboard.write_text(s)
 acl=a.output/"usr/share/rpcd/acl.d/tgeek-panel.json"
 grants=json.loads(acl.read_text())
 grants["tgeek-panel"]["read"]["ubus"]["tgeek-pve-pair"]=["sample","status"]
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
   if(!this.fullscreenShell)choice.zoom=Math.max(.85,Math.min(2,(size.width-24)/choice.layout.width));""")
 patch("if(!this.fullscreenShell&&typeof window!=='undefined')this.viewport.style.setProperty('--tgeek-nettop-height',Math.round(Math.min(size.height,Math.max(280,this.layout.height*this.zoom+20)))+'px');","if(!this.fullscreenShell)this.viewport.style.removeProperty('--tgeek-nettop-height');")
 # The standalone viewport is the only outer frame. Do not draw a duplicate
 # SVG frame around the single logical/physical region; retain its caption.
 patch("""drawing.appendChild(svg('rect',{x:zone.x,y:zone.y,width:zone.width,height:zone.height,rx:12,fill:zone===l.zones[0]?'var(--background-color-high, #fbfdff)':'var(--background-color-medium, #f8fafc)',stroke:'var(--border-color-medium, #e7edf5)'}));""","""if(l.zones.length>1)drawing.appendChild(svg('rect',{x:zone.x,y:zone.y,width:zone.width,height:zone.height,rx:12,fill:zone===l.zones[0]?'var(--background-color-high, #fbfdff)':'var(--background-color-medium, #f8fafc)',stroke:'var(--border-color-medium, #e7edf5)'}));""")
 patch("this.surfaceOffset={x:Math.max(0,(w-rw)/2),y:Math.max(0,(h-rh)/2)};","this.surfaceOffset={x:Math.max(0,(w-rw)/2),y:this.fullscreenShell?Math.max(0,(h-rh)/2):8};")
 patch("height:'+Math.max(h,rh)+'px'","height:'+Math.max(h,rh+this.surfaceOffset.y+8)+'px'")
 patch("const pitch=cardWidth+8,gutter=12,levelStep=cardHeight+22,rowGap=12,weights=new Map();","const pitch=cardWidth+24,gutter=24,levelStep=cardHeight+44,rowGap=28,weights=new Map();")
 patch("const limit=Math.max(pitch,budget-(source.length>1?gutter:0));","const limit=Math.max(pitch,budget-(source.length>1?gutter:0));\n  // Each terminal group owns its own subtree and a dedicated left-side wiring lane.\n  if(source.every(c=>c.kind==='client'&&!(children.get(c.id)||[]).length)){\n   const columns=Math.max(1,Math.min(Math.ceil(source.length/2),Math.floor((limit-gutter)/pitch)));\n   const rows=[];\n   for(let i=0;i<source.length;i+=columns){const kids=source.slice(i,i+columns).map(c=>measure(c,pitch,false));rows.push({kids,width:kids.length*pitch,height:cardHeight});}\n   // One row for small groups when they fit; otherwise two or more as space requires.\n   if(source.length<=4&&source.length*pitch+gutter<=limit){const kids=source.map(c=>measure(c,pitch,false));rows.splice(0,rows.length,{kids,width:kids.length*pitch,height:cardHeight});}\n   return {n,rows,wrap:rows.length>1,width:Math.max(...rows.map(r=>r.width))+gutter,height:levelStep+rows.length*cardHeight+(rows.length-1)*rowGap};\n  }")
 patch("const share=logicalView&&(bareRouter||['vm_router','hypervisor'].includes(n.kind))&&width>=items.length*pitch;","const share=width>=items.length*pitch;")
 patch("const switchBranch=item.kind==='switch'||item.info.manual_icon==='switch';\n    const terminals=switchBranch?(children.get(item.id)||[]).filter(kid=>!children.has(kid.id)).length:0;\n    const leafWidth=terminals>1?terminals*pitch+gutter:0;","const terminals=(children.get(item.id)||[]).filter(kid=>kid.kind==='client'&&!children.has(kid.id)).length;\n    const leafWidth=terminals>4?Math.ceil(terminals/2)*pitch+gutter:0;")
 patch("row=rows.find(row=>row.width+child.width<=width&&row.height>=child.height);","row=rows.find(row=>row.width+child.width<=width);")
 patch("const bus=parent.x,join=n.y-cardTop-9;","const bus=parent.left+6,join=n.y-cardTop-12;")
 patch("let childLeft=left+inset+(box.width-inset-row.width)/2;","const spare=Math.max(0,box.width-inset-row.width),gap=row.kids.length>1?spare/row.kids.length:0;\n   let childLeft=left+inset+(row.kids.length>1?gap/2:spare/2);")
 patch("childLeft+=child.width;","childLeft+=child.width+gap;")
 patch("const tree=measure(root,Math.max(pitch+gutter,availableWidth-40)),positioned=new Map();","const tree=measure(root,Math.max(pitch+gutter,availableWidth-40)),positioned=new Map();\n if(tree.width<availableWidth-40)tree.width=availableWidth-40;")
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
