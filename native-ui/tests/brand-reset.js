'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync("native-ui/packages/luci-app-tgeek-ui/htdocs/luci-static/resources/view/tgeek-ui/branding.js",'utf8');
const theme=fs.readFileSync("native-ui/packages/luci-theme-tgeek/htdocs/luci-static/tgeek/branding.js",'utf8');
function render(custom,writable){
 const buttons=[],images=[],inputs=[];
 const E=(tag,attrs,children)=>{const e={tag,attrs,children,disabled:Object.hasOwn(attrs,'disabled'),events:{},addEventListener(k,f){this.events[k]=f},getAttribute(k){return this[k]??attrs[k]}};
 if(tag==='button')buttons.push(e);if(tag==='img')images.push(e);if(tag==='input')inputs.push(e);return e;};
 let resets=0,reloads=0;
 const ctx={E,L:{hasViewPermission:()=>writable},view:{extend:x=>x},rpc:{declare:x=>async()=>{if(x.method==='reset')resets++;return {ok:true,custom:false}}},ui:{},confirm:()=>true,location:{reload:()=>reloads++}};
 const view=vm.runInNewContext('(function(){'+source+'})()',ctx);
 view.render({custom});return {buttons,images,inputs,counts:()=>[resets,reloads]};
}
(async()=>{
 let v=render(true,true);assert.equal(v.buttons[0].disabled,true);assert.equal(v.buttons[1].disabled,false);assert(!Object.hasOwn(v.buttons[1].attrs,'disabled'));await v.buttons[1].events.click();assert.deepEqual(v.counts(),[1,1]);
 v=render(false,true);assert.equal(v.buttons[1].disabled,true);assert.equal(v.images[0].src,'/luci-static/tgeek/logo.svg');
 v=render(true,false);assert.equal(v.buttons[1].disabled,true);assert.equal(v.inputs[0].disabled,true);await v.buttons[1].events.click();assert.deepEqual(v.counts(),[0,0]);
 assert(theme.includes("const fallback='/luci-static/tgeek/logo.svg'"));assert(!theme.includes('tgeek-login'));
 console.log('Brand reset permission and default preview checks passed');
})().catch(e=>{console.error(e);process.exitCode=1});
