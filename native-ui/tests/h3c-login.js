const assert=require('node:assert/strict');
const src=require('fs').readFileSync(require('path').join(__dirname,'../tools/wireless-classified.js'),'utf8');
const fn=Function(src.slice(src.indexOf('function magicLoginURL'),src.indexOf('const magicLogin='))+'return magicLoginURL')();
assert.equal(fn('192.168.5.5','443'),'https://192.168.5.5/router_password_mobile.asp');
assert.equal(fn('192.168.5.7','8443'),'https://192.168.5.7:8443/router_password_mobile.asp');
for(const ip of ['8.8.8.8','192.168.5.5@evil','192.168.5.300','010.0.0.1','127.0.0.1'])assert.equal(fn(ip,'443'),'');
for(const port of ['0','65536','443/abc'])assert.equal(fn('192.168.5.5',port),'');
