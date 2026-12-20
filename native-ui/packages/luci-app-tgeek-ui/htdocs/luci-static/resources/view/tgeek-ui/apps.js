'use strict';
'require view';
'require fs';
'require ui';
'require tgeek-ui.custom-apps as customApps';

// Discover permitted native menu links; never invent plugin routes.
const menuTree=()=>ui.menu.load();
const aliases={panel:/tgeek.panel/i,login:/tgeek.login/i,nikki:/nikki/i,'device-routing':/device.routing|tgeek.nikki/i,'mosdns-base':/\/mosdns$/i,'mosdns-rules':/tgeek[-_]mosdns[-_]rules/i,'dns-engine':/tgeek[-_]dns/i,ddns:/tgeekddns|tgeek.ddns/i,'firewall-fix':/firewall.fix/i,'wan-guard':/wan.guard/i,oaf:/appfilter|(?:^|\/)oaf(?:\/|$)/i,docker:/dockerman|docker/i,aria2:/aria2/i,samba:/samba/i,transmission:/transmission/i,sqm:/sqm/i,frpc:/(?:^|\/)frpc(?:\/|$)/i,terminal:/ttyd/i,diskman:/diskman/i};
function links(tree){const out=[];function walk(node,path){if(!node||typeof node!=='object')return;if(path.length>=3&&path[0]==='admin'&&node.action&&['view','template','form','cbi'].includes(node.action.type))out.push({path:path.join('/'),title:node.title||path[path.length-1]});Object.entries(node.children||{}).forEach(([k,v])=>walk(v,path.concat(k)))}walk(tree,[]);return out}
const sourceDocs={
 'firewall-fix':'https://github.com/yuanyunxing-crypto/TGEEK-Firewall-Fix/releases',
 'mosdns-rules':'https://github.com/yuanyunxing-crypto/tgeek-mosdns-rules/blob/main/docs/INSTALL.md',
 'dns-engine':'https://github.com/yuanyunxing-crypto/tgeek-dns-engine/tree/release/v2.1.0-preview.3',
 'mosdns-base':'https://github.com/sbwml/luci-app-mosdns#how-to-install-prebuilt-packages',
 nikki:'https://github.com/nikkinikki-org/OpenWrt-nikki#install--update',
 'device-routing':'https://github.com/yuanyunxing-crypto/tgeek-nikki-device-routing#安装',
 oaf:'https://github.com/destan19/OpenAppFilter/releases',
 ddns:'https://github.com/yuanyunxing-crypto/tgeek-ddns-openwrt/blob/main/TGEEK-DDNS-0.3.2-r4-Install.md',
 diskman:'https://github.com/yuanyunxing-crypto/luci-app-diskman#公钥是否必需',
 login:'https://github.com/yuanyunxing-crypto/luci-app-tgeek-login/releases/tag/V1.2.9',
 'wan-guard':'https://github.com/yuanyunxing-crypto/TGEEK-WAN-Guard-V1.2.1/releases/tag/v1.3.0'
};
const cmd='/usr/libexec/tgeek-ui-apps';
const zh=(document.documentElement.lang||'').toLowerCase().startsWith('zh');
const tr=(a,b)=>zh?a:b;
const names={frpc:tr('FRPC 内网穿透','FRPC Remote Access'),diskman:tr('磁盘管理 DiskMan','DiskMan'),'device-routing':tr('Nikki 设备分流','Nikki Device Routing'),'mosdns-base':tr('MosDNS（原版）','MosDNS (base)'),terminal:tr('终端 TTYD','Terminal TTYD')};
const groups=[
 [tr('TGEEK 套件','TGEEK Suite'),['login','ddns']],
 [tr('网络与安全','Network & Security'),['nikki','device-routing','mosdns-base','mosdns-rules','dns-engine','firewall-fix','wan-guard','oaf','sqm','frpc']],
 [tr('存储与下载','Storage & Downloads'),['samba','aria2','transmission']],
 [tr('系统工具','System Tools'),['docker','diskman','terminal']]
];
const states={ready:tr('可选','Available'),installed:tr('已安装','Installed'),unsupported:tr('不兼容','Unsupported'),partial:tr('部分已安装，请用原生软件包管理','Partial: use native manager'),requires:tr('缺少前置应用','Prerequisite missing')};
function call(args){return fs.exec_direct(cmd,args,'text',false,true)}
function parse(data){
 const result={device:[],apps:[]};
 String(data).split('\n').forEach(line=>{
  const p=line.split('|');
  if(p[0]==='device')result.device=p.slice(1);
  if(p[0]==='report'){const a=result.apps.find(x=>x.id===p[1]);if(a)a.report=p[2]}
  if(p[0]==='update'){const a=result.apps.find(x=>x.id===p[1]);if(a)a.update={token:p[2],details:p[3]}}
  if(p[0]==='app')result.apps.push({id:p[1],mode:p[2],state:p[3],version:p[4],label:names[p[1]]||p[5]});
 });
 if(!result.device.length)throw new Error(String(data).trim()||tr('设备检测失败','Device detection failed'));
 return result;
}
return view.extend({
 load:function(){return Promise.all([call(['status']).then(parse),menuTree().catch(()=>({}))]).then(([d,m])=>{d.links=links(m);return d})},
 render:function(data){
  const writable=L.hasViewPermission(),checked=new Set(),controls=[];
  const search=E('input',{type:'search',placeholder:tr('搜索应用','Search applications'),'aria-label':tr('搜索应用','Search applications')});
  const openApp=a=>{const pattern=aliases[a.id];return pattern&&(data.links||[]).find(m=>pattern.test(m.path)&&!(a.id==='nikki'&&aliases['device-routing'].test(m.path)))};
  function actions(a){
   const target=openApp(a),href=sourceDocs[a.id],items=[];
   if(target&&a.state==='installed')items.push(E('a',{class:'btn tgeek-app-open',href:L.url(...target.path.split('/'))},tr('打开','Open')));
   if(writable)items.push(E('button',{type:'button',class:'btn',click:()=>submit(['check',a.id])},tr('检查更新','Check updates')));
   if(writable&&a.update)items.push(E('button',{type:'button',class:'btn cbi-button-action',click:()=>confirmUpdate(a)},tr('更新','Update')),E('div',{style:'font-size:12px;overflow-wrap:anywhere'},a.update.details));
   if(href)items.push(E('a',{class:'tgeek-app-guide',href,target:'_blank',rel:'noopener noreferrer'},tr('教程','Guide')));
   return items.length?items:[E('span',{},'—')];
  }
  let busy=false,timer=null,disposed=false,custom=null;
  const statusNode=E('p',{'role':'status','aria-live':'polite'},'');
  const log=E('pre',{'style':'max-height:22em;overflow:auto;white-space:pre-wrap','hidden':true},'');
  const all=E('input',{type:'checkbox','aria-label':tr('全选','Select all')});
  const lang=E('input',{type:'checkbox','checked':true});
  const count=E('span',{},'');
  const install=E('button',{type:'button','class':'btn cbi-button-action'},tr('安装所选 / 下载暂存','Install / stage selected'));
  const proxy=E('input',{type:'checkbox'});
  const startArgs=()=>proxy.checked?['start','proxy']:['start'];
  const versions=a=>[E('div',{},a.version||'—'),E('div',{style:a.report?.startsWith('检查失败')?'color:#d44':'opacity:.85'},a.report||'尚未检查')];
  const refresh=E('button',{type:'button','class':'btn'},tr('刷新状态','Refresh status'));
  function submit(args){
   if(busy||!writable)return;
   busy=true;sync();statusNode.textContent='正在提交…';
   call([...startArgs(),...args]).then(v=>{if(!String(v).startsWith('started|'))throw Error(String(v));return refreshJob()}).catch(e=>{busy=false;sync();statusNode.textContent=e.message});
  }
  function confirmUpdate(a){
   if(busy||!writable)return;
   ui.showModal('更新 '+a.label,[...(a.id==='mosdns-rules'?[E('p',{},'从规则仓库下载正式版，核对发布者 SHA256 并补齐依赖。')]:[]),E('p',{},a.update.details),E('p',{},'仅更新该应用及必要依赖。将备份系统配置，服务可能短暂中断。第三方固定包校验 SHA256，未签名 APK 仅本次允许安装。'+(a.id==='dns-engine'?'预览版不会自动接管 DNS，生产接管中禁止更新。':'')),E('button',{class:'btn',click:ui.hideModal},'取消'),E('button',{class:'btn cbi-button-action',click:()=>{ui.hideModal();submit(['update',a.id,a.update.token])}},'确认更新')]);
  }
  const check=E('button',{type:'button',class:'btn',title:'刷新软件源并检查内置应用，结果有效 30 分钟',click:()=>submit(['check','all'])},tr('检查更新','Check updates'));
  function eligible(a){return writable&&(a.state==='ready'||(a.id==='device-routing'&&a.state==='requires'&&data.apps.some(x=>x.id==='nikki'&&(x.state==='ready'||x.state==='installed'))))}
  function sync(){
   const enabled=controls.filter(c=>eligible(c.app)&&!['dns-engine','mosdns-rules'].includes(c.app.id)&&c.app.mode!=='stage'&&c.app.mode!=='script');
   controls.forEach(c=>{c.box.disabled=busy||!eligible(c.app);c.box.checked=checked.has(c.app.id)&&eligible(c.app);if(!eligible(c.app))checked.delete(c.app.id)});
   all.disabled=busy||!enabled.length;all.checked=enabled.length>0&&enabled.every(c=>checked.has(c.app.id));all.indeterminate=!all.checked&&checked.size>0;
   proxy.disabled=busy||!writable;
   controls.forEach(c=>c.action.querySelectorAll('button').forEach(b=>b.disabled=busy||!writable));
   check.disabled=busy||!writable;
   install.disabled=busy||!writable||checked.size===0;lang.disabled=busy||!writable;
   count.textContent=tr('已选 ','Selected: ')+checked.size;if(custom)custom.sync();
  }
  function updateApps(){
   return Promise.all([call(['status']).then(parse),menuTree().catch(()=>({}))]).then(([d,m])=>{data.links=links(m);data.apps=d.apps;
    controls.forEach(c=>{const a=d.apps.find(x=>x.id===c.app.id);if(a){c.app=a;c.state.textContent=states[a.state]||a.state;c.version.replaceChildren(...versions(a));c.mode.textContent=a.mode==='stage'?tr('仅暂存','Stage only'):a.mode==='official'?tr('官方源','Official feed'):a.mode==='feed'?tr('官方订阅','Upstream feed'):tr('直接安装','Direct install');c.action.replaceChildren(...actions(a))}});
    sync()
   }).catch(e=>{statusNode.textContent=e.message});
  }
  function refreshJob(){
   if(timer!==null){clearTimeout(timer);timer=null}
   return call(['job']).then(value=>{
    if(disposed)return;
    const lines=String(value).split('\n'),state=lines.shift(),path=lines.shift()||'';
    const previous=busy;busy=state==='running';
    const labels={idle:tr('空闲','Idle'),running:tr('正在处理','Running'),finished:tr('任务完成（请核对安装状态）','Finished (check installed status)'),failed:tr('任务失败，请检查日志','Failed; inspect log'),interrupted:tr('任务中断','Interrupted')};
    statusNode.textContent=(labels[state]||state)+(path?' · '+path:'');
    log.textContent=lines.join('\n');log.hidden=!log.textContent;
    refresh.disabled=false;sync();
    if(busy&&!disposed)timer=setTimeout(refreshJob,2500);
    else if(previous)return Promise.all([updateApps(),custom?.refresh()]);
   }).catch(e=>{if(!disposed){statusNode.textContent=e.message;busy=false;sync();refresh.disabled=false}});
  }
  all.addEventListener('change',()=>{checked.clear();if(all.checked)controls.filter(c=>eligible(c.app)&&!['dns-engine','mosdns-rules'].includes(c.app.id)&&c.app.mode!=='stage'&&c.app.mode!=='script').forEach(c=>checked.add(c.app.id));sync()});
  refresh.addEventListener('click',()=>{refresh.disabled=true;Promise.all([updateApps(),refreshJob(),custom?.refresh()]).finally(()=>{refresh.disabled=false})});
  install.addEventListener('click',()=>{
   if(busy||!writable||!checked.size)return;
   const selection=controls.filter(c=>checked.has(c.app.id)&&eligible(c.app)).map(c=>c.app);
   if(selection.some(a=>a.id==='mosdns-rules')&&selection.length!==1){ui.addNotification(null,E('p',{},'请单独选择 TGEEK MosDNS Rules。'),'warning');return}
   if(selection.some(a=>a.id==='dns-engine')&&selection.length!==1){ui.addNotification(null,E('p',{},'请单独选择 DNS Engine 预览版。'),'warning');return}
   if(selection.some(a=>a.mode==='script')&&selection.length!==1){ui.addNotification(null,E('p',{},'防火墙修复需要单独选择，在 LAN 维护窗口安装。'),'warning');return}
   ui.showModal(tr('确认安装任务','Confirm application task'),[
    E('p',{},tr('使用当前 OpenWrt 原生软件源及软件包管理器，下载文件在 /tmp。应用自身安装脚本可能启动服务。网络补丁和未验证组合包仅校验暂存，不自动执行。选择 Nikki 会添加其官方专用订阅源及中文包。第三方本地 APK 默认单次免签名安装，仍校验固定 SHA256；官方源保持原生验证。','Uses native package management and /tmp. Package hooks may start services. Network patches and unverified bundles are staged, not executed. Third-party APKs use a per-command signature exception after pinned SHA256 verification; official feeds retain native verification.')),
    ...(selection.some(a=>a.mode==='script')?[E('p',{},'防火墙修复将执行原版预检、备份、安装和验证；可能重启 Docker 或重载防火墙，短暂影响网络，运行中容器不自动停止。请在 LAN 本地维护窗口确认。')]:[]),
    E('ul',{},selection.map(a=>E('li',{},a.label+(a.id==='mosdns-rules'?' · GitHub 最新正式版，校验发布清单并补齐依赖，不自动应用规则':'')+(a.id==='dns-engine'?' · 预览版，备份配置，不自动接管 DNS':'')+(a.mode==='stage'?tr(' · 仅暂存',' · Stage only'):tr(' · 安装',' · Install'))))),
    E('div',{'class':'right'},[
     E('button',{type:'button','class':'btn','click':ui.hideModal},tr('取消','Cancel')),' ',
     E('button',{type:'button','class':'btn cbi-button-action','click':()=>{
      ui.hideModal();busy=true;sync();statusNode.textContent=tr('提交任务…','Submitting…');
      call([...startArgs(),lang.checked?'zh-cn':'no-i18n'].concat(selection.map(a=>a.id))).then(v=>{
       if(!String(v).startsWith('started|'))throw new Error(String(v));
       checked.clear();return refreshJob()
      }).catch(e=>{busy=false;sync();statusNode.textContent=e.message;refreshJob()})
     }},tr('确认','Confirm'))
    ])
   ])
  });
  const sections=groups.map(([title,ids])=>{
   const rows=ids.map(id=>{
    const app=data.apps.find(a=>a.id===id);if(!app)return null;
    const box=E('input',{type:'checkbox','aria-label':app.label});
    const state=E('span',{},states[app.state]||app.state);
    const version=E('div',{},versions(app));
    const mode=E('span',{},app.mode==='stage'?tr('仅暂存','Stage only'):app.mode==='official'?tr('官方源','Official feed'):app.mode==='feed'?tr('官方订阅','Upstream feed'):tr('直接安装','Direct install'));
    const action=actions(app);
    const actionCell=E('div',{'class':'td'},action);const control={app,box,state,version,mode,action:actionCell};controls.push(control);
    box.addEventListener('change',()=>{if(box.checked){checked.add(id);if(id==='device-routing'&&app.state==='requires')checked.add('nikki')}else{checked.delete(id);if(id==='nikki'&&controls.some(c=>c.app.id==='device-routing'&&c.app.state==='requires'))checked.delete('device-routing')}sync()});
    control.row=E('div',{'class':'tr'},[E('div',{'class':'td','style':'width:36px'},box),E('div',{'class':'td'},app.label),E('div',{'class':'td','data-label':tr('方式','Method')},mode),E('div',{'class':'td','data-label':tr('状态','Status')},state),E('div',{'class':'td','data-label':tr('已安装版本 / 可用版本','Installed / available'),'style':'overflow-wrap:anywhere'},version),actionCell]);return control.row;
   }).filter(Boolean);
   return E('section',{'class':'cbi-section'},[E('h3',{},title),E('div',{'class':'table tgeek-app-table'},[E('div',{'class':'tr table-titles'},['',tr('应用','Application'),tr('方式','Method'),tr('状态','Status'),tr('已安装版本 / 可用版本','Installed / available'),tr('管理','Manage')].map(x=>E('div',{'class':'th'},x)))].concat(rows))]);
  });
  search.addEventListener('input',()=>{const q=search.value.trim().toLowerCase();controls.forEach(c=>{c.row.style.display=(c.app.label+' '+c.app.id).toLowerCase().includes(q)?'':'none'})});
  const top=E('div',{'class':'tgeek-app-controls','style':'display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:12px 0'},[search,
   E('label',{},[all,' ',tr('全选可直接安装项目','Select directly installable')]),E('label',{},[lang,' ',tr('中文语言包（可用时）','Chinese translations when available')]),count,install,check,refresh,
   E('label',{},[proxy,' GitHub Release 直连失败后使用 gh-proxy.com（仅本页）']),
   E('a',{'class':'btn','href':L.url('admin/system/package-manager')},tr('原生软件包管理','Native package manager'))
  ]);
  window.addEventListener('pagehide',()=>{disposed=true;custom?.dispose();if(timer!==null)clearTimeout(timer)},{once:true});
  custom=customApps.render(writable,()=>{busy=true;sync();return refreshJob()},()=>busy);
  const nativeSection=E('div',{},[top,E('div',{class:'tgeek-app-scroll'},sections)]);
  const tabs=E('div',{style:'display:flex;gap:8px;flex-wrap:wrap;margin:10px 0'});
  const pages=[nativeSection,custom.apps,custom.sources];
  const buttons=['内置应用','自定义应用','软件源管理'].map((name,i)=>E('button',{type:'button',class:'btn',click:()=>show(i)},name));
  function show(i){pages.forEach((p,j)=>p.hidden=i!==j);buttons.forEach((b,j)=>{b.classList.toggle('cbi-button-action',i===j);b.setAttribute('aria-pressed',String(i===j))});}
  tabs.append(...buttons);show(0);
  sync();refreshJob().then(()=>{if(writable&&!busy&&!disposed)submit(['check','all'])});
  return E('div',{class:'tgeek-app-center'},[E('style',{},".tgeek-app-center .tgeek-app-scroll{overflow-x:auto;max-width:100%}.tgeek-app-center .tgeek-app-scroll>.cbi-section{min-width:800px}.tgeek-app-center .tgeek-app-table{display:block;width:100%;overflow:visible}\n.tgeek-app-center .tgeek-app-table>.tr{display:grid;grid-template-columns:36px minmax(150px,23fr) minmax(94px,13fr) minmax(112px,14fr) minmax(200px,40fr) minmax(112px,10fr);min-width:800px;align-items:center}\n.tgeek-app-center .tgeek-app-table>.tr>.td,.tgeek-app-center .tgeek-app-table>.tr>.th{display:block;box-sizing:border-box;min-width:0;width:auto!important;overflow-wrap:anywhere;padding:9px 8px;text-align:left}\n.tgeek-app-center .tgeek-app-table>.tr>div:last-child{text-align:left}.tgeek-app-center .tgeek-app-guide{display:inline-block;margin:0 0 0 6px;white-space:nowrap;font-size:12px}\n.tgeek-app-center .tgeek-app-table>.tr>div:first-child{padding-left:8px}\n.tgeek-app-center .tgeek-app-table>.tr.table-titles{background:var(--background-color-medium,#f5f7fa)}\n"),E('h2',{},tr('软件下载','Software downloads')),E('p',{},['OpenWrt'].concat(data.device).join(' · ')),E('p',{},tr('硬件监控和拓扑已内嵌。安装路径保持原版，第三方安装文件只存放于 /tmp/tgeek-apps。','Native installation paths; third-party downloads are temporary under /tmp/tgeek-apps.')),tabs,nativeSection,custom.root,statusNode,log]);
 },
 handleSave:null,handleSaveApply:null,handleReset:null
});
