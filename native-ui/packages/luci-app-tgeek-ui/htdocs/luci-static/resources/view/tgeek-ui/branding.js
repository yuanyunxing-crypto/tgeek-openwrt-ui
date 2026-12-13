'use strict';
'require view';
'require rpc';
'require ui';
'require tgeek-ui.pve-settings as pveSettings';
const status=rpc.declare({object:'tgeek-ui-brand',method:'status',expect:{'':{}}});
const save=rpc.declare({object:'tgeek-ui-brand',method:'save',params:['png'],expect:{'':{}}});
const reset=rpc.declare({object:'tgeek-ui-brand',method:'reset',expect:{'':{}}});
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return Promise.all([status(),pveSettings.load()]).then(([brand,pve])=>({...brand,pve}));},render:function(data){
 const writable=L.hasViewPermission()===true;
 const defaultLogo='/luci-static/tgeek/logo.svg';
 const input=E('input',{type:'file',accept:'image/png,image/jpeg,image/webp'});
 const preview=E('img',{alt:'Logo 预览',style:'display:block;max-width:280px;max-height:120px;object-fit:contain'});
 const text=E('p',{},data.custom?'正在使用 UI 独立 Logo':'正在使用 TGEEK 默认 Logo');
 preview.src=data.custom?'/luci-static/tgeek-ui-brand/logo.png?v='+Date.now():defaultLogo;
 preview.onerror=()=>{if(preview.getAttribute('src')!==defaultLogo)preview.src=defaultLogo;};
 const apply=E('button',{type:'button',class:'btn cbi-button-action',disabled:true},'保存并应用');
 const clear=E('button',{type:'button',class:'btn'},'恢复默认 Logo');
 clear.disabled=!writable||!data.custom;
 let png='';
 input.disabled=!writable;
 input.addEventListener('change',async()=>{png='';apply.disabled=true;const f=input.files[0];if(!f)return;let url;try{
  if(f.size>5*1024*1024||!['image/png','image/jpeg','image/webp'].includes(f.type))throw Error('请选择 5 MB 以内的 PNG、JPEG 或 WebP');
  url=URL.createObjectURL(f);const img=new Image();img.src=url;await img.decode();
  if(!img.naturalWidth||!img.naturalHeight||img.naturalWidth*img.naturalHeight>20000000)throw Error('图像尺寸过大');
  let ratio=Math.min(1,640/img.naturalWidth,320/img.naturalHeight),out='';
  for(let i=0;i<9;i++){const canvas=document.createElement('canvas');canvas.width=Math.max(1,Math.round(img.naturalWidth*ratio));canvas.height=Math.max(1,Math.round(img.naturalHeight*ratio));canvas.getContext('2d').drawImage(img,0,0,canvas.width,canvas.height);out=canvas.toDataURL('image/png');if(out.length<=349550)break;ratio*=.8}
  if(out.length>349550)throw Error('压缩后图片仍过大');
  png=out.split(',')[1];preview.src=out;apply.disabled=!writable;text.textContent='预览 · 保存后顶部及标签页同步更新';
 }catch(e){ui.addNotification(null,E('p',{},e.message),'danger')}finally{if(url)URL.revokeObjectURL(url)}});
 apply.addEventListener('click',async()=>{apply.disabled=true;try{const r=await save(png);if(!r.ok)throw Error(r.error||'保存失败');location.reload()}catch(e){ui.addNotification(null,E('p',{},e.message),'danger');apply.disabled=false}});
 clear.addEventListener('click',async()=>{if(!writable||!data.custom||!confirm('恢复 TGEEK 默认 Logo？仅删除 UI 自定义 Logo，不会修改登录插件。'))return;clear.disabled=true;apply.disabled=true;input.disabled=true;try{const r=await reset();if(!r.ok||r.custom)throw Error(r.error||'恢复失败');location.reload()}catch(e){ui.addNotification(null,E('p',{},e.message),'danger');clear.disabled=false;input.disabled=false;apply.disabled=!png}});
 const brandPanel=E('div',{},[E('h3',{},'品牌设置'),E('p',{},'自定义 Logo 用于顶部品牌及浏览器图标，可随时恢复 TGEEK 默认 Logo。支持透明 PNG，自动等比压缩。登录插件独立，不受影响。'),text,preview,E('p',{},input),E('div',{},[apply,' ',clear])]);
 if(!data.pve)return brandPanel;
 const pvePanel=pveSettings.render(data.pve);pvePanel.hidden=true;
 const brandTab=E('button',{type:'button',class:'btn cbi-button-action'},'品牌设置');const pveTab=E('button',{type:'button',class:'btn'},'PVE 宿主配对');
 function select(pve){brandPanel.hidden=pve;pvePanel.hidden=!pve;brandTab.className=pve?'btn':'btn cbi-button-action';pveTab.className=pve?'btn cbi-button-action':'btn';}
 brandTab.addEventListener('click',()=>select(false));pveTab.addEventListener('click',()=>select(true));
 return E('div',{},[E('h2',{},'TGEEK UI 设置'),E('div',{style:'display:flex;gap:8px;margin-bottom:16px'},[brandTab,pveTab]),brandPanel,pvePanel]);
}});
