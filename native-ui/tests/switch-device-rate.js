'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const s=fs.readFileSync(process.argv[2],'utf8'),a=s.indexOf('function switchDeviceRates('),b=s.indexOf('function lanDevices(',a);
assert(a>=0&&b>a);const ctx={};vm.createContext(ctx);vm.runInContext(s.slice(a,b),ctx);
const mac='02:00:00:00:00:01';
const line=['TGEEK_SWITCH_RATE',mac,200,100,20,10,'192.168.1.2/101'].join('\t');
const now='TGEEK_RATE_NOW\t30';
assert.equal(ctx.switchDeviceRates(line+'\n'+now).get(mac).rate[0],200);
assert.equal(ctx.switchDeviceRates(line+'\n'+now).get(mac).rate[1],100);
assert.equal(ctx.switchDeviceRates(line+'\nTGEEK_RATE_NOW\t46').size,0);
assert.equal(ctx.switchDeviceRates(line+'\nTGEEK_RATE_NOW\t19').size,0);
assert.equal(ctx.switchDeviceRates(line+'\n'+line+'\n'+now).size,0);
assert.equal(ctx.switchDeviceRates(line.replace('\t200\t','\t-1\t')+'\n'+now).size,0);
assert(s.includes("!device.wireless&&!originalSource.startsWith('hostapd AP 终端计数')"));
assert(s.includes("this.switchRateScope==='devices'?['devices']:[]"));
console.log('Switch terminal projection, expiration, duplicate rejection and wireless precedence passed');

assert(ctx.switchDeviceRates(line+'\tcandidate\n'+now).get(mac).source.includes('候选关联'));
assert(!ctx.switchDeviceRates(line+'\tconfirmed\n'+now).get(mac).source.includes('候选关联'));
