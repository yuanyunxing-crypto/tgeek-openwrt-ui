'use strict';
'require baseclass';
'require rpc';
'require ui';

const call=(method,params=[])=>rpc.declare({object:'tgeek-ui-custom',method,params,reject:true});
const status=call('status'),saveApp=call('save_app',['entry']),removeApp=call('remove_app',['id']);
const saveSource=call('save_source',['entry']),removeSource=call('remove_source',['id']);
const discover=call('discover',['source','strategy','tag']),start=call('start',['id','action']);
const feedApply=call('feed_apply',['id','action']),keyPreview=call('key_preview',['url']),preflight=call('preflight',['id']);
const kinds={native_feed:'原生 IPK / APK 软件源',github:'GitHub Release',source:'GitHub 源码仓库',direct:'HTTPS 下载目录',feed:'第三方软件源（登记）'};
const modes={package:'IPK / APK 安装',stage:'仅下载暂存',native:'已配置原生源安装'};
function check(r){if(!r||r.ok!==true)throw Error(r?.error||'操作失败');return r}
function select(options,value){const e=E('select',{},Object.entries(options).map(([k,v])=>E('option',{value:k},v)));e.value=value;return e}
function input(value='',placeholder=''){return E('input',{type:'text',value,placeholder,autocomplete:'off'})}
function label(name,node){return E('label',{class:'tg-custom-field'},[E('span',{},name),node])}
function btn(title,fn,disabled=false){const b=E('button',{type:'button',class:'btn',click:fn},title);b.disabled=disabled;return b}
function slug(s){return s.toLowerCase().replace(/[^a-z0-9-]+/g,'-').replace(/^-+|-+$/g,'').slice(0,48)}
return baseclass.extend({
 render:function(writable,onJob,isBusy){
  let data={apps:[],sources:[],device:{}},loading=false,disposed=false;
  const apps=E('section',{class:'cbi-section'}),sources=E('section',{class:'cbi-section'});
  const msg=E('p',{role:'status','aria-live':'polite'});
  const appList=E('div'),sourceList=E('div');
  const error=e=>{msg.textContent=e.message||String(e)};
  function refresh(){
   if(disposed||loading)return Promise.resolve();
   loading=true;return status().then(check).then(v=>{const retired=url=>/^https:\/\/github\.com\/yuanyunxing-crypto\/tgeek-mosdns(?:\.git)?(?:\/|$)/i.test(url||'');
    const old=new Set(v.sources.filter(s=>retired(s.url)).map(s=>s.id));
    data={...v,apps:v.apps.filter(a=>!(a.kind==='stage'&&a.label==='TGEEK MosDNS'&&(!a.source||old.has(a.source)||(a.assets||[]).some(x=>retired(x.url)))))};
    draw();msg.textContent=''}).catch(error).finally(()=>loading=false)
  }
  function canWrite(){return writable&&!isBusy()}
  function confirm(title,body,action){
   ui.showModal(title,[E('p',{},body),E('div',{class:'right'},[btn('取消',()=>ui.hideModal()),' ',btn('确认',()=>{ui.hideModal();if(!canWrite())return;Promise.resolve().then(action).catch(error)})])])
  }
  function submit(fn){return Promise.resolve().then(fn).then(check).then(()=>{ui.hideModal();return refresh()}).catch(e=>ui.addNotification(null,E('p',{},e.message),'danger'))}
  function sourceForm(row={},usePreset=false){
   if(!canWrite())return;
   const id=input(row.id||'','例如 passwall'),name=input(row.label||'','来源名称');if(row.id)id.readOnly=true;
   const kind=select(kinds,row.kind||'native_feed'),url=input(row.url||'','项目主页或 HTTPS 地址');
   const branch=select({'24.10':'OpenWrt 24.10 · IPK','25.12':'OpenWrt 25.12 · APK'},row.branch||data.device.branch||'24.10');
   const arch=input(row.arch||data.device.arch||'x86_64'),keyUrl=input(row.key_url||'','HTTPS 签名公钥地址'),sha=input(row.key_sha||'','核对发布者公钥 SHA256');
   const feeds=E('textarea',{rows:4,placeholder:'每行一个软件源 URL，可用 {release} / {arch}'});feeds.value=(row.feeds||[]).join('\n');
   const note=E('p',{role:'status'});
   const preset=()=>{
    const base='https://master.dl.sourceforge.net/project/openwrt-passwall-build';
    kind.value='native_feed';if(!row.id)id.value='passwall-feed';name.value='PassWall 配套软件源';url.value='https://github.com/moetayuko/openwrt-passwall-build';
    branch.value=data.device.branch||'24.10';arch.value=data.device.arch||'x86_64';
    keyUrl.value=base+(branch.value==='25.12'?'/apk.pub':'/ipk.pub');sha.value='';
    feeds.value=['passwall_luci','passwall_packages'].map(x=>base+'/releases/packages-{release}/{arch}/'+x+(branch.value==='25.12'?'/packages.adb':'')).join('\n');toggle();
   };
   const native=E('div',{},[label('适用系统',branch),label('设备架构',arch),label('软件源地址（每行一个）',feeds),label('签名公钥地址',keyUrl),label('公钥 SHA256',sha),
     btn('获取公钥摘要',()=>{note.textContent='正在读取公钥…';keyPreview(keyUrl.value.trim()).then(check).then(v=>{sha.value=v.sha;note.textContent=v.note+'；保存不代表启用。'}).catch(e=>note.textContent=e.message)}),note,
     E('p',{},'请核对公钥及发布者。保存仅登记，点击启用后才加入独立 TGEEK 源文件并更新软件列表；不覆盖官方源。')]);
   function toggle(){native.hidden=kind.value!=='native_feed'}kind.addEventListener('change',toggle);toggle();if(usePreset)preset();
   ui.showModal(row.id?'编辑来源':'添加来源',[...(!row.id?[btn('快速填写 PassWall 配套源',preset)]:[]),label('来源 ID',id),label('显示名称',name),label('来源类型',kind),label('HTTPS 地址 / 项目主页',url),native,
    E('div',{class:'right'},[btn('取消',()=>ui.hideModal()),' ',btn('保存',()=>submit(()=>{const key=id.value.trim()||slug(name.value);if(!row.id&&data.sources.some(x=>x.id===key))throw Error('来源 ID 已存在，请编辑已有记录');return saveSource(JSON.stringify({id:key,label:name.value.trim(),kind:kind.value,url:url.value.trim(),branch:branch.value,arch:arch.value.trim(),feeds:feeds.value.split('\n').map(x=>x.trim()).filter(Boolean),key_url:keyUrl.value.trim(),key_sha:sha.value.trim()}))}))])])
  }
  function passwallQuick(){
   if(!canWrite())return;
   const s=data.sources.find(x=>x.id==='passwall-feed'&&x.kind==='native_feed'&&x.branch===data.device.branch&&x.arch===data.device.arch);
   if(!s){ui.showModal('PassWall 快速添加',[E('p',{},'请先添加 PassWall 配套原生软件源，核对公钥后启用并更新。原 GitHub 来源可继续保留。'),btn('配置配套源',()=>sourceForm({},true)),btn('取消',()=>ui.hideModal())]);return}
   if(!s.active){ui.showModal('PassWall 配套源尚未启用',[E('p',{},'请先在软件源管理点击启用并更新，再返回快速添加。'),btn('关闭',()=>ui.hideModal())]);return}
   const existing=data.apps.find(x=>x.id==='passwall');
   if(existing){appForm(existing);return}
   appForm({label:'PassWall',source:s.id,kind:'native',branch:s.branch,arch:s.arch,packages:['luci-app-passwall','luci-i18n-passwall-zh-cn'],dependencies:[s.id]},'passwall');
  }
  function appForm(row={},suggestedId=''){
   if(!canWrite())return;
   const id=input(row.id||suggestedId,'例如 my-mosdns'),name=input(row.label||'','应用名称');if(row.id)id.readOnly=true;
   const source=select({'':'不绑定来源',...Object.fromEntries(data.sources.map(s=>[s.id,s.label]))},row.source||'');
   const kind=select(modes,row.kind||'native'),branch=select({'24.10':'OpenWrt 24.10 · IPK','25.12':'OpenWrt 25.12 · APK','any':'不限（仅暂存 / 原生源）'},row.branch||data.device.branch||'24.10');
   const arch=input(row.arch||data.device.arch||'all','all 或设备架构'),kernel=input(row.kernel||'','kmod 必须精确匹配');
   const packages=input((row.packages||[]).join(', '),'luci-app-example, example');
   const version=input(row.version||'','例如 v1.2.0'),strategy=select({latest:'最新正式版',fixed:'指定版本',preview:'包含预发布'},row.strategy||'latest');
   const assetText=E('textarea',{rows:5,placeholder:'https://.../file.ipk | SHA256（每行一个）'});assetText.value=(row.assets||[]).map(a=>a.url+' | '+(a.sha||'')).join('\n');
   const depChecks=data.sources.filter(s=>s.kind==='native_feed').map(s=>{const c=E('input',{type:'checkbox'});c.checked=(row.dependencies||[]).includes(s.id);return {s,c}});
   const depList=E('div',{},depChecks.map(({s,c})=>E('label',{class:'tg-custom-asset'},[c,s.label+(s.active?' · 已启用':' · 未启用')])));
   const untrusted=E('input',{type:'checkbox'});untrusted.checked=row.id?row.untrusted===true:true;
   const results=E('div',{class:'tg-custom-discover'}),note=E('p',{role:'status'});
   const getAssets=(mode)=>{
    results.replaceChildren();note.textContent='正在查询 GitHub…';
    return discover(source.value,mode,version.value.trim()).then(check).then(v=>{
     version.value=v.tag||version.value;
     note.textContent='已找到 '+v.assets.length+' 个文件，请核对适用架构及 SHA256。';
     const selected=[];
     for(const a of v.assets){
      const check=E('input',{type:'checkbox'});selected.push([check,a]);
      results.appendChild(E('label',{class:'tg-custom-asset'},[check,E('span',{},a.name+(a.sha?' · SHA256 可用':' · 无 SHA256'))]))
     }
     const use=replace=>{const lines=selected.filter(([c])=>c.checked).map(([,a])=>a.url+' | '+(a.sha||''));if(!lines.length){note.textContent='请先选择文件';return}assetText.value=[...(replace?[]:[assetText.value.trim()]),...lines].filter(Boolean).join('\n');results.replaceChildren();note.textContent='已加入，请确认文件与校验值'};
     results.append(btn('替换为选中文件',()=>use(true)),btn('追加选中文件',()=>use(false)))
    }).catch(e=>{note.textContent=e.message})
   };
   const downloadFields=E('div',{},[label('版本策略',strategy),label('版本 / Tag / Commit',version),E('div',{class:'tg-custom-actions'},[btn('查询 GitHub Release',()=>getAssets(strategy.value)),btn('获取源码压缩包',()=>{kind.value='stage';branch.value='any';toggle();getAssets('source')})]),note,results,label('下载文件及 SHA256',assetText),E('label',{},[untrusted,' APK 单次本地免签名（仅固定 SHA256）'])]);
   function toggle(){downloadFields.hidden=kind.value==='native'}
   const sourceNote=E('p',{role:'status'});
   function sourceChanged(){
    const s=data.sources.find(x=>x.id===source.value);
    if(s?.kind==='native_feed'){kind.value='native';branch.value=s.branch;arch.value=s.arch;depChecks.forEach(x=>{if(x.s.id===s.id)x.c.checked=true});sourceNote.textContent=s.active?'原生软件源已启用':'原生软件源尚未启用；请先启用并更新再安装'}
    else if(s){kind.value=s.kind==='source'?'stage':'package';branch.value=kind.value==='stage'?'any':data.device.branch||'24.10';arch.value=data.device.arch||'all';sourceNote.textContent='下载来源不会加入原生软件源；请选择安装包及 SHA256，必要时关联依赖软件源'}
    else{kind.value='native';sourceNote.textContent='使用已配置的系统软件源，安装前检查软件包是否存在'}
    toggle()
   }
   kind.addEventListener('change',toggle);source.addEventListener('change',sourceChanged);toggle();
   const form=E('div',{class:'tg-custom-form'},[label('应用 ID',id),label('显示名称',name),label('下载来源',source),sourceNote,
    label('处理方式',kind),label('适用系统',branch),label('适用架构',arch),label('精确内核（可选）',kernel),
    label('软件包名称（逗号分隔）',packages),label('依赖软件源（可多选）',depList),downloadFields,
    E('p',{},'源码、ZIP、TAR.GZ、SH 选择仅下载暂存，不自动执行或编译。直接安装须逐个固定 SHA256；新版本需重新选择文件并确认。')]);
   ui.showModal(row.id?'编辑自定义应用':'添加自定义应用',[form,E('div',{class:'right'},[btn('取消',()=>ui.hideModal()),' ',btn('保存',()=>submit(()=>{
    const assets=assetText.value.split('\n').filter(x=>x.trim()).map(x=>{const [url,sha='']=x.split('|');return {url:url.trim(),sha:sha.trim()}});
    const bound=data.sources.find(x=>x.id===source.value);if(kind.value==='native'&&bound&&bound.kind!=='native_feed')throw Error('GitHub / HTTPS 下载来源不能用于原生源安装；请选择 IPK/APK 安装或已启用的原生软件源');
    const key=id.value.trim()||slug(name.value);if(!row.id&&data.apps.some(x=>x.id===key))throw Error('应用 ID 已存在，请编辑已有记录');
    return saveApp(JSON.stringify({id:key,label:name.value.trim(),kind:kind.value,source:source.value,dependencies:depChecks.filter(x=>x.c.checked).map(x=>x.s.id),branch:branch.value,arch:arch.value.trim(),kernel:kernel.value.trim(),packages:packages.value.split(/[,;\s]+/).filter(Boolean),strategy:strategy.value,version:version.value.trim(),assets:kind.value==='native'?[]:assets,untrusted:untrusted.checked}))
   }))])])
  }
  function run(a,action){
   const install=action==='install';
   confirm(install?'确认安装 / 升级':'确认下载暂存',a.label+' · '+(install?'使用原生包管理器，第三方安装钩子可能启动服务或改变系统。仅安装可信软件，先核对版本与 SHA256。':'仅下载到 /tmp/tgeek-apps，不执行文件。'),()=>{
    msg.textContent=install?'正在检查软件源和软件包索引…':'正在提交下载…';
    return (install?preflight(a.id).then(check):Promise.resolve()).then(()=>start(a.id,action)).then(check).then(()=>{msg.textContent='';return onJob()}).catch(e=>{error(e);ui.showModal('操作未开始',[E('p',{},e.message),btn('关闭',()=>ui.hideModal())])})
   })
  }
  function draw(){
   sourceList.replaceChildren(...(data.sources.length?data.sources.map(s=>E('div',{class:'tg-custom-row'},[
    E('div',{},[E('strong',{},s.label),E('small',{},kinds[s.kind]+' · '+s.url+(s.kind==='native_feed'?(s.active?' · 已启用':' · 未启用'):''))]),
    E('div',{class:'tg-custom-actions'},[...(s.kind==='native_feed'?[btn(s.active?'停用':'启用并更新',()=>confirm(s.active?'停用软件源':'信任并启用软件源',s.active?'仅移除 TGEEK 管理的源文件，公钥保留。':'将信任此发布者公钥并加入原生软件源，请确认公钥 SHA256 及来源。',()=>feedApply(s.id,s.active?'disable':'enable').then(check).then(()=>onJob())),!canWrite())]:[]),btn('编辑',()=>sourceForm(s),!canWrite()||s.active),btn('移除',()=>confirm('移除来源','只删除登记信息，已启用的源须先停用。',()=>removeSource(s.id).then(check).then(refresh)),!canWrite())])
   ])):[E('p',{},'暂无自定义下载来源')]));
   appList.replaceChildren(...(data.apps.length?data.apps.map(a=>{
    const installed=Object.entries(a.installed||{}),all=installed.length===a.packages.length&&a.packages.length>0;
    return E('div',{class:'tg-custom-row'},[E('div',{},[E('strong',{},a.label),E('small',{},modes[a.kind]+' · '+a.branch+' · '+a.arch+(a.version?' · '+a.version:'')+' · '+(a.compatible?(all?'已安装':installed.length?'部分安装':'可选'):'不兼容')),E('small',{},installed.map(([p,v])=>p+'='+v).join(' · '))]),
     E('div',{class:'tg-custom-actions'},[
      ...(a.kind!=='native'?[btn('下载',()=>run(a,'stage'),!canWrite()||!a.compatible)]:[]),
      ...(a.kind!=='stage'?[btn(all?'安装 / 升级':'安装',()=>run(a,'install'),!canWrite()||!a.compatible)]:[]),
      btn('编辑 / 选版本',()=>appForm(a),!canWrite()),btn('移除记录',()=>confirm('移除应用记录','不卸载已安装的程序。',()=>removeApp(a.id).then(check).then(refresh)),!canWrite())])])
   }):[E('p',{},'暂无自定义应用')]))
  }
  const style=E('style',{},'.tg-custom-form [hidden]{display:none!important}.tg-custom-row{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap;padding:10px 0;border-bottom:1px solid var(--border-color-medium,#ddd)}.tg-custom-row small{display:block;overflow-wrap:anywhere;font-size:12px;margin-top:4px}.tg-custom-row>div:first-child{min-width:0;flex:1 1 240px}.tg-custom-actions{display:flex;gap:6px;flex-wrap:wrap;align-items:center}.tg-custom-field{display:flex;align-items:center;gap:8px;margin:7px 0;flex-wrap:wrap}.tg-custom-field>span{flex:0 0 145px}.tg-custom-field>input,.tg-custom-field>select,.tg-custom-field>textarea{flex:1 1 200px;min-width:0;max-width:100%;box-sizing:border-box}.tg-custom-discover{max-height:250px;overflow:auto}.tg-custom-asset{display:flex;gap:8px;align-items:center;margin:5px 0;overflow-wrap:anywhere}');
  apps.append(E('h3',{},'自定义应用'),btn('＋ 添加应用',()=>appForm(),!writable),btn('快速添加 PassWall',passwallQuick,!writable),appList);
  sources.append(E('h3',{},'软件源 / 下载来源管理'),btn('＋ 添加来源',()=>sourceForm(),!writable),sourceList,E('p',{},'原生软件源保存后须手动启用；GitHub 和 HTTPS 来源仅用于下载。'),E('a',{href:L.url('admin/system/package-manager')},'打开原生软件包管理'));
  const root=E('div',{},[style,msg,apps,sources]);refresh();
  return {root,apps,sources,refresh,sync:draw,dispose:()=>{disposed=true}};
 }
});
