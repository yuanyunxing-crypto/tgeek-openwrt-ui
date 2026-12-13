/* Native LuCI menu remains the single source of navigation. */
(function(){
 'use strict';
 // Only the server-rendered authenticated document may initialize navigation.
 if(document.body?.dataset.tgeekAuth!=='1')return;
 const icons={'tgeek-download':'M12 3v12 M7 10l5 5 5-5 M4 16v5h16v-5',status:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',system:'M12 3v3 M12 18v3 M3 12h3 M18 12h3 M5.6 5.6l2 2 M16.4 16.4l2 2 M18.4 5.6l-2 2 M7.6 16.4l-2 2 M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z',network:'M12 6v5 M5 11h14 M5 11v6 M19 11v6 M9 3h6v4H9z M2 17h6v4H2z M16 17h6v4h-6z',services:'M3 3h8v8H3z M13 3h8v8h-8z M3 13h8v8H3z M13 13h8v8h-8z',vpn:'M12 3l8 4v5c0 5-3 8-8 10-5-2-8-5-8-10V7z M9 12l2 2 4-4',logout:'M10 4H4v16h6 M14 8l4 4-4 4 M8 12h10',default:'M4 6h16 M4 12h16 M4 18h16'};
 const desktop=window.matchMedia('(min-width:901px)'),zh=(document.documentElement.lang||'').toLowerCase().startsWith('zh'),ns='http://www.w3.org/2000/svg';
 function icon(k){const s=document.createElementNS(ns,'svg'),p=document.createElementNS(ns,'path');s.setAttribute('viewBox','0 0 24 24');s.setAttribute('aria-hidden','true');p.setAttribute('d',icons[k]||icons.default);s.appendChild(p);return s}
 function read(k){try{return localStorage.getItem(k)}catch(e){return null}}
 function save(k,v){try{localStorage.setItem(k,v)}catch(e){}}
 function init(menu,header){
  if(document.body.classList.contains('tgeek-ready'))return;
  const groups=Array.from(menu.children).filter(g=>g.querySelector(':scope > a'));if(!groups.length)return;
  const rail=document.createElement('nav');rail.className='tgeek-rail';rail.setAttribute('aria-label',zh?'主导航':'Main navigation');
  // Use the native dispatcher request path instead of assuming an absolute URL.
  function route(value){
   if(!value||value==='#'||value.startsWith('#'))return '';
   const u=new URL(value,location.href);
   if(u.origin!==location.origin)return '';
   const raw=u.pathname.split('/').filter(Boolean);
   const i=raw.lastIndexOf('admin');
   return i>=0?raw.slice(i).join('/'):'';
  }
  const request=window.L&&L.env&&Array.isArray(L.env.requestpath)?L.env.requestpath.join('/'):'';
  const bodyPage=document.body.dataset.page||'';
  const path=request.startsWith('admin/')?request:route(location.href);
  const hardware=Array.from(menu.querySelectorAll('a[href]')).find(a=>route(a.getAttribute('href'))==='admin/status/tgeek-home');
  const entry=location.pathname.replace(/\/$/,'');
  if(hardware&&(/\/cgi-bin\/luci(?:\/admin)?$/.test(entry))&&!location.search&&!location.hash){location.replace(hardware.href);return}
  let active=null,best=0,activeLink=null;
  groups.forEach(g=>Array.from(g.querySelectorAll('a[href]')).forEach(a=>{
   if(a.getAttribute('href')==='#')return;
   const p=route(a.getAttribute('href'));
   if(p&&(path===p||path.startsWith(p+'/')||bodyPage===p.replace(/\//g,'-')||bodyPage.startsWith(p.replace(/\//g,'-')+'-'))&&p.length>best){
    active=g;activeLink=a;best=p.length;
   }
  }));
  if(!active){
   const section=path.split('/')[1]||bodyPage.split('-')[1];
   active=groups.find(g=>Array.from(g.querySelectorAll('a[href]')).some(a=>route(a.href).split('/')[1]===section))||groups[0];
  }
  if(activeLink){activeLink.classList.add('tgeek-current');activeLink.setAttribute('aria-current','page')}
  let current=active,compact=false;const buttons=[];
  function show(g,c){current=g;compact=c;groups.forEach(x=>x.classList.toggle('tgeek-open',x===g));buttons.forEach(([x,b])=>b.setAttribute('aria-pressed',String(x===g&&!c)));document.body.classList.toggle('tgeek-compact',c);save('tgeek.nav.compact',c?'1':'0')}
  groups.forEach(g=>{
   const a=g.querySelector(':scope > a'),sub=g.querySelector(':scope > ul'),label=a.textContent.trim(),sample=(sub&&sub.querySelector('a[href]'))||a;
   const parts=new URL(sample.href,location.href).pathname.split('/').filter(Boolean),i=parts.indexOf('admin'),key=i>=0?parts[i+1]:parts[parts.length-1];
   if(sub&&(!route(a.getAttribute('href'))||a.getAttribute('href')==='#'))g.classList.add('tgeek-category-only');
   const b=document.createElement('button');b.type='button';b.title=key==='services'?(zh?'应用':'Applications'):label;b.setAttribute('aria-label',b.title);b.setAttribute('aria-controls','topmenu');b.appendChild(icon(key));const caption=document.createElement('span');caption.className='tgeek-rail-label';caption.textContent=b.title;b.appendChild(caption);
   b.addEventListener('click',()=>{if(!sub){a.click();return}if(key==='services'){const launch=sub.querySelector('a[href$="/tgeek-launcher"]');if(launch&&path!=='admin/services/tgeek-launcher'){location.assign(launch.href);return}}show(g,desktop.matches&&current===g&&!compact)});
   if(sub&&a.getAttribute('href')==='#')a.addEventListener('click',e=>{if(desktop.matches){e.preventDefault();show(g,false)}});
   buttons.push([g,b]);rail.appendChild(b)
  });
  header.appendChild(rail);
  const mobileMenu=document.createElement('button');mobileMenu.type='button';mobileMenu.className='tg-mobile-menu';mobileMenu.setAttribute('aria-label',zh?'打开导航':'Open navigation');mobileMenu.setAttribute('aria-expanded','false');mobileMenu.setAttribute('aria-controls','topmenu');mobileMenu.appendChild(icon('default'));
  const shade=document.createElement('button');shade.type='button';shade.className='tg-mobile-shade';shade.setAttribute('aria-label',zh?'关闭导航':'Close navigation');shade.hidden=true;
  function drawer(open){document.body.classList.toggle('tg-drawer-open',open);mobileMenu.setAttribute('aria-expanded',String(open));shade.hidden=!open;if(open)show(current,false)}
  mobileMenu.addEventListener('click',()=>drawer(!document.body.classList.contains('tg-drawer-open')));
  shade.addEventListener('click',()=>drawer(false));
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('tg-drawer-open')){drawer(false);mobileMenu.focus()}});
  desktop.addEventListener('change',()=>drawer(false));
  menu.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(!desktop.matches&&a&&route(a.getAttribute('href')))drawer(false)});
  header.appendChild(mobileMenu);header.appendChild(shade);
  const mode=document.createElement('button');mode.type='button';mode.className='tgeek-mode';let pref=read('tgeek.color')||'system';if(!['system','dark','light'].includes(pref))pref='system';const media=window.matchMedia('(prefers-color-scheme: dark)');
  function apply(){document.documentElement.setAttribute('data-darkmode',String(pref==='dark'||(pref==='system'&&media.matches)));mode.textContent=zh?({system:'自动',dark:'深色',light:'浅色'})[pref]:({system:'Auto',dark:'Dark',light:'Light'})[pref];mode.setAttribute('aria-label',zh?'切换深浅色模式':'Change color mode')}
  mode.addEventListener('click',()=>{pref=({system:'light',light:'dark',dark:'system'})[pref];save('tgeek.color',pref);apply()});if(media.addEventListener)media.addEventListener('change',apply);header.appendChild(mode);apply();
  show(current,compact);document.body.classList.remove('tgeek-nav-pending','tgeek-nav-fallback');document.body.classList.add('tgeek-ready')
 }
 function start(){
  const menu=document.getElementById('topmenu'),header=document.querySelector('body > header');
  if(!menu||!header)return;
  const modes=document.getElementById('modemenu'),tabs=document.getElementById('tabmenu');
  let failed=false,finished=false;
  function fallback(){
   if(document.body?.dataset.tgeekAuth!=='1'||failed||finished)return;failed=true;
   document.body.classList.remove('tgeek-nav-pending','tgeek-ready','tg-drawer-open','tgeek-compact');
   document.body.classList.add('tgeek-nav-fallback');
   menu.replaceChildren();menu.style.display='none';
   if(modes){modes.replaceChildren();modes.style.display='none'}
   if(tabs){tabs.replaceChildren();tabs.style.display='none'}
   for(const cls of ['.tgeek-rail','.tgeek-mode','.tg-mobile-menu','.tg-mobile-shade'])header.querySelector(cls)?.remove();
   L.require('menu-bootstrap').catch(()=>{});
  }
  const timer=setTimeout(fallback,6500);
  function link(node,path){const key=path.join('/');const title=key==='admin/tgeek-download'?(zh?'仓库':'Repository'):key==='admin/system/tgeek-ui'?(zh?'软件下载':'Software downloads'):_(node.title);return E('a',{href:L.url(...path)},[title])}
  L.require('ui').then(ui=>ui.menu.load().then(tree=>({ui,tree}))).then(({ui,tree})=>{
   if(document.body?.dataset.tgeekAuth!=='1'||failed||document.body.classList.contains('tgeek-nav-fallback'))return;
   const children=n=>ui.menu.getChildren(n);
   const requested=L.env.requestpath||[],dispatched=L.env.dispatchpath||[];
   const roots=children(tree),active=roots.find(n=>n.name===requested[0])||roots[0];
   if(!active)throw Error('No authorized menu');
   const fragment=document.createDocumentFragment();
   const orderedGroups=children(active).slice();
   const downloadIndex=orderedGroups.findIndex(n=>n.name==='tgeek-download');
   const networkIndex=orderedGroups.findIndex(n=>n.name==='network');
   if(active.name==='admin'&&downloadIndex>=0&&networkIndex>=0){
    const download=orderedGroups.splice(downloadIndex,1)[0];
    orderedGroups.splice(orderedGroups.findIndex(n=>n.name==='network'),0,download);
   }
   for(const group of orderedGroups){
    const path=[active.name,group.name],items=children(group);
    const submenu=E('ul',{class:'dropdown-menu'},items.map(n=>E('li',{},[link(n,path.concat(n.name))])));
    const a=items.length?E('a',{href:'#',class:'menu'},[group.name==='services'?(zh?'应用':'Applications'):_(group.title)]):link(group,path);
    fragment.appendChild(E('li',{class:items.length?'dropdown':''},items.length?[a,submenu]:[a]));
   }
   if(!fragment.childNodes.length)throw Error('No authorized navigation groups');
   if(modes){
    modes.replaceChildren(...roots.map(n=>E('li',{class:n===active?'active':''},[link(n,[n.name])])));
    if(roots.length>1)modes.style.display='';
   }
   // Keep native deep tab navigation, independent from the sidebar.
   if(tabs&&dispatched.length>=3){
    let node=tree;
    for(const key of dispatched.slice(0,3))node=node?.children?.[key];
    let path=dispatched.slice(0,3),depth=3;
    while(node){
     const list=children(node);if(!list.length)break;
     tabs.appendChild(E('ul',{class:'tabs'},list.map(n=>E('li',{class:'tabmenu-item-'+n.name+(n.name===dispatched[depth]?' active':'')},[link(n,path.concat(n.name))]))));
     tabs.style.display='';
     node=list.find(n=>n.name===dispatched[depth]);if(node)path=path.concat(node.name);depth++;
    }
   }
   // Assemble while hidden and activate TGEEK in the same JS turn.
   menu.replaceChildren(fragment);
   init(menu,header);
   if(!document.body.classList.contains('tgeek-ready')){clearTimeout(timer);return;}
   menu.style.display='';
   finished=true;clearTimeout(timer);
  }).catch(()=>{clearTimeout(timer);fallback()});
 }
 start();
})();
