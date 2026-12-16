const fs=require('fs'),assert=require('assert'),vm=require('vm');
const src=fs.readFileSync(process.argv[2],'utf8');
const start=src.indexOf('const naturalNodeOrder='),end=src.indexOf('// Fit the arrangement',start);
assert(start>=0&&end>start);
const fixture=Array.from({length:11},(_,i)=>({id:'c'+i,parent:'ap',kind:'client',label:'Client '+i,info:{}}));
const nodes=[{id:'router',kind:'router',label:'Router',info:{}},{id:'ap',parent:'router',kind:'wifi',label:'AP',info:{}},...fixture];
const fn=vm.runInNewContext(src.slice(start,end)+'\nlayoutNodes',{Intl,projectNodes:x=>x,records:x=>Array.isArray(x)?x:[],arr:x=>Array.isArray(x)?x:[],cardWidth:150,cardHeight:90,cardTop:45,deviceIcons:{}});
const wide=fn(nodes,'',false,new Map(),1200,false,true),narrow=fn(nodes,'',false,new Map(),240,false,true);
const clients=x=>x.nodes.filter(n=>n.kind==='client');
assert.equal(clients(wide).length,11);assert.equal(clients(narrow).length,11);
assert(new Set(clients(wide).map(n=>n.x)).size>1);assert.equal(new Set(clients(narrow).map(n=>n.x)).size,1);
for(const n of clients(wide))assert.equal(n.parent,'ap');
assert(wide.height<narrow.height);
const panel=fs.readFileSync(process.argv[3],'utf8');assert(panel.includes('data-lan-totals'));assert(panel.includes('extra.querySelector'));
console.log('Responsive layout fixture passed');


 // Screenshot regression: LAN and WAN are peers; empty ports release their
 // downstream space to AP clients. Neighboring xe1 devices stay independent.
 const n=(id,parent,kind,info={},logical=[])=>({id,parent,kind,label:id,info,logical,state:'up'});
 const sample=[n('router',null,'hypervisor'),n('ow','router','vm_router'),n('vm101','router','vm'),n('lan','ow','interface',{role:'access'},['lan']),n('wan','ow','wan_group',{role:'uplink'}),n('docker','ow','docker_service'),n('nikki','ow','tunnel'),n('docker0','ow','interface'),n('wan6','wan','interface'),n('view:internet','wan6','upstream',{wan_sources:[]}),n('sw','lan','switch'),...['ge1','ge4','ge8','vlan1.1','xe1','xe3'].map(id=>n(id,'sw','switch_port')),...['vlan1','vlan2','vlan3'].map(id=>n(id,'sw','switch_vlan')),n('mx5300','ge4','wifi'),...Array.from({length:4},(_,i)=>n('wifi'+i,'mx5300','client')),...Array.from({length:3},(_,i)=>n('wired'+i,'xe1','client'))];
 const result=fn(sample,'',false,new Map(),2000,true,true,true);
 const get=id=>result.map.get(id);
 assert.equal(get('ow').y,get('vm101').y);
 assert.equal(new Set(['lan','wan','docker','nikki','docker0'].map(id=>get(id).y)).size,1,'router interfaces must share a row');
 assert.equal(new Set(['ge1','ge4','ge8','vlan1.1','xe1','xe3','vlan1','vlan2','vlan3'].map(id=>get(id).y)).size,1);
 assert.equal(new Set(Array.from({length:4},(_,i)=>get('wifi'+i).y)).size,1,'four AP clients must use the free horizontal slots');
 for(let i=0;i<result.nodes.length;i++)for(let j=i+1;j<result.nodes.length;j++){
  const a=result.nodes[i],b=result.nodes[j];
  assert(Math.abs(a.x-b.x)>=150||Math.abs(a.y-b.y)>=90,'overlapping nodes '+a.id+' '+b.id);
 }
 for(const node of result.nodes)if(node.parent)assert(get(node.parent).y<node.y,'parent must precede child '+node.id);
 const constrained=fn(sample,'',false,new Map(),420,true,true,true);
 for(let i=0;i<constrained.nodes.length;i++)for(let j=i+1;j<constrained.nodes.length;j++){
  const a=constrained.nodes[i],b=constrained.nodes[j];
  assert(Math.abs(a.x-b.x)>=150||Math.abs(a.y-b.y)>=90,'overlapping constrained nodes '+a.id+' '+b.id);
 }
 console.log('Same-level interfaces and free adjacent AP slots passed');
