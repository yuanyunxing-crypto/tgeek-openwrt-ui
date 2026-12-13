'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const h=fs.readFileSync("native-ui/packages/luci-theme-tgeek/ucode/template/themes/tgeek/header.ut",'utf8'),f=fs.readFileSync("native-ui/packages/luci-theme-tgeek/ucode/template/themes/tgeek/footer.ut",'utf8'),n=fs.readFileSync("native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/navigation.js",'utf8');
const guard="!blank_page && ctx?.authsession && ctx.authsession != '00000000000000000000000000000000' && ctx?.authuser";
function render(s,ctx,blank_page=false){
 const active=[true];let out='',pos=0;
 const re=/{%\s*(if\s*\(([\s\S]*?)\):|endif)\s*%}/g;
 // Count gated elements using the actual template guard, ignoring unrelated conditions.
 for(const m of s.matchAll(re)){if(active.every(Boolean))out+=s.slice(pos,m.index);pos=m.index+m[0].length;
 if(m[1]==='endif')active.pop();else{const expr=m[2];active.push(expr===guard?!!vm.runInNewContext(expr,{ctx,blank_page}):expr==='!blank_page'?!blank_page:true);}}
 if(active.every(Boolean))out+=s.slice(pos);return out;
}
for(const ctx of [{},{authsession:'00000000000000000000000000000000',authuser:'root'},{authsession:'abc'},{authuser:'root'}]){
 const html=render(h,ctx)+render(f,ctx);
 for(const token of ['id="topmenu"','id="tabmenu"','id="modemenu"','id="indicators"','/navigation.js','tg-nav-skeleton','L.require(\'menu-bootstrap\')'])assert(!html.includes(token),token);
 assert(html.includes('id="maincontent"'));assert(html.includes('class="brand"'));
}
const html=render(h,{authsession:'abc',authuser:'root'})+render(f,{authsession:'abc',authuser:'root'});
for(const token of ['id="topmenu"','id="tabmenu"','id="modemenu"','/navigation.js','L.require(\'menu-bootstrap\')'])assert(html.includes(token),token);
for(const flag of [undefined,'0',''])vm.runInNewContext(n,{document:{body:{dataset:{tgeekAuth:flag}}}});
console.log('Guest navigation server-template gates and JS early exit passed');
