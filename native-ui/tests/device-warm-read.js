'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const s=fs.readFileSync(process.argv[2],'utf8');
const a=s.indexOf('function startDeviceWarmRead('),b=s.indexOf('function deviceRates(',a);
assert(a>=0&&b>a);
assert(s.includes('poll.add(this.devicePoll, 5);'));
assert(s.includes('startDeviceWarmRead(this,root,scope);'));
assert(fs.readFileSync(process.argv[3],'utf8').includes('[ $((now - touched)) -le 60 ] || exit 0'));
let now=0,queue=[],calls=0;
const ctx={Date:{now:()=>now},document:{hidden:false},setTimeout:(fn,ms)=>queue.push([fn,ms])};
vm.createContext(ctx);vm.runInContext(s.slice(a,b),ctx);
const root={isConnected:true};
const owner={dataSampledAt:1,dataStale:true,dataError:false,devicePoll:()=>{calls++;return Promise.resolve();}};
async function advance(){const [fn,ms]=queue.shift();now+=ms;fn();await Promise.resolve();await Promise.resolve();}
(async()=>{
 ctx.startDeviceWarmRead(owner,root,'hardware');assert.equal(queue.length,0);
 ctx.startDeviceWarmRead(owner,root,'devices');await advance();assert.equal(calls,1);
 owner.dataSampledAt=2;owner.dataStale=false;await advance();assert.equal(calls,1);assert.equal(queue.length,0);
 owner.dataStale=true;ctx.startDeviceWarmRead(owner,root,'devices');root.isConnected=false;await advance();assert.equal(calls,1);
 root.isConnected=true;ctx.startDeviceWarmRead(owner,root,'devices');ctx.document.hidden=true;await advance();assert.equal(calls,1);
 ctx.document.hidden=false;ctx.startDeviceWarmRead(owner,root,'devices');const start=now;while(queue.length)await advance();
 assert(now-start<=12000);assert(calls<=12);
 console.log('Bounded device warm read checks passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
