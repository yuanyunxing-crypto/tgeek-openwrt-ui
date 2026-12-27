const assert=require('node:assert/strict'),fs=require('node:fs');
const script=fs.readFileSync('root/www/luci-static/resources/tgeek/switches.js','utf8');
const E=(tag,attrs={},children=[])=>({
 tag,attrs,value:attrs.value||'',style:{},children:Array.isArray(children)?children:[children],
 addEventListener(name,fn){this[name]=fn;},replaceChildren(...items){this.children=items;}
});
let rows=[{address:'192.168.10.12',label:'交换机',version:'web',enabled:true,
 web_url:'http://192.168.10.12',web_model:'sks3200-8e1x',web_auth:'none',
 web_fdb:'02:00:00:00:01:02 3 2'}],modal,request;
const switches=new Function('baseclass','rpc','ui','E',script)({extend:m=>m},{
 declare:({method,params})=>async(...args)=>{
  if(method==='status')return {targets:rows};
  if(method==='save'){
   request=Object.fromEntries(params.map((name,i)=>[name,args[i]]));
   rows=[{...rows[0],...request}];return {targets:rows};
  }
  throw Error('unexpected method '+method);
 }
},{showModal:(_,children)=>{modal=children;},hideModal(){}},E);
const nodes=()=>modal.flatMap(function walk(n){return n&&typeof n==='object'?[n,...n.children.flatMap(walk)]:[];});
const button=label=>nodes().find(n=>n.tag==='button'&&n.children[0]===label);
(async()=>{
 await switches.open(()=>{});
 button('编辑').attrs.click();
 const select=nodes().find(n=>n.tag==='select'&&n.children.some(c=>c.attrs?.value==='sks3200-8e1x'));
 assert(select);assert.equal(select.value,'sks3200-8e1x');
 assert(nodes().some(n=>n.children.includes('SKS3200：1–8 号为 RJ45，9 号为 SFP+；这是型号预设，实际链路和速率未知。可粘贴手册中的 MAC / 类型 / 端口 / VLAN ID 动态表项。V2.0.x 与 V20.0.8 的自动接口尚未验证。手册提示 MAC 查找期间可能与设备中断通信。')));
 const fdb=nodes().find(n=>n.tag==='textarea'&&n.value==='02:00:00:00:01:02 3 2');
 fdb.value='02:00:00:00:01:02 动态 2 3';
 await button('保存修改').attrs.click();
 assert.equal(request.web_model,'sks3200-8e1x');
 assert.equal(request.web_auth,'none');
 assert.equal(request.web_fdb,'02:00:00:00:01:02 动态 2 3');
 assert.equal(request.password,'');
 assert(nodes().some(n=>n.children.some?.(x=>typeof x==='string'&&x.includes('兮克 SKS3200-8E1X'))));
 console.log('PASS: SKS3200 model and manual MAC rows round-trip through the switch settings');
})().catch(e=>{console.error(e);process.exitCode=1;});
