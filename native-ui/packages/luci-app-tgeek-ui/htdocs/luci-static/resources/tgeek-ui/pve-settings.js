'use strict';
'require baseclass';
'require rpc';
'require ui';
const status=rpc.declare({object:'tgeek-pve-pair',method:'status',expect:{'':{}}});
const pair=rpc.declare({object:'tgeek-pve-pair',method:'pair',params:['code','host','port','token'],expect:{'':{}}});
const sample=rpc.declare({object:'tgeek-pve-pair',method:'sample',expect:{'':{}}});
const disable=rpc.declare({object:'tgeek-pve-pair',method:'disable',expect:{'':{}}});
function pairing(initial,environment,writable){
 const label=E('span',{},'正在读取配对状态…');
 const notice=E('div',{'role':'status','aria-live':'polite',style:'margin:8px 0;overflow-wrap:anywhere'});
 function report(message,failed){notice.textContent=message;notice.style.color=failed?'var(--error-color,#b42318)':'inherit';}
 let last=initial&&initial.ok?Date.now():0;
 function showSample(sample){if(sample.state==='connected'||sample.ok){last=sample.at||Date.now();label.textContent='已连接 · '+(sample.host||'PVE')+' · '+new Date(last).toLocaleTimeString()}else if(sample.state!=='disabled'){label.textContent='采集失败'+(last?' · 上次成功 '+new Date(last).toLocaleTimeString():'')}}
 const code=E('input',{type:'password',autocomplete:'off',placeholder:'粘贴 PVE 终端生成的完整配对码','aria-label':'PVE 配对码'});
 const host=E('input',{type:'text',placeholder:'192.168.1.254','aria-label':'PVE IP'});
 const port=E('input',{type:'number',min:1,max:65535,value:18765,'aria-label':'PVE 端口'});
 const token=E('input',{type:'password',autocomplete:'new-password',placeholder:'输入 Token；已保存且地址不变可留空','aria-label':'Token'});
 const button=E('button',{type:'button',class:'btn cbi-button-action'},'验证并配对');
 const off=E('button',{type:'button',class:'btn'},'解除配对');

 function update(prefill=true){return status().then(s=>{label.textContent=s.ok===false?'无法读取配对状态':s.enabled&&s.configured?'已配置 · '+s.url:'未配对';if(s.enabled&&s.configured){if(initial)showSample(initial);else return sample().then(showSample).catch(()=>{}).finally(()=>{off.disabled=!writable||!s.enabled;if(prefill)try{const u=new URL(s.url);host.value=u.hostname;port.value=u.port||18765}catch(e){}});}off.disabled=!writable||!s.enabled;if(prefill)try{const u=new URL(s.url);host.value=u.hostname;port.value=u.port||18765}catch(e){}}).catch(()=>{label.textContent='无法读取配对状态';off.disabled=true})}
 code.disabled=host.disabled=port.disabled=token.disabled=button.disabled=!writable;
 button.addEventListener('click',async()=>{
 if(button.disabled)return;
 const value=code.value.trim(),secret=token.value.trim(),h=host.value.trim(),p=String(port.value).trim();
 if(value&&!/^TGEEK-PVE1\|[0-9.]+\|[0-9]{1,5}\|[A-Za-z0-9_=-]{32,128}$/.test(value)){report('配对码格式不正确',true);return;}
 if(!value&&secret&&!/^[A-Za-z0-9_=-]{32,128}$/.test(secret)){report('Token 需要 32–128 个有效字符',true);return;}
 if(!value&&(!h||!/^\d{1,5}$/.test(p)||Number(p)<1||Number(p)>65535)){report('请填写宿主地址和有效端口',true);return;}
 button.disabled=off.disabled=true;report('正在验证宿主身份并保存…',false);
 try{
 const res=await pair(value,h,p,secret);
 if(!res.ok){report((res.stage?'['+res.stage+'] ':'')+(res.error||'配对失败'),true);await update(false);return;}
 code.value=token.value='';await update();
 report('配对已保存；连接状态见上方。',false);
 }catch(e){report('RPC 调用失败，请检查 LuCI 会话及 rpcd 服务',true);await update(false);}
 finally{button.disabled=!writable;}
 });
 off.addEventListener('click',()=>ui.showModal('解除 PVE 配对',[E('p',{},'仅停止 TGEEK UI 读取宿主机数据，不停止 PVE 服务。'),E('button',{type:'button',class:'btn',click:ui.hideModal},'取消'),' ',E('button',{type:'button',class:'btn cbi-button-action',click:async()=>{ui.hideModal();try{const res=await disable();if(!res.ok)throw Error('解除配对失败');location.reload()}catch(e){report('解除配对失败，请检查 RPC 或配置保存',true)}}},'确认')]));
 off.disabled=true;update();
 const section=E('section',{class:'tg-pve-pair',style:'border:1px solid #d7dfe8;border-radius:8px;padding:16px;margin-top:12px'},[E('div',{class:'tg-pve-head'},[E('strong',{},'PVE 宿主采集'),label]),E('details',{},[E('summary',{},environment==='qemu_candidate'?'PVE 配对验证（QEMU/KVM 候选）':'配对设置'),E('p',{},['在 PVE SSH 执行一键安装命令，复制生成的配对码。已有 Exporter 无需重装。仅可信内网使用。 ',E('a',{href:'https://github.com/yuanyunxing-crypto/tgeek-openwrt-ui/blob/main/TGEEK-UI-PVE-Install.md',target:'_blank',rel:'noopener noreferrer'},'安装教程')]),E('div',{class:'tg-pve-controls',style:'display:flex;flex-wrap:wrap;gap:10px;align-items:end'},[E('label',{},['PVE IP',host]),E('label',{},['端口',port]),E('label',{},['Token',token])]),E('p',{},'或使用完整配对码：'),E('div',{class:'tg-pve-controls'},[code,button,off]),notice])]);
 section.updateSample=showSample;return section;
}
const access=rpc.declare({object:'session',method:'access',params:['scope','object','function'],expect:{access:false}});
return baseclass.extend({load:()=>Promise.all([status().catch(()=>({ok:false})),access('ubus','tgeek-pve-pair','pair').catch(()=>false),access('ubus','tgeek-pve-pair','disable').catch(()=>false)]).then(([env,p,d])=>({env,writable:p===true&&d===true})),render:function(data){const env=data.env||{};if(env.ok===false||!env.environment)return E('p',{},'PVE 环境检测或 RPC 不可用，请检查服务注册。');if(!env.supported)return E('p',{},env.environment==='physical_or_unknown'?'本机运行或环境未知，无需自动配对。':'其他虚拟化环境，暂不支持 PVE 宿主采集。');return pairing(null,env.environment,data.writable===true);}});
