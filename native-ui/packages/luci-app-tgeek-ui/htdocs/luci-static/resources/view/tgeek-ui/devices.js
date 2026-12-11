'use strict';
'require view';
'require view.tgeek.dashboard as dashboard';
const layoutCSS = `
.tgeek-monitor-devices .tgeek-layout-compact .tgeek-panel .tgeek-overview-column:last-child>.tgeek-lan-compact{display:flex!important;flex:0 0 auto!important;height:auto!important;min-height:0!important;max-height:none!important}
.tgeek-monitor-devices .tgeek-layout-compact .tgeek-panel .tgeek-overview-column:last-child>.tgeek-lan-compact>.tgeek-lan-list{display:block!important;flex:0 0 auto!important;height:auto!important;min-height:0!important;max-height:var(--tg-device-list-height,65vh)!important;overflow-y:auto!important;overflow-x:hidden!important;scrollbar-gutter:auto!important}
.tgeek-monitor-devices .tgeek-lan-list>details{min-height:34px}
.tgeek-monitor-devices .tgeek-lan-list>details>summary{padding:9px 0}
.tgeek-monitor-devices .tgeek-lan-list .tgeek-lan-row{grid-template-columns:minmax(100px,1fr) 65px minmax(76px,.5fr) minmax(76px,.5fr)!important}
@media(max-width:650px){.tgeek-monitor-devices .tgeek-lan-list .tgeek-lan-row{grid-template-columns:minmax(65px,1fr) 38px minmax(55px,.7fr) minmax(55px,.7fr)!important}}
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
