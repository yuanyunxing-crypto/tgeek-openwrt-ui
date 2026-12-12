'use strict';
'require view';
'require ui';
'require tgeek-ui.app-launcher as launcher';
const css=`
.tg-app-launcher{font:inherit;color:var(--tg-text,inherit);min-width:0}
.tg-app-launcher .tg-launch-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:12px}
.tg-app-launcher .tg-launch-head h2{margin:0!important}
.tg-app-launcher .tg-launch-search{width:min(100%,260px);box-sizing:border-box;font:inherit}
.tg-app-launcher .tg-launch-group{margin:0 0 18px}
.tg-app-launcher .tg-launch-group h3{font-size:14px!important;font-weight:500!important;color:var(--tg-muted,#64748b);margin:0 0 7px!important}
.tg-app-launcher .tg-launch-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,180px),1fr));gap:8px}
.tg-app-launcher .tg-launch-card{display:flex;align-items:center;gap:10px;min-width:0;padding:12px;border:1px solid var(--tg-line,#d5deeb);border-radius:6px;background:var(--tg-surface,transparent);color:var(--tg-text,inherit)!important;text-decoration:none!important}
.tg-app-launcher .tg-launch-card:hover{background:var(--tg-selected,#eef3fa);border-color:var(--primary-color-high,#2d5092)}
.tg-app-launcher .tg-launch-icon{display:grid;place-items:center;flex:none;width:32px;height:32px;border-radius:5px;background:var(--tg-selected,#eef3fa);color:var(--primary-color-high,#2d5092)}
.tg-app-launcher .tg-launch-icon svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.tg-app-launcher .tg-launch-name{min-width:0;overflow-wrap:anywhere;font-size:13px;font-weight:400}
.tg-app-launcher .tg-launch-arrow{margin-left:auto;color:var(--tg-muted,#64748b)}
.tg-app-launcher [hidden]{display:none!important}
@media(max-width:520px){.tg-app-launcher .tg-launch-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.tg-app-launcher .tg-launch-card{padding:9px;gap:7px}.tg-app-launcher .tg-launch-icon{width:26px;height:26px}.tg-app-launcher .tg-launch-arrow{display:none}}
`;
const paths={proxy:'M4 12h16 M12 4v16 M4 8l4 4-4 4 M20 8l-4 4 4 4',security:'M12 3l8 4v5c0 5-4 8-8 9-4-1-8-4-8-9V7z M9 12l2 2 4-4',network:'M12 5v7 M5 12h14 M5 12v6 M19 12v6 M9 3h6v4H9z M2 18h6v3H2z M16 18h6v3h-6z',container:'M4 7h16v14H4z M4 7l3-4h10l3 4 M9 11h6',system:'M4 5h16v14H4z M7 9l4 3-4 3 M13 15h4',storage:'M4 5h16v14H4z M4 12h16 M7 8h1 M7 15h1',other:'M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M14 14h6v6h-6z'};
function glyph(kind){const ns='http://www.w3.org/2000/svg',s=document.createElementNS(ns,'svg'),p=document.createElementNS(ns,'path');s.setAttribute('viewBox','0 0 24 24');s.setAttribute('aria-hidden','true');p.setAttribute('d',paths[kind]||paths.other);s.appendChild(p);return s}
return view.extend({
 handleSave:null,handleSaveApply:null,handleReset:null,
 load(){return ui.menu.load().then(tree=>({apps:launcher.collect(tree,n=>ui.menu.getChildren(n)),download:ui.menu.getChildren(tree).some(n=>n.name==='admin'&&ui.menu.getChildren(n).some(g=>g.name==='system'&&ui.menu.getChildren(g).some(a=>a.name==='tgeek-ui')))}))},
 render(data){
  const search=E('input',{type:'search',class:'tg-launch-search',placeholder:'搜索应用','aria-label':'搜索应用'});
  const count=E('small',{role:'status',class:'tg-launch-count'});
  const empty=E('p',{hidden:''},'没有匹配的应用');
  const sections=[];
  for(const [id,label] of launcher.categories){
   const apps=data.apps.filter(a=>a.category===id).sort((a,b)=>_(a.title).localeCompare(_(b.title),'zh-CN'));
   if(!apps.length)continue;
   const items=apps.map(a=>({text:(_(a.title)+' '+a.key+' '+label).toLowerCase(),node:E('a',{class:'tg-launch-card',href:L.url(...a.path)},[E('span',{class:'tg-launch-icon'},glyph(id)),E('span',{class:'tg-launch-name'},_(a.title)),E('span',{class:'tg-launch-arrow','aria-hidden':'true'},'›')])}));
   const section=E('section',{class:'tg-launch-group'},[E('h3',{},label),E('div',{class:'tg-launch-grid'},items.map(x=>x.node))]);sections.push({section,items});
  }
  function filter(){const q=search.value.trim().toLowerCase();let visible=0;for(const g of sections){let n=0;for(const x of g.items){x.node.hidden=!x.text.includes(q);if(!x.node.hidden)n++}g.section.hidden=!n;visible+=n}empty.hidden=visible>0;count.textContent=visible+' 个应用'}
  search.addEventListener('input',filter);filter();
  return E('div',{class:'tg-app-launcher'},[E('style',{},css),E('div',{class:'tg-launch-head'},[E('h2',{},'应用中心'),search,count]),...sections.map(g=>g.section),empty,...(data.download?[E('a',{class:'btn',href:L.url('admin/system/tgeek-ui')},'软件下载')]:[])]);
 }
});
