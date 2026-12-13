'use strict';
'require view';
'require rpc';
'require ui';
'require fs';
'require poll';
'require view.tgeek.dashboard as dashboard';
const css=`
/* Hardware overview only: follow the active LuCI/TGEEK theme typography and palette. */
.tgeek-monitor-hardware{--hw-text:var(--tg-text,var(--text-color-highest,inherit));--hw-muted:var(--tg-muted,var(--text-color-medium,#64748b));--hw-line:var(--tg-line,var(--border-color-medium,#d5deeb));--hw-surface:var(--tg-surface,var(--background-color-high,transparent));--hw-soft:var(--tg-nav,var(--background-color-medium,transparent));--hw-accent:var(--primary-color-high,#2D5092);font-family:inherit;font-size:13px;line-height:1.55;color:var(--hw-text);font-weight:400}
.tgeek-monitor-hardware .tgeek-dashboard,.tgeek-monitor-hardware .tgeek-dashboard *,.tgeek-monitor-hardware .tg-pve-pair,.tgeek-monitor-hardware .tg-pve-pair *{font-family:inherit!important;text-shadow:none}
.tgeek-monitor-hardware>h2{font-size:18px!important;font-weight:500!important;line-height:1.5;margin:0 0 12px}
.tgeek-monitor-hardware .tgeek-dashboard{font-size:13px!important;line-height:1.55;color:var(--hw-text)}
.tgeek-monitor-hardware .tgeek-dashboard h3,.tgeek-monitor-hardware .tgeek-dashboard h4{font-size:15px!important;font-weight:500!important;line-height:1.5;margin:0 0 8px}
.tgeek-monitor-hardware .tgeek-dashboard strong,.tgeek-monitor-hardware .tgeek-dashboard b,.tgeek-monitor-hardware .tgeek-dashboard summary,.tgeek-monitor-hardware .tg-pve-pair strong{font-weight:400!important}
.tgeek-monitor-hardware .tgeek-dashboard small,.tgeek-monitor-hardware .tgeek-dashboard .tgeek-meta,.tgeek-monitor-hardware .tgeek-dashboard .tgfm-sample-status{font-size:11px!important;font-weight:400!important;line-height:1.5;color:var(--hw-muted);opacity:1!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-inventory{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);padding:14px 16px!important;gap:22px!important;margin:0 0 10px!important;font-size:13px!important;border:1px solid var(--hw-line);border-radius:6px!important;background:var(--hw-surface);color:var(--hw-text);align-items:start}
.tgeek-monitor-hardware .tgeek-system-inventory,.tgeek-monitor-hardware .tgeek-storage-column{min-width:0}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-system-fields{display:grid;grid-template-columns:minmax(0,1fr)!important;gap:0!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-system-fields>.tgeek-inventory-item{grid-column:1/-1;display:grid;grid-template-columns:minmax(112px,36%) minmax(0,1fr);gap:12px;align-items:baseline;padding:5px 0;margin:0!important;font-size:13px!important;line-height:1.5;border-bottom:1px solid var(--hw-line)}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-system-fields>.tgeek-inventory-item:last-child{border-bottom:0}
.tgeek-monitor-hardware .tgeek-inventory-item>span{color:var(--hw-muted);font-weight:400!important;white-space:normal}
.tgeek-monitor-hardware .tgeek-inventory-item>strong{text-align:left!important;overflow-wrap:anywhere;min-width:0;color:var(--hw-text);font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-disk-inventory{max-height:none!important;overflow:visible;grid-template-columns:minmax(0,1fr);gap:6px}
.tgeek-monitor-hardware .tgeek-disk-item{padding:10px 12px;gap:3px;border-radius:5px;background:var(--hw-soft);color:var(--hw-text);font-size:13px;font-weight:400;line-height:1.5}
.tgeek-monitor-hardware .tgeek-inventory-temperatures{border-color:var(--hw-line);padding-top:8px;margin-top:10px}
.tgeek-monitor-hardware .tgeek-disk-row{font-size:13px;line-height:1.5;align-items:baseline;gap:12px;font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tgeek-dashboard button,.tgeek-monitor-hardware .tg-pve-pair button{font:inherit!important;font-weight:400!important;border-radius:5px;box-shadow:none}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-local-cpu,.tgeek-monitor-hardware .tgeek-dashboard .tgeek-host-cpu{padding:14px 16px!important;border-color:var(--hw-line)!important;border-radius:6px!important;background:var(--hw-surface);color:var(--hw-text);margin-top:10px!important}
.tgeek-monitor-hardware .tgeek-pve-heading{gap:8px 16px;align-items:baseline;margin-bottom:8px!important;min-height:0!important}
.tgeek-monitor-hardware .tgeek-pve-heading h3{margin:0!important}
.tgeek-monitor-hardware .tgeek-pve-heading small{max-width:100%;overflow-wrap:anywhere}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary{gap:8px!important;margin:8px 0!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary .tgeek-card{padding:10px 12px!important;border-color:var(--hw-line)!important;border-radius:5px!important;gap:4px;background:var(--hw-soft)}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-local-cpu-metrics{grid-template-columns:repeat(3,minmax(0,1fr))!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary strong,.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary .tgeek-metric-value{font-size:20px!important;font-weight:400!important;line-height:1.35;font-variant-numeric:tabular-nums;color:var(--hw-text)}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary .tgeek-card>small{font-size:12px!important;color:var(--hw-muted)}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-compact-fold{border-color:var(--hw-line)!important;padding-top:8px!important;margin-top:8px!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-compact-fold>summary{font-size:12px!important;font-weight:400!important;color:var(--hw-muted);line-height:1.6}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-cores{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:8px 24px!important;margin:8px 0!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-core{grid-template-columns:minmax(68px,auto) minmax(24px,1fr) minmax(46px,auto) minmax(56px,auto)!important;gap:8px!important;min-width:0;font-size:12px!important;line-height:1.5;color:var(--hw-text);font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tgeek-pve-core>strong{overflow-wrap:anywhere}
.tgeek-monitor-hardware .tgeek-pve-core>b{text-align:right;white-space:nowrap}
.tgeek-monitor-hardware .tgeek-pve-track{height:6px;border-radius:3px;background:var(--hw-line)}
.tgeek-monitor-hardware .tgeek-pve-fill{background:var(--hw-accent);border-radius:3px}
.tgeek-monitor-hardware .tgeek-cpu-trend-meta,.tgeek-monitor-hardware .tgeek-cpu-trend-axis,.tgeek-monitor-hardware .tgeek-cpu-trend-time{font-size:11px!important;font-weight:400!important;line-height:1.4;color:var(--hw-muted);font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tgeek-cpu-trend-meta>span{color:var(--hw-accent)}
.tgeek-monitor-hardware .tgeek-cpu-trend-meta small{opacity:1!important}
.tgeek-monitor-hardware .tgeek-cpu-trend-time{opacity:1!important}
.tgeek-monitor-hardware .tg-pve-pair{border:1px solid var(--hw-line);border-radius:6px;padding:12px 16px;margin-bottom:12px;background:var(--hw-surface)}
.tgeek-monitor-hardware .tg-pve-head,.tgeek-monitor-hardware .tg-pve-controls{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.tgeek-monitor-hardware .tg-pve-head{justify-content:space-between}
.tgeek-monitor-hardware .tg-pve-head>span{font-size:12px;color:var(--hw-muted)}
.tgeek-monitor-hardware .tg-pve-controls input{flex:1 1 240px;min-width:0}
.tgeek-monitor-hardware .tg-pve-pair details{margin-top:8px}
@media(max-width:1100px){.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-cores{grid-template-columns:minmax(0,1fr)!important}}
@media(max-width:900px){.tgeek-monitor-hardware .tgeek-dashboard .tgeek-inventory{grid-template-columns:minmax(0,1fr)!important;gap:16px!important;padding:12px!important}.tgeek-monitor-hardware .tgeek-dashboard .tgeek-local-cpu,.tgeek-monitor-hardware .tgeek-dashboard .tgeek-host-cpu{padding:12px!important}}
@media(max-width:520px){.tgeek-monitor-hardware .tgeek-dashboard .tgeek-system-fields>.tgeek-inventory-item{grid-template-columns:minmax(88px,35%) minmax(0,1fr);gap:8px}.tgeek-monitor-hardware .tgeek-dashboard .tgeek-local-cpu-metrics{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:5px!important}.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary .tgeek-card{padding:8px!important}.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary .tgeek-metric-value{font-size:17px!important}.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-core{gap:6px!important;grid-template-columns:minmax(55px,auto) minmax(18px,1fr) minmax(40px,auto) minmax(49px,auto)!important}}

/* Stable, compact presentation for independently polled monitoring modules. */
.tgeek-monitor-hardware .tgfm-root,.tgeek-monitor-hardware .tgeek-mosdns-summary{border-color:var(--hw-line)!important;border-radius:6px!important;color:var(--hw-text);background:var(--hw-surface)}
.tgeek-monitor-hardware .tgfm-root summary,.tgeek-monitor-hardware .tgfm-root strong,.tgeek-monitor-hardware .tgeek-mosdns-summary strong{font-weight:400!important}
.tgeek-monitor-hardware .tgfm-root>details>summary,.tgeek-monitor-hardware .tgeek-mosdns-head>strong{font-size:15px!important;font-weight:500!important}
.tgeek-monitor-hardware .tgfm-brief-status{font-size:11px!important;color:var(--hw-muted);margin:4px 0!important;min-height:1.5em}
.tgeek-monitor-hardware .tgfm-metric,.tgeek-monitor-hardware .tgfm-chart-card,.tgeek-monitor-hardware .tgeek-mosdns-metric{border-color:var(--hw-line)!important;border-radius:5px!important}
.tgeek-monitor-hardware .tgfm-metric strong,.tgeek-monitor-hardware .tgeek-mosdns-metric strong{font-size:20px!important;line-height:1.35;font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tgfm-metric small,.tgeek-monitor-hardware .tgeek-mosdns-metric small,.tgeek-monitor-hardware .tgeek-mosdns-metric span{font-size:11px!important;color:var(--hw-muted);opacity:1!important}
.tgeek-monitor-hardware .tgfm-root .tgfm-note,.tgeek-monitor-hardware .tgfm-root .tgfm-detail{border-color:var(--hw-line)!important}
.tgeek-monitor-hardware .tgfm-root .tgfm-note>summary,.tgeek-monitor-hardware .tgfm-root .tgfm-detail>summary{font-size:12px!important;color:var(--hw-muted)}
.tgeek-monitor-hardware .tgfm-root .tgfm-controls select,.tgeek-monitor-hardware .tgfm-root .tgfm-controls button,.tgeek-monitor-hardware .tgfm-root .tgfm-rank-heading select{font:inherit!important;font-size:12px!important;font-weight:400!important}
.tgeek-monitor-hardware .tgfm-root .tgfm-scroll{overflow:auto;overscroll-behavior:contain;min-width:0}
.tgeek-monitor-hardware .tgfm-root .tgfm-topology-svg{display:block;min-height:0}
.tgeek-monitor-hardware .tgfm-root .tgfm-rank-row{border-color:var(--hw-line);font-weight:400}
.tgeek-monitor-hardware .tgfm-root .tgfm-rank-value{font-weight:400;font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tgfm-root .tgfm-interface-list{gap:5px}
@media(max-width:650px){.tgeek-monitor-hardware .tgfm-root .tgfm-controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.tgeek-monitor-hardware .tgfm-root .tgfm-controls select,.tgeek-monitor-hardware .tgfm-root .tgfm-controls button{width:100%;max-width:100%!important;min-height:38px;height:auto}.tgeek-monitor-hardware .tgfm-root .tgfm-controls select:first-child{grid-column:1/-1}.tgeek-monitor-hardware .tgfm-root .tgfm-chart-grid{grid-template-columns:minmax(0,1fr)!important}.tgeek-monitor-hardware .tgfm-root .tgfm-analytics-grid{display:block}.tgeek-monitor-hardware .tgfm-root .tgfm-scroll{max-height:320px;overflow-x:auto}.tgeek-monitor-hardware .tgfm-root .tgfm-rank-row{grid-template-columns:18px minmax(0,1fr) 85px!important}.tgeek-monitor-hardware .tgfm-root .tgfm-rank-plot{grid-column:2/4}.tgeek-monitor-hardware .tgfm-root .tgfm-metrics{grid-template-columns:repeat(2,minmax(0,1fr))!important}.tgeek-monitor-hardware .tgfm-metric strong,.tgeek-monitor-hardware .tgeek-mosdns-metric strong{font-size:17px!important}}

/* Compact logical-interface summary below disk hardware; no fixed height. */
.tgeek-monitor-hardware .tg-overview-interfaces{border-top:1px solid var(--hw-line);margin-top:12px;padding-top:10px;min-width:0}
.tgeek-monitor-hardware .tg-overview-interfaces h3{margin:0 0 6px!important;font-size:14px!important}
.tgeek-monitor-hardware .tg-overview-if-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:6px;align-items:start;min-width:0}
.tgeek-monitor-hardware .tg-overview-if{display:grid;grid-template-columns:34px minmax(0,1fr) auto;gap:8px;align-items:center;min-width:0;padding:7px 8px;border:1px solid var(--hw-line);border-radius:5px;background:var(--hw-soft);font-size:12px;line-height:1.4}
.tgeek-monitor-hardware .tg-overview-if-role{display:grid;place-items:center;height:28px;border:1px solid var(--hw-accent);color:var(--hw-accent);border-radius:4px;font-size:10px;position:relative}
.tgeek-monitor-hardware .tg-overview-if-role:after{content:"";position:absolute;right:2px;top:2px;width:4px;height:4px;border-radius:50%;background:#27956c}
.tgeek-monitor-hardware .tg-overview-if[data-state=down] .tg-overview-if-role:after,.tgeek-monitor-hardware .tg-overview-if[data-state=stale] .tg-overview-if-role:after{background:var(--hw-muted)}
.tgeek-monitor-hardware .tg-overview-if-info,.tgeek-monitor-hardware .tg-overview-if-rates{display:flex;flex-direction:column;gap:2px;min-width:0}
.tgeek-monitor-hardware .tg-overview-if-name,.tgeek-monitor-hardware .tg-overview-if-ip{overflow-wrap:anywhere}
.tgeek-monitor-hardware .tg-overview-if-rates{font-size:11px;color:var(--hw-accent);text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tg-overview-if-empty[hidden]{display:none!important}
@media(max-width:420px){.tgeek-monitor-hardware .tg-overview-if{grid-template-columns:30px minmax(0,1fr) auto;gap:5px;padding:6px}.tgeek-monitor-hardware .tg-overview-if-rates{font-size:10px}}

.tgeek-monitor-hardware .tgeek-disk-item{gap:4px;padding:9px 12px}
.tgeek-monitor-hardware .tg-disk-model{font-size:13px!important;line-height:1.45;overflow-wrap:anywhere}
.tgeek-monitor-hardware .tg-disk-summary,.tgeek-monitor-hardware .tg-disk-unmapped-row{display:flex;align-items:baseline;justify-content:space-between;gap:10px;font-size:12px;line-height:1.4;font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tg-disk-summary>span:first-child,.tgeek-monitor-hardware .tg-disk-unmapped-row>span:first-child{color:var(--hw-muted)}
.tgeek-monitor-hardware .tg-disk-temp,.tgeek-monitor-hardware .tg-disk-unmapped-row>span:last-child{white-space:nowrap}
.tgeek-monitor-hardware .tg-disk-source{margin-top:6px;font-size:11px;color:var(--hw-muted)}
.tgeek-monitor-hardware .tg-disk-source>summary{cursor:pointer;font-weight:400}
.tgeek-monitor-hardware .tg-disk-source .tgeek-inventory-temperatures{margin:4px 0 0;padding-top:4px}
.tgeek-monitor-hardware .tg-disk-unmapped{margin-top:6px}
.tgeek-monitor-hardware .tg-disk-unmapped[hidden]{display:none!important}
`;
function connectionCount(root){
 const value=E('span',{},'读取中…');const bar=E('progress',{max:100,value:0,style:'width:100%;height:10px'});
 const block=E('section',{class:'tg-conntrack',style:'padding:10px 12px;border:1px solid var(--hw-line);border-radius:6px;margin:0 0 10px'},[E('div',{style:'display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap'},[E('strong',{},'活动连接'),value]),bar]);
 const tick=()=>{if(!root.isConnected){poll.remove(tick);return Promise.resolve();}if(document.hidden)return Promise.resolve();return Promise.all([fs.trimmed('/proc/sys/net/netfilter/nf_conntrack_count'),fs.trimmed('/proc/sys/net/netfilter/nf_conntrack_max')]).then(([c,m])=>{if(!/^\\d+$/.test(c)||!/^\\d+$/.test(m)||Number(m)<=0)throw Error('invalid');const pct=Number(c)/Number(m)*100;value.textContent=c+' / '+m+' ('+pct.toFixed(1)+'%)';bar.value=Math.min(100,pct);}).catch(()=>{value.textContent='暂不可用';bar.value=0;});};
 poll.add(tick,5);return block;
}
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){const env=data[0].pveEnvironment||{};const initial=data[0].pveInitial||{};const root=E('div',{class:'tgeek-ui-monitor tgeek-monitor-hardware'},[E('h2',{},'系统总览'),dashboard.render(data,'hardware'),E('style',{},css)]);const dashboardNode=root.querySelector('.tgeek-dashboard');const inventory=root.querySelector('.tgeek-inventory');const count=connectionCount(root);if(inventory)inventory.after(count);else root.appendChild(count);if(env.supported===true||!env.environment){const label=E('span',{},initial.ok?'已连接 · '+(initial.host||'PVE'):env.enabled&&env.configured?'采集失败或等待采样':env.supported?'未配对':'环境检测或 RPC 不可用');const section=E('section',{class:'tg-pve-pair'},[E('div',{class:'tg-pve-head'},[E('strong',{},'PVE 宿主采集'),label,E('a',{href:L.url('admin/system/tgeek-branding')},'设置')])]);count.after(section);root.addEventListener('tgeek-pve-sample',e=>{label.textContent=e.detail.state==='connected'?'已连接 · '+(e.detail.host||'PVE'):'采集失败';});}return root}});
