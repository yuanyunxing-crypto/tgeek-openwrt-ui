'use strict';
'require baseclass';
'require rpc';
'require ui';

const status=rpc.declare({object:'tgeek.wireless',method:'status',reject:true});
const save=rpc.declare({object:'tgeek.wireless',method:'save',params:['address','kind','vendor','username','password','community','key_name','port','https','enabled','target_id','controller_id','site_id','mesh_credentials'],reject:true});
const remove=rpc.declare({object:'tgeek.wireless',method:'remove',params:['id'],reject:true});
const text=v=>typeof v==='string'?v.slice(0,160):'';
function readTargets(result){
 if(result?.error)throw Error(text(result.error));
 if(!Array.isArray(result?.targets))throw Error('未收到无线接入列表，请重新登录 LuCI 后重试');
 return result.targets;
}
let opening=false;
return baseclass.extend({
 async open(snapshot,refresh){
  if(opening)return;opening=true;
  try{
   const targets=readTargets(await status());
   const address=E('input',{class:'cbi-input-text',placeholder:'主 Mesh / AC 的管理 IP',autocomplete:'off'});
   const catalog={
    auto:{label:'自动识别',types:[['home','家用路由 / Mesh',[['http','本机 API','auto']]],['enterprise','商用 AC / AP',[['snmp','只读 SNMP','auto'],['ssh','只读 SSH','auto']]]]},
    asus:{label:'华硕 ASUS',types:[['home','家用路由 / AiMesh',[['http','本机 API','asus']]]]},
    linksys:{label:'领势 Linksys',types:[['home','家用 Mesh AP',[['http','本机 API','linksys']]]]},
    xiaomi:{label:'小米 MiWiFi',types:[['home','家用路由 / Mesh',[['http','本机 API','xiaomi']]]]},
    h3c:{label:'H3C 新华三',types:[['home','家用 Magic / NX54 Mesh AP',[['http','EasyMesh 只读采集','h3c-magic']]],['enterprise','商用 AC / AP',[['snmp','只读 SNMP','h3c'],['ssh','只读 SSH','h3c']]],['switch','管理型交换机（使用交换机配置）',[]]]},
    ruijie:{label:'锐捷 Ruijie',types:[['enterprise','商用 AC / AP',[['ssh','只读 SSH','ruijie']]],['switch','管理型交换机（使用交换机配置）',[]]]},
    omada:{label:'TP-Link Omada',types:[['enterprise','Omada 控制器 / AP',[['omada','Open API','omada']]],['switch','管理型交换机（使用交换机配置）',[]]]}
   };
   const brand=E('select',{class:'cbi-input-select'},Object.keys(catalog).map(k=>E('option',{value:k},catalog[k].label)));
   const deviceType=E('select',{class:'cbi-input-select'});
   const kind=E('select',{class:'cbi-input-select'});
   const vendor={value:'auto'};
   const options=(el,rows)=>el.replaceChildren(...rows.map(r=>E('option',{value:r[0]},r[1])));
   const selectedType=()=>catalog[brand.value]?.types.find(t=>t[0]===deviceType.value);
   function selectProtocol(preferred){
    const methods=selectedType()?.[2]||[];
    options(kind,methods);if(methods.some(m=>m[0]===preferred))kind.value=preferred;else kind.value=methods[0]?.[0]||'';
    vendor.value=methods.find(m=>m[0]===kind.value)?.[2]||'';
   }
   function selectBrand(preferredType,preferredKind){
    const types=catalog[brand.value]?.types||[];
    options(deviceType,types);if(types.some(t=>t[0]===preferredType))deviceType.value=preferredType;else deviceType.value=types[0]?.[0]||'';
    selectProtocol(preferredKind);
   }
   function defaultPort(){port.value=kind.value==='omada'?'8043':kind.value==='snmp'?'161':kind.value==='ssh'?'22':https.checked?'443':'80';}
   const port=E('input',{class:'cbi-input-text',type:'number',value:'80',min:'1',max:'65535'});
   const https=E('input',{type:'checkbox'});
   const meshCredentials=E('input',{type:'checkbox',checked:true});
   const user=E('input',{class:'cbi-input-text',value:'admin',autocomplete:'off'});
   const password=E('input',{class:'cbi-input-text',type:'password',placeholder:'首次填写；修改时留空保留',autocomplete:'new-password'});
   const community=E('input',{class:'cbi-input-text',type:'password',placeholder:'交换机 / AC 上已有的只读团体名',autocomplete:'new-password'});
   const key=E('input',{class:'cbi-input-text',placeholder:'TGEEK keys 目录内的私钥文件名',autocomplete:'off'});
   const controller=E('input',{class:'cbi-input-text',maxlength:'64',autocomplete:'off'});
   const site=E('input',{class:'cbi-input-text',maxlength:'64',autocomplete:'off'});
   const note=E('p',{}),feedback=E('p',{'role':'status'}),list=E('div',{});
   const row=(label,input)=>E('label',{style:'display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:9px 0'},[E('span',{style:'min-width:110px'},label),input]);
   const hr=row('使用 HTTPS',https),ur=row('登录账号',user),pr=row('登录密码',password),cr=row('只读团体名',community),kr=row('SSH 私钥文件',key);
   const controllerRow=row('Omada ID',controller),siteRow=row('Site ID',site);
   const meshCredentialsRow=row('Mesh 子节点认证',E('span',{},[meshCredentials,'复用主 Mesh 账号，只对控制器返回的私有管理 IP 发只读查询']));
   function magicLoginURL(ip,port){
    const a=ip.split('.');
    if(a.length!==4||!a.every(v=>/^(0|[1-9]\d{0,2})$/.test(v)&&Number(v)<=255))return '';
    const [x,y]=a.map(Number);
    if(!(x===10||x===172&&y>=16&&y<=31||x===192&&y===168))return '';
    if(!/^[1-9]\d{0,4}$/.test(port)||Number(port)>65535)return '';
    return 'https://'+ip+(port==='443'?'':':'+port)+'/router_password_mobile.asp';
   }
   const magicLogin=E('button',{type:'button',class:'cbi-button',hidden:true,click:()=>{
    if(vendor.value!=='h3c-magic'||deviceType.value!=='home')return;
    const url=magicLoginURL(address.value.trim(),https.checked?port.value:'443');
    if(!url){feedback.textContent='请检查局域网 IPv4 地址和 HTTPS 管理端口。';return;}
    window.open(url,'_blank','noopener,noreferrer');
   }},'打开 H3C 原厂登录页');
   const controls=[hr,ur,pr,cr,kr,controllerRow,siteRow,meshCredentialsRow];
   const mode=()=>{
    for(const r of controls)r.style.display='none';
    const omada=kind.value==='omada',magic=vendor.value==='h3c-magic',isSwitch=deviceType.value==='switch';
    ur.children[0].textContent=omada?'Client ID':'登录账号';pr.children[0].textContent=omada?'Client Secret':'登录密码';
    for(const r of isSwitch?[]:magic?[hr]:omada?[ur,pr,controllerRow,siteRow]:kind.value==='http'?[hr,ur,pr,...(['auto','linksys'].includes(vendor.value)?[meshCredentialsRow]:[])]:kind.value==='snmp'?[cr]:[ur,kr])r.style.display='flex';
    submit.disabled=isSwitch||!vendor.value;
    magicLogin.hidden=!magic||isSwitch;
    note.textContent=isSwitch?'管理型交换机请在拓扑的交换机配置中添加；无线接入设置不会保存交换机。':magic?'填写 Mesh 主节点地址。OpenWrt 获得访问权限后，自动读取子节点和无线终端。浏览器登录不会同步会话给 OpenWrt。原厂登录按钮仅使用 HTTPS，未勾选时使用 443。':omada?'使用仅有目标站点查看权限的 Omada Client，HTTPS 证书需受信任。':kind.value==='ssh'?'使用已配置的只读 SSH 密钥与主机密钥，仅查询无线客户端。':kind.value==='snmp'?'只读 H3C 无线关联 MAC，不修改设备配置。':'读取主 Mesh 当前客户端表。';
   };
   brand.addEventListener('change',()=>{selectBrand();defaultPort();mode();});
   deviceType.addEventListener('change',()=>{selectProtocol();defaultPort();mode();});
   kind.addEventListener('change',()=>{vendor.value=selectedType()?.[2].find(m=>m[0]===kind.value)?.[2]||'';defaultPort();mode();});
   https.addEventListener('change',()=>{if(kind.value==='http'&&['80','443'].includes(port.value))port.value=https.checked?'443':'80';});
   const form=E('div',{});
   let busy=false,editing=null;
   const showEditor=(target=null)=>{
    if(busy)return;
    editing=target;
    address.value=text(target?.address);
    const savedVendor=text(target?.vendor)||'auto',savedKind=text(target?.kind)||'http';
    brand.value=savedVendor==='h3c-magic'?'h3c':catalog[savedVendor]?savedVendor:'auto';
    selectBrand(savedKind==='http'?'home':'enterprise',savedKind);
    port.value=String(target?.port|| (savedKind==='snmp'?161:savedKind==='ssh'?22:savedKind==='omada'?8043:80));meshCredentials.checked=target?.mesh_credentials!==false;
    user.value=text(target?.username)||(kind.value==='omada'?'':'admin');controller.value=text(target?.controller_id);site.value=text(target?.site_id);key.value=text(target?.key_name);
    https.checked=!!target?.https;password.value='';community.value='';
    submit.textContent=target?'保存修改':'保存接入';
    feedback.textContent='';mode();form.hidden=false;
   };
   const mutate=async (button,request,confirm,message)=>{
    if(busy)return;
    busy=true;button.disabled=true;feedback.textContent='正在更新无线接入设置…';
    try{
     const rows=readTargets(await request());
     if(!confirm(rows))throw Error('无线接入列表未确认这项修改');
     editing=null;form.hidden=true;password.value='';community.value='';key.value='';
     renderTargets(rows);feedback.textContent=message;
     try{await refresh?.();}
     catch(e){feedback.textContent=message+' 拓扑刷新失败，可在面板重新刷新。';}
    }catch(e){feedback.textContent=text(e.message)||'更新失败';}
    finally{busy=false;button.disabled=false;}
   };
   const submit=E('button',{type:'button',class:'cbi-button cbi-button-positive',click:()=>{
    if(deviceType.value==='switch'||!vendor.value)return;
    const ip=address.value.trim(),method=kind.value,managementPort=Number(port.value),magic=vendor.value==='h3c-magic';
    return mutate(submit,
     ()=>save(ip,method,vendor.value,magic?'':user.value,magic?'':password.value,magic?'':community.value,magic?'':key.value,managementPort,method==='omada'||(method==='http'&&!!https.checked),editing?.enabled!==false,editing?.id||'',controller.value.trim(),site.value.trim(),!magic&&!!meshCredentials.checked),
     rows=>rows.some(t=>t.address===ip&&t.kind===method&&t.vendor===vendor.value&&t.port===managementPort&&(method!=='omada'||t.site_id===site.value.trim())),'已保存接入设置。');
   }},'保存接入');
   const labels={http:'本机 API',snmp:'只读 SNMP',ssh:'只读 SSH',omada:'Omada Open API'};
   function renderTargets(rows){
    const items=rows.map(t=>{
     const edit=E('button',{type:'button',class:'cbi-button',click:()=>showEditor(t)},'编辑');
     const discard=E('button',{type:'button',class:'cbi-button cbi-button-negative',click:()=>
      mutate(discard,()=>remove(t.id),updated=>!updated.some(row=>row.id===t.id),'已移除接入设置。')},'移除');
     edit.disabled=discard.disabled=!t.id;
     return E('div',{style:'display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0'},[
      E('span',{},(text(t.address)||'地址缺失')+' · '+(t.invalid?'旧配置需要修正':(t.vendor==='h3c-magic'?'H3C Magic · 家用 Mesh · EasyMesh 只读采集':(catalog[t.vendor]?.label||text(t.vendor)||'自动识别')+' · '+(labels[t.kind]||'方式未知'))+' · 端口 '+t.port+(t.kind==='omada'?' · 站点 '+text(t.site_id):'')+(t.enabled===false?' · 已停用':''))),
      edit,discard
     ]);
    });
    list.replaceChildren(...(items.length?items:[E('p',{},'暂无已保存连接')]));
   }
   form.replaceChildren(row('品牌',brand),row('设备类型',deviceType),row('读取方式',kind),row('管理地址',address),row('管理端口',port),...controls,note,magicLogin,
    E('div',{},[submit,E('button',{type:'button',class:'cbi-button',click:()=>{if(!busy){editing=null;password.value='';community.value='';key.value='';form.hidden=true;}}},'取消编辑')]));
   form.hidden=true;
   const diagnostics=Array.isArray(snapshot?.wireless?.targets)?snapshot.wireless.targets:[];
   const body=[E('h4',{},'已保存连接'),list,
    E('button',{type:'button',class:'cbi-button',click:()=>showEditor()},'添加连接'),form,feedback,
    ...diagnostics.map(d=>E('small',{style:'display:block;margin:5px 0'},text(d.address)+' · '+text(d.reason))),
    E('div',{class:'right'},[E('button',{type:'button',class:'cbi-button',click:()=>ui.hideModal()},'关闭')])];
   renderTargets(targets);ui.showModal('无线终端识别',body);
  }catch(e){ui.showModal('无线终端识别',[E('p',{},'无线接入设置不可用，请确认有管理本插件设置的权限；安装后需重新登录并加载插件接口。'+text(e.message)),E('button',{class:'cbi-button',click:()=>ui.hideModal()},'关闭')]);}
  finally{opening=false;}
 }
});

