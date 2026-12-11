/* Native LuCI menu remains the single source of navigation. */
(function(){
 'use strict';
 const icons={status:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',system:'M12 3v3 M12 18v3 M3 12h3 M18 12h3 M5.6 5.6l2 2 M16.4 16.4l2 2 M18.4 5.6l-2 2 M7.6 16.4l-2 2 M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z',network:'M12 6v5 M5 11h14 M5 11v6 M19 11v6 M9 3h6v4H9z M2 17h6v4H2z M16 17h6v4h-6z',services:'M3 3h8v8H3z M13 3h8v8h-8z M3 13h8v8H3z M13 13h8v8h-8z',vpn:'M12 3l8 4v5c0 5-3 8-8 10-5-2-8-5-8-10V7z M9 12l2 2 4-4',logout:'M10 4H4v16h6 M14 8l4 4-4 4 M8 12h10',default:'M4 6h16 M4 12h16 M4 18h16'};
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
   const b=document.createElement('button');b.type='button';b.title=label;b.setAttribute('aria-label',label);b.setAttribute('aria-controls','topmenu');b.appendChild(icon(key));const caption=document.createElement('span');caption.className='tgeek-rail-label';caption.textContent=label;b.appendChild(caption);
   b.addEventListener('click',()=>{if(!sub){a.click();return}show(g,desktop.matches&&current===g&&!compact)});
   if(sub&&a.getAttribute('href')==='#')a.addEventListener('click',e=>{if(desktop.matches){e.preventDefault();show(g,false)}});
   buttons.push([g,b]);rail.appendChild(b)
  });
  const appLink=Array.from(menu.querySelectorAll('a[href]')).find(a=>route(a.href)==='admin/system/tgeek-ui');
  if(appLink){const b=document.createElement('button');b.type='button';b.title=zh?'应用中心':'Applications';b.setAttribute('aria-label',b.title);b.appendChild(icon('services'));const s=document.createElement('span');s.className='tgeek-rail-label';s.textContent=b.title;b.appendChild(s);b.addEventListener('click',()=>location.assign(appLink.href));b.setAttribute('aria-pressed',String(path===route(appLink.getAttribute('href'))));rail.insertBefore(b,rail.lastElementChild)}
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
 function start(){const menu=document.getElementById('topmenu'),header=document.querySelector('body > header');if(!menu||!header)return;
  document.body.classList.add('tgeek-nav-pending');
  let observer=null,timer=null;
  function fallback(){document.body.classList.remove('tgeek-nav-pending');document.body.classList.add('tgeek-nav-fallback');header.querySelector('.tgeek-rail')?.remove();header.querySelector('.tgeek-mode')?.remove();header.querySelector('.tg-mobile-menu')?.remove();header.querySelector('.tg-mobile-shade')?.remove();document.body.classList.remove('tg-drawer-open')}
  function ready(){return menu.children.length>0&&menu.style.display!=='none'&&!!menu.querySelector('li>a')}
  function attempt(){if(!ready())return false;try{init(menu,header);if(!document.body.classList.contains('tgeek-ready'))return false;if(observer)observer.disconnect();if(timer)clearTimeout(timer);return true}catch(e){if(observer)observer.disconnect();if(timer)clearTimeout(timer);fallback();return true}}
  if(attempt())return;
  observer=new MutationObserver(attempt);
  observer.observe(menu,{childList:true,subtree:true,attributes:true,attributeFilter:['style','href']});
  timer=setTimeout(()=>{if(!document.body.classList.contains('tgeek-ready'))fallback()},4500);
 }
 // Deferred script runs after HTML parsing; attach immediately rather than waiting
 // for other DOMContentLoaded handlers or hardware/data requests.
 start();
})();
