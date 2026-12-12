'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const s=fs.readFileSync(process.argv[2],'utf8'),a=s.indexOf('function logicalDeviceLabel(d)'),b=s.indexOf('function updateNetworkPanel',a);
assert(a>=0&&b>a);const ctx={};vm.createContext(ctx);vm.runInContext(s.slice(a,b),ctx);
assert.equal(ctx.logicalDeviceLabel({name:'lan',device:'eth0',l3:'eth0'}),'eth0');
assert.equal(ctx.logicalDeviceLabel({name:'wan',isWan:true,device:'eth1',l3:'pppoe-wan'}),'pppoe-wan / eth1');
assert.equal(ctx.logicalDeviceLabel({name:'wan2',isWan:true,device:'eth2',l3:'pppoe-wan2'}),'wan2 / pppoe-wan2 / eth2');
assert(s.includes("class:'tg-logical-device'"));assert(s.includes("class:'tgeek-down tgeek-if-down'"));assert(s.includes("class:'tgeek-up tgeek-if-up'"));
