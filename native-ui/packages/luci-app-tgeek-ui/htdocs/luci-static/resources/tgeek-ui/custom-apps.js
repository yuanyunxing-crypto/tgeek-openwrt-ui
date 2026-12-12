'use strict';
'require baseclass';
'require rpc';
'require ui';

const call=(method,params=[])=>rpc.declare({object:'tgeek-ui-custom',method,params,reject:true});
const status=call('status'),saveApp=call('save_app',['entry']),removeApp=call('remove_app',['id']);
const saveSource=call('save_source',['entry']),removeSource=call('remove_source',['id']);
const discover=call('discover',['source','strategy','tag']),start=call('start',['id','action']);
const kinds={github:'GitHub Release',source:'GitHub 源码仓库',direct:'HTTPS 下载目录',feed:'第三方软件源（登记）'};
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
   loading=true;return status().then(check).then(v=>{data=v;draw();msg.textContent=''}).catch(error).finally(()=>loading=false)
  }
  function canWrite(){return writable&&!isBusy()}
  function confirm(title,body,action){
   ui.showModal(title,[E('p',{},body),E('div',{class:'right'},[btn('取消',()=>ui.hideModal()),' ',btn('确认',()=>{ui.hideModal();if(!canWrite())return;Promise.resolve().then(action).catch(error)})])])
  }
  function submit(fn){return Promise.resolve().then(fn).then(check).then(()=>{ui.hideModal();return refresh()}).catch(e=>ui.addNotification(null,E('p',{},e.message),'danger'))}
  function sourceForm(row={}){
   if(!canWrite())return;
   const id=input(row.id||'','例如 github-mosdns'),name=input(row.label||'','来源名称');
   if(row.id)id.readOnly=true;
   const kind=select(kinds,row.kind||'github'),url=input(row.url||'','https://github.com/作者/仓库');
   ui.showModal(row.id?'编辑来源':'添加来源',[label('来源 ID',id),label('显示名称',name),label('来源类型',kind),label('HTTPS 地址',url),
    E('p',{},'软件源登记不修改 OpenWrt 系统源。需要签名公钥或启用软件源时，请通过原生软件包管理配置；本页可保存来源并手动选择下载文件。'),
    E('div',{class:'right'},[btn('取消',()=>ui.hideModal()),' ',btn('保存',()=>submit(()=>{const key=id.value.trim()||slug(name.value);if(!row.id&&data.sources.some(x=>x.id===key))throw Error('来源 ID 已存在，请编辑已有记录');return saveSource(JSON.stringify({id:key,label:name.value.trim(),kind:kind.value,url:url.value.trim()}))}))])])
  }
  function appForm(row={}){
   if(!canWrite())return;
   const id=input(row.id||'','例如 my-mosdns'),name=input(row.label||'','应用名称');if(row.id)id.readOnly=true;
   const source=select({'':'不绑定来源',...Object.fromEntries(data.sources.map(s=>[s.id,s.label]))},row.source||'');
   const kind=select(modes,row.kind||'package'),branch=select({'24.10':'OpenWrt 24.10 · IPK','25.12':'OpenWrt 25.12 · APK','any':'不限（仅暂存 / 原生源）'},row.branch||data.device.branch||'24.10');
   const arch=input(row.arch||data.device.arch||'all','all 或设备架构'),kernel=input(row.kernel||'','kmod 必须精确匹配');
   const packages=input((row.packages||[]).join(', '),'luci-app-example, example');
   const version=input(row.version||'','例如 v1.2.0'),strategy=select({latest:'最新正式版',fixed:'指定版本',preview:'包含预发布'},row.strategy||'fixed');
   const assetText=E('textarea',{rows:5,placeholder:'https://.../file.ipk | SHA256（每行一个）'});assetText.value=(row.assets||[]).map(a=>a.url+' | '+(a.sha||'')).join('\n');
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
   const form=E('div',{class:'tg-custom-form'},[label('应用 ID',id),label('显示名称',name),label('下载来源',source),
    label('处理方式',kind),label('适用系统',branch),label('适用架构',arch),label('精确内核（可选）',kernel),
    label('软件包名称（逗号分隔）',packages),label('版本策略',strategy),label('版本 / Tag / Commit',version),
    E('div',{class:'tg-custom-actions'},[btn('查询 GitHub Release',()=>getAssets(strategy.value)),btn('获取源码压缩包',()=>{kind.value='stage';branch.value='any';getAssets('source')})]),
    note,results,label('下载文件及 SHA256',assetText),E('p',{},'绑定 HTTPS 下载目录或第三方软件源后，可直接填写相对文件路径，例如 luci-app-example.ipk | SHA256。'),
    E('label',{},[untrusted,' APK 单次本地免签名（仅固定 SHA256；官方源签名不变）']),
    E('p',{},'源码、ZIP、TAR.GZ、SH 选择仅下载暂存，不自动执行或编译。直接安装须逐个固定 SHA256；新版本需重新选择文件并确认。')]);
   ui.showModal(row.id?'编辑自定义应用':'添加自定义应用',[form,E('div',{class:'right'},[btn('取消',()=>ui.hideModal()),' ',btn('保存',()=>submit(()=>{
    const assets=assetText.value.split('\n').filter(x=>x.trim()).map(x=>{const [url,sha='']=x.split('|');return {url:url.trim(),sha:sha.trim()}});
    const key=id.value.trim()||slug(name.value);if(!row.id&&data.apps.some(x=>x.id===key))throw Error('应用 ID 已存在，请编辑已有记录');
    return saveApp(JSON.stringify({id:key,label:name.value.trim(),kind:kind.value,source:source.value,branch:branch.value,arch:arch.value.trim(),kernel:kernel.value.trim(),packages:packages.value.split(/[,;\s]+/).filter(Boolean),strategy:strategy.value,version:version.value.trim(),assets:kind.value==='native'?[]:assets,untrusted:untrusted.checked}))
   }))])])
  }
  function run(a,action){
   const install=action==='install';
   confirm(install?'确认安装 / 升级':'确认下载暂存',a.label+' · '+(install?'使用原生包管理器，第三方安装钩子可能启动服务或改变系统。仅安装可信软件，先核对版本与 SHA256。':'仅下载到 /tmp/tgeek-apps，不执行文件。'),()=>{
    return start(a.id,action).then(check).then(()=>onJob()).catch(error)
   })
  }
  function draw(){
   sourceList.replaceChildren(...(data.sources.length?data.sources.map(s=>E('div',{class:'tg-custom-row'},[
    E('div',{},[E('strong',{},s.label),E('small',{},kinds[s.kind]+' · '+s.url)]),
    E('div',{class:'tg-custom-actions'},[btn('编辑',()=>sourceForm(s),!canWrite()),btn('移除',()=>confirm('移除来源','只删除登记信息，不修改系统软件源。',()=>removeSource(s.id).then(check).then(refresh)),!canWrite())])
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
  const style=E('style',{},'.tg-custom-row{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap;padding:10px 0;border-bottom:1px solid var(--border-color-medium,#ddd)}.tg-custom-row small{display:block;overflow-wrap:anywhere;font-size:12px;margin-top:4px}.tg-custom-row>div:first-child{min-width:0;flex:1 1 240px}.tg-custom-actions{display:flex;gap:6px;flex-wrap:wrap;align-items:center}.tg-custom-field{display:flex;align-items:center;gap:8px;margin:7px 0;flex-wrap:wrap}.tg-custom-field>span{flex:0 0 145px}.tg-custom-field>input,.tg-custom-field>select,.tg-custom-field>textarea{flex:1 1 200px;min-width:0;max-width:100%;box-sizing:border-box}.tg-custom-discover{max-height:250px;overflow:auto}.tg-custom-asset{display:flex;gap:8px;align-items:center;margin:5px 0;overflow-wrap:anywhere}');
  apps.append(E('h3',{},'自定义应用'),btn('＋ 添加应用',()=>appForm(),!writable),appList);
  sources.append(E('h3',{},'软件源 / 下载来源管理'),btn('＋ 添加来源',()=>sourceForm(),!writable),sourceList,E('p',{},'登记的来源不会自动加入系统软件源。'),E('a',{href:L.url('admin/system/package-manager')},'打开原生软件包管理'));
  const root=E('div',{},[style,msg,apps,sources]);refresh();
  return {root,apps,sources,refresh,sync:draw,dispose:()=>{disposed=true}};
 }
});
