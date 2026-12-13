'use strict';
'require baseclass';
'require rpc';
'require ui';
const status=rpc.declare({object:'tgeek-pve-pair',method:'status',expect:{'':{}}});
const pair=rpc.declare({object:'tgeek-pve-pair',method:'pair',params:['code','host','port','token'],expect:{'':{}}});
const disable=rpc.declare({object:'tgeek-pve-pair',method:'disable',expect:{'':{}}});
function pairing(initial,environment,writable){
 const label=E('span',{},'正在读取配对状态…');
 let last=initial&&initial.ok?Date.now():0;
 function showSample(sample){if(sample.state==='connected'||sample.ok){last=sample.at||Date.now();label.textContent='已连接 · '+(sample.host||'PVE')+' · '+new Date(last).toLocaleTimeString()}else if(sample.state!=='disabled'){label.textContent='采集失败'+(last?' · 上次成功 '+new Date(last).toLocaleTimeString():'')}}
 const code=E('input',{type:'password',autocomplete:'off',placeholder:'粘贴 PVE 终端生成的完整配对码','aria-label':'PVE 配对码'});
 const host=E('input',{type:'text',placeholder:'192.168.1.254','aria-label':'PVE IP'});
 const port=E('input',{type:'number',min:1,max:65535,value:18765,'aria-label':'PVE 端口'});
 const token=E('input',{type:'password',autocomplete:'new-password',placeholder:'输入 Token；已保存且地址不变可留空','aria-label':'Token'});
 const button=E('button',{type:'button',class:'btn cbi-button-action'},'验证并配对');
 const off=E('button',{type:'button',class:'btn'},'解除配对');

 function update(){return status().then(s=>{label.textContent=s.ok===false?'无法读取配对状态':s.enabled&&s.configured?'已配置 · '+s.url:'未配对';if(s.enabled&&s.configured&&initial)showSample(initial);off.disabled=!writable||!s.enabled;try{const u=new URL(s.url);host.value=u.hostname;port.value=u.port||18765}catch(e){}}).catch(()=>{label.textContent='无法读取配对状态';off.disabled=true})}
 code.disabled=host.disabled=port.disabled=token.disabled=button.disabled=!writable;
 button.addEventListener('click',async()=>{button.disabled=true;off.disabled=true;try{const value=code.value;code.value='';const secret=token.value;token.value='';const res=await pair(value,host.value,port.value,secret);if(!res.ok)throw Error(res.error||'配对失败');label.textContent='配对成功，正在刷新';location.reload()}catch(e){ui.addNotification(null,E('p',{},e.message),'danger');await update()}finally{button.disabled=!writable}});
 off.addEventListener('click',()=>ui.showModal('解除 PVE 配对',[E('p',{},'仅停止 TGEEK UI 读取宿主机数据，不停止 PVE 服务。'),E('button',{type:'button',class:'btn',click:ui.hideModal},'取消'),' ',E('button',{type:'button',class:'btn cbi-button-action',click:async()=>{ui.hideModal();try{const res=await disable();if(!res.ok)throw Error('解除配对失败');location.reload()}catch(e){ui.addNotification(null,E('p',{},e.message),'danger')}}},'确认')]));
 off.disabled=true;update();
 const section=E('section',{class:'tg-pve-pair'},[E('div',{class:'tg-pve-head'},[E('strong',{},'PVE 宿主采集'),label]),E('details',{},[E('summary',{},environment==='qemu_candidate'?'PVE 配对验证（QEMU/KVM 候选）':'配对设置'),E('p',{},['在 PVE SSH 执行一键安装命令，复制生成的配对码。已有 Exporter 无需重装。仅可信内网使用。 ',E('a',{href:'https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/main/TGEEK-UI-PVE-Install.md',target:'_blank',rel:'noopener noreferrer'},'安装教程')]),E('div',{class:'tg-pve-controls'},[E('label',{},['PVE IP',host]),E('label',{},['端口',port]),E('label',{},['Token',token])]),E('p',{},'或使用完整配对码：'),E('div',{class:'tg-pve-controls'},[code,button,off])])]);
 section.updateSample=showSample;return section;
}
const access=rpc.declare({object:'session',method:'access',params:['scope','object','function'],expect:{access:false}});
return baseclass.extend({load:()=>Promise.all([status().catch(()=>({ok:false})),access('ubus','tgeek-pve-pair','pair').catch(()=>false),access('ubus','tgeek-pve-pair','disable').catch(()=>false)]).then(([env,p,d])=>({env,writable:p===true&&d===true})),render:function(data){const env=data.env||{};if(env.ok===false||!env.environment)return E('p',{},'PVE 环境检测或 RPC 不可用，请检查服务注册。');if(!env.supported)return E('p',{},env.environment==='physical_or_unknown'?'本机运行或环境未知，无需自动配对。':'其他虚拟化环境，暂不支持 PVE 宿主采集。');return pairing(null,env.environment,data.writable===true);}});
