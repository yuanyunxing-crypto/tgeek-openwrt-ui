'use strict';
'require view';
'require tgeek.topology as topology';
return view.extend({
 handleSave:null,handleSaveApply:null,handleReset:null,
 render:function(){
  const panel=topology.render();
  const root=E('div',{class:'tgeek-ui-monitor tgeek-monitor-topology'},[
   E('h2',{},'网络拓扑'),panel
  ]);
  const viewport=panel.querySelector('.tgeek-nettop-viewport');
  let frame=0,observer=null;
  function fitHeight(){
   frame=0;
   if(!root.isConnected||!viewport||!root.contains(viewport)||viewport.closest('.tgeek-nettop-fullscreen'))return;
   const bounds=viewport.getBoundingClientRect();
   const content=panel.querySelector('.tgeek-nettop-content');
   let tail=0;
   if(content)for(const e of content.children){
    if(e===viewport||e.getBoundingClientRect().top<bounds.bottom-1)continue;
    tail+=e.getBoundingClientRect().height;
   }
   const bottom=window.visualViewport?window.visualViewport.height+window.visualViewport.offsetTop:window.innerHeight;
   const mobile=window.matchMedia('(max-width:900px)').matches;
   const height=mobile?Math.max(260,Math.floor((window.visualViewport?.height||window.innerHeight)*.68)):Math.max(320,Math.floor(bottom-bounds.top-Math.min(tail,160)-16));
   if(viewport.style.height!==height+'px')viewport.style.height=height+'px';
  }
  function schedule(){if(!frame)frame=requestAnimationFrame(fitHeight)}
  // Observe the content width and wrapping toolbar, never poll data.
  requestAnimationFrame(()=>{
   schedule();
   if(typeof ResizeObserver!=='undefined'){
    observer=new ResizeObserver(schedule);
    observer.observe(root);
    const toolbar=panel.querySelector('.tgeek-nettop-toolbar');
    if(toolbar)observer.observe(toolbar);
    const advanced=panel.querySelector('.tg-topology-advanced');if(advanced)observer.observe(advanced);
   }
  });
  window.addEventListener('resize',schedule);
  if(window.visualViewport)window.visualViewport.addEventListener('resize',schedule);
  window.addEventListener('pagehide',()=>{
   if(observer)observer.disconnect();if(frame)cancelAnimationFrame(frame);
   window.removeEventListener('resize',schedule);
   if(window.visualViewport)window.visualViewport.removeEventListener('resize',schedule);
  },{once:true});
  return root;
 }
});
