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
.tgeek-monitor-hardware{font-family:inherit;font-size:inherit;line-height:1.55;color:inherit;font-weight:400}
.tgeek-monitor-hardware .tgeek-dashboard,.tgeek-monitor-hardware .tgeek-dashboard *{font-family:inherit;text-shadow:none}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-inventory{padding:16px!important;gap:18px!important;font-size:14px!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-inventory-item{font-size:13px!important;margin:6px 0!important;line-height:1.55}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-inventory-item strong{font-weight:400}
.tgeek-monitor-hardware .tgeek-dashboard h3{font-size:15px!important;font-weight:500}
.tgeek-monitor-hardware .tgeek-dashboard small,.tgeek-monitor-hardware .tgeek-dashboard .tgfm-sample-status,.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-core{font-size:12px!important;opacity:1!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgfm-metric strong,.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary strong{font-size:20px!important;font-weight:400;font-variant-numeric:tabular-nums}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-disk-inventory{max-height:none!important;overflow:visible}
.tgeek-monitor-hardware .tgeek-dashboard strong,.tgeek-monitor-hardware .tgeek-dashboard b,.tgeek-monitor-hardware .tgeek-dashboard summary,.tgeek-monitor-hardware .tg-pve-pair strong{font-weight:400!important}
.tgeek-monitor-hardware .tgeek-dashboard h3,.tgeek-monitor-hardware .tgeek-dashboard h4{font-weight:500!important}
.tgeek-monitor-hardware .tgeek-dashboard .tgeek-pve-summary strong,.tgeek-monitor-hardware .tgeek-dashboard .tgfm-metric strong{font-weight:400!important}
.tg-pve-pair{border:1px solid var(--border-color-medium,#d5deeb);border-radius:6px;padding:12px 16px;margin-bottom:12px}
.tg-pve-head,.tg-pve-controls{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.tg-pve-head{justify-content:space-between}.tg-pve-controls input{flex:1 1 240px;min-width:0}
.tg-pve-pair details{margin-top:8px}
`;
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){const env=data[0].pveEnvironment||{};const config=env.supported===true?pairing(data[0].pveInitial,env.environment):null;const root=E('div',{class:'tgeek-ui-monitor tgeek-monitor-hardware'},[E('h2',{},'系统总览'),...(config?[config]:[]),dashboard.render(data,'hardware'),E('style',{},css)]);root.addEventListener('tgeek-pve-sample',e=>config?.updateSample(e.detail));return root}});
