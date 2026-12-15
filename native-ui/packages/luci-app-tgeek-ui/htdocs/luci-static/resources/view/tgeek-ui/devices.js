'use strict';
'require view';
'require view.tgeek.dashboard as dashboard';
const layoutCSS = `
.tgeek-monitor-devices .tgeek-layout-compact .tgeek-panel .tgeek-overview-column:last-child>.tgeek-lan-compact{display:flex!important;flex:0 0 auto!important;height:auto!important;min-height:0!important;max-height:none!important;container-type:inline-size;container-name:tgdevices}
.tgeek-monitor-devices .tgeek-layout-compact .tgeek-panel .tgeek-overview-column:last-child>.tgeek-lan-compact>.tgeek-lan-list{display:block!important;flex:0 0 auto!important;height:auto!important;min-height:0!important;max-height:var(--tg-device-list-height,65vh)!important;overflow-y:auto!important;overflow-x:hidden!important;scrollbar-gutter:auto!important}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-list>details{min-height:0!important;padding:3px 2px!important}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-list>details>summary{display:flex!important;align-items:center!important;gap:6px!important;padding:4px 0!important;margin:0!important;list-style:none!important}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-list>details>summary::marker{content:''}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-list .tgeek-lan-row{display:grid!important;grid-template-columns:minmax(110px,1fr) 48px minmax(70px,.65fr) minmax(70px,.65fr) minmax(120px,1.3fr)!important;width:0!important;flex:1 1 0!important;min-width:0!important;gap:8px!important;align-items:center!important}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-row .tg-lan-extra{grid-column:auto!important;display:flex!important;min-width:0;gap:2px}
@container tgdevices (min-width:960px){
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-list .tgeek-lan-row{grid-template-columns:minmax(170px,1.25fr) 48px minmax(70px,.6fr) minmax(70px,.6fr) minmax(460px,3fr)!important}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-row .tgeek-lan-name{display:flex;flex-direction:row;align-items:center;gap:8px;min-width:0}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-row .tg-lan-extra{display:grid!important;grid-template-columns:minmax(110px,1fr) minmax(150px,1.2fr) minmax(106px,.8fr);align-items:center;gap:10px}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-row .tg-lan-totals{display:block!important}
}
@container tgdevices (max-width:600px){
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-list .tgeek-lan-row{grid-template-columns:minmax(0,1fr) 38px minmax(48px,.65fr) minmax(48px,.65fr)!important;gap:4px!important}
.tgeek-monitor-devices .tgeek-panel .tgeek-lan-row .tg-lan-extra{grid-column:1/-1!important;flex-direction:row;gap:8px}
}
`;
function fitList(root){
 let frame=0,resize=null,mutation=null;
 function adjust(){
  frame=0;if(!root.isConnected)return;
  const list=root.querySelector('.tgeek-lan-list');if(!list)return;
  const card=list.parentElement;
  const top=list.getBoundingClientRect().top;
  const bottom=window.visualViewport?window.visualViewport.height+window.visualViewport.offsetTop:window.innerHeight;
  let tail=24;
  for(let e=list.nextElementSibling;e;e=e.nextElementSibling)tail+=e.getBoundingClientRect().height+8;
  const height=Math.max(100,Math.floor(bottom-top-tail-24));
  const value=height+'px';
  if(root.style.getPropertyValue('--tg-device-list-height')!==value)root.style.setProperty('--tg-device-list-height',value);
 }
 function schedule(){if(!frame)frame=requestAnimationFrame(adjust)}
 requestAnimationFrame(()=>{
  schedule();
  if(typeof ResizeObserver!=='undefined'){
   resize=new ResizeObserver(schedule);
   resize.observe(root);
  }
  mutation=new MutationObserver(schedule);
  mutation.observe(root,{childList:true,subtree:true});
 });
 window.addEventListener('resize',schedule);
 if(window.visualViewport)window.visualViewport.addEventListener('resize',schedule);
 window.addEventListener('pagehide',()=>{
  if(resize)resize.disconnect();if(mutation)mutation.disconnect();if(frame)cancelAnimationFrame(frame);
  window.removeEventListener('resize',schedule);
  if(window.visualViewport)window.visualViewport.removeEventListener('resize',schedule);
 },{once:true});
}
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){const root=E('div',{class:'tgeek-ui-monitor tgeek-monitor-devices'},[E('h2',{},'终端设备'),dashboard.render(data,'devices'),E('style',{},layoutCSS)]);fitList(root);return root}});
