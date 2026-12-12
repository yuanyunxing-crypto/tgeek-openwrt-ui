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
`;
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){const env=data[0].pveEnvironment||{};const config=env.supported===true?pairing(data[0].pveInitial,env.environment):null;const root=E('div',{class:'tgeek-ui-monitor tgeek-monitor-hardware'},[E('h2',{},'系统总览'),...(config?[config]:[]),dashboard.render(data,'hardware'),E('style',{},css)]);root.addEventListener('tgeek-pve-sample',e=>config?.updateSample(e.detail));return root}});
