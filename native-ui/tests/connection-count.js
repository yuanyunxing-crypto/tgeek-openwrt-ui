'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const s=fs.readFileSync("native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/hardware.js",'utf8');
const a=s.indexOf('function connectionCount('),b=s.indexOf('return view.extend(',a);
let tick,removed=false,reads=0,values=['243','65536'];
const root={isConnected:true};
const ctx={E:(tag,attrs,children)=>({tag,attrs,children,textContent:children,value:attrs.value}),poll:{add:(fn,sec)=>{assert.equal(sec,5);tick=fn},remove:()=>{removed=true}},document:{hidden:false},fs:{trimmed:()=>Promise.resolve(values[reads++%2])}};
vm.createContext(ctx);vm.runInContext(s.slice(a,b),ctx);
(async()=>{const n=ctx.connectionCount(root),label=n.children[0].children[1],bar=n.children[1];await tick();assert.equal(label.textContent,'243 / 65536 (0.4%)');assert(bar.value>0);values=['bad','0'];await tick();assert.equal(label.textContent,'暂不可用');ctx.document.hidden=true;const prev=reads;await tick();assert.equal(reads,prev);root.isConnected=false;await tick();assert(removed);console.log('Connection counter functional checks passed')})().catch(e=>{console.error(e);process.exitCode=1});
