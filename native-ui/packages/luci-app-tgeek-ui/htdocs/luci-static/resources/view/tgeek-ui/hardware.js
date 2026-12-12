'use strict';
'require view';
'require rpc';
'require ui';
'require view.tgeek.dashboard as dashboard';
const status=rpc.declare({object:'tgeek-pve-pair',method:'status',expect:{'':{}}});
const pair=rpc.declare({object:'tgeek-pve-pair',method:'pair',params:['code','host','port','token'],expect:{'':{}}});
const disable=rpc.declare({object:'tgeek-pve-pair',method:'disable',expect:{'':{}}});
function pairing(initial,environment){
 const label=E('span',{},'正在读取配对状态…');
 let last=initial&&initial.ok?Date.now():0;
 function showSample(sample){if(sample.state==='connected'||sample.ok){last=sample.at||Date.now();label.textContent='已连接 · '+(sample.host||'PVE')+' · '+new Date(last).toLocaleTimeString()}else if(sample.state!=='disabled'){label.textContent='采集失败'+(last?' · 上次成功 '+new Date(last).toLocaleTimeString():'')}}
 const code=E('input',{type:'password',autocomplete:'off',placeholder:'粘贴 PVE 终端生成的完整配对码','aria-label':'PVE 配对码'});
 const host=E('input',{type:'text',placeholder:'192.168.1.254','aria-label':'PVE IP'});
 const port=E('input',{type:'number',min:1,max:65535,value:18765,'aria-label':'PVE 端口'});
 const token=E('input',{type:'password',autocomplete:'new-password',placeholder:'输入 Token；已保存且地址不变可留空','aria-label':'Token'});
 const button=E('button',{type:'button',class:'btn cbi-button-action'},'验证并配对');
 const off=E('button',{type:'button',class:'btn'},'解除配对');
 const writable=L.hasViewPermission();
 function update(){return status().then(s=>{label.textContent=s.ok===false?'无法读取配对状态':s.enabled&&s.configured?'已配置 · '+s.url:'未配对（物理机无需设置）';if(s.enabled&&s.configured&&initial)showSample(initial);off.disabled=!writable||!s.enabled;try{const u=new URL(s.url);host.value=u.hostname;port.value=u.port||18765}catch(e){}}).catch(()=>{label.textContent='无法读取配对状态';off.disabled=true})}
 code.disabled=host.disabled=port.disabled=token.disabled=button.disabled=!writable;
 button.addEventListener('click',async()=>{button.disabled=true;off.disabled=true;try{const value=code.value;code.value='';const secret=token.value;token.value='';const res=await pair(value,host.value,port.value,secret);if(!res.ok)throw Error(res.error||'配对失败');label.textContent='配对成功，正在刷新';location.reload()}catch(e){ui.addNotification(null,E('p',{},e.message),'danger');await update()}finally{button.disabled=!writable}});
 off.addEventListener('click',()=>ui.showModal('解除 PVE 配对',[E('p',{},'仅停止 TGEEK UI 读取宿主机数据，不停止 PVE 服务。'),E('button',{type:'button',class:'btn',click:ui.hideModal},'取消'),' ',E('button',{type:'button',class:'btn cbi-button-action',click:async()=>{ui.hideModal();try{const res=await disable();if(!res.ok)throw Error('解除配对失败');location.reload()}catch(e){ui.addNotification(null,E('p',{},e.message),'danger')}}},'确认')]));
 update();
 const section=E('section',{class:'tg-pve-pair'},[E('div',{class:'tg-pve-head'},[E('strong',{},'PVE 宿主采集'),label]),E('details',{},[E('summary',{},environment==='qemu_candidate'?'PVE 配对验证（QEMU/KVM 候选）':'配对设置'),E('p',{},['在 PVE SSH 执行一键安装命令，复制生成的配对码。已有 Exporter 无需重装。仅可信内网使用。 ',E('a',{href:'https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/main/TGEEK-UI-PVE-Install.md',target:'_blank',rel:'noopener noreferrer'},'安装教程')]),E('div',{class:'tg-pve-controls'},[E('label',{},['PVE IP',host]),E('label',{},['端口',port]),E('label',{},['Token',token])]),E('p',{},'或使用完整配对码：'),E('div',{class:'tg-pve-controls'},[code,button,off])])]);
 section.updateSample=showSample;return section;
}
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
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){const env=data[0].pveEnvironment||{};const config=env.supported===true?pairing(data[0].pveInitial,env.environment):null;const root=E('div',{class:'tgeek-ui-monitor tgeek-monitor-hardware'},[E('h2',{},'系统总览'),...(config?[config]:[]),dashboard.render(data,'hardware'),E('style',{},css)]);root.addEventListener('tgeek-pve-sample',e=>config?.updateSample(e.detail));return root}});
