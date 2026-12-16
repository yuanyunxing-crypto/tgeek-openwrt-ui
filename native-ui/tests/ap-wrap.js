const assert=require('node:assert/strict'),fs=require('node:fs');
const layout=new Function('map','children','availableWidth','cardWidth','cardHeight','cardTop',
 fs.readFileSync(__dirname+'/../tools/topology-layer-layout.js','utf8')+'\nreturn positioned;');
for(const slots of [2,3,6,9,12,18]){
 for(const counts of [[32,32],[1,50],[50,1],[7,11],[0,8],[25,23,21]]){
  const map=new Map(),children=new Map();
  function add(id,kind,parent){
   const n={id,kind,parent,info:{}};
   map.set(id,n);
   if(!children.has(parent))children.set(parent,[]);
   children.get(parent).push(n);
  }
  add('router','router');
  add('lan','interface','router');
  add('sw','switch','lan');
  counts.forEach((count,i)=>{
   add('port'+i,'switch_port','sw');
   add('ap'+i,'wifi','port'+i);
   for(let k=0;k<count;k++)add(i+'-'+k,'client','ap'+i);
  });
  const out=layout(map,children,slots*160+40,136,72,36);
  assert.equal(out.size,map.size);
  let right=-Infinity;
  counts.forEach((count,i)=>{
   const ap=out.get('ap'+i),xs=[],rows=new Set();
   for(let k=0;k<count;k++){
    const n=out.get(i+'-'+k);
    assert.equal(n.parent,ap.id);
    assert(n.x>right);
    if(!rows.has(n.y))assert.equal(n.x,ap.x);
    rows.add(n.y);xs.push(n.x);
    assert(n.edge.startsWith('M '+ap.x+' '));
    if(k===1&&counts.length===2&&counts.every(Boolean)&&slots>=6)
     assert(i===0?n.x<ap.x:n.x>ap.x);
   }
   if(count)right=Math.max(...xs);
  });
  const nodes=[...out.values()];
  for(const a of nodes)for(const b of nodes)if(a!==b){
   assert(Math.abs(a.x-b.x)>=136||Math.abs(a.y-b.y)>=72);
   if(!a.edge)continue;
   const parts=a.edge.split(' ');
   let x=+parts[1],y=+parts[2];
   for(let k=3;k<parts.length;k+=2){
    const v=+parts[k+1],nx=parts[k]==='H'?v:x,ny=parts[k]==='V'?v:y;
    assert(Math.max(x,nx)<=b.x-68||Math.min(x,nx)>=b.x+68||
           Math.max(y,ny)<=b.y-36||Math.min(y,ny)>=b.y+36);
    x=nx;y=ny;
   }
  }
 }
}
// An active wired port next to both APs owns its column.
for(const side of [0,2]){
 const root={id:'router'},map=new Map([['router',root]]),children=new Map();
 const parents=[0,1,2].map(i=>({id:'p'+i,parent:'router',kind:i===side?'switch_port':'wifi'}));
 children.set('router',parents);
 parents.forEach((p,i)=>{
  map.set(p.id,p);
  children.set(p.id,Array.from({length:i===side?1:17},(_,k)=>({
   id:i+'-'+k,parent:p.id,kind:i===side?'switch':'client'
  })));
 });
 const out=layout(map,children,1640,136,72,36);
 for(let i=0;i<3;i++)assert.equal(out.get(i+'-0').x,out.get('p'+i).x);
 for(let k=0;k<17;k++)assert.equal(out.get('1-'+k).x,out.get('p1').x);
}
// Reproduce adjacent bridge and host networks, including the occupied LAN side.
for(const kind of ['container','virtual','tunnel']){
 for(const slots of [7,10,16]){
  const map=new Map(), children=new Map();
  function add(id,kind,parent){
   const n={id,kind,parent,info:{}};
   map.set(id,n);
   if(!children.has(parent))children.set(parent,[]);
   children.get(parent).push(n);
  }
  add('router','router');
  for(const id of ['lan','wan','docker','nikki','br'])add(id,id==='docker'?'docker_service':'interface','router');
  add('sw','switch','lan');add('internet','upstream','wan');
  for(const id of ['answer-net','bridge','host','none'])add(id,'docker_network','docker');
  for(let i=0;i<5;i++)add('wired'+i,i<2?'wifi':'client','sw');
  if(slots===10)add('busy',kind,'answer-net');
  add('login',kind,'bridge');add('answer',kind,'bridge');add('emby',kind,'host');
  const out=layout(map,children,slots*160+40,136,72,36);
  for(const [id,parent] of [['login','bridge'],['emby','host']]){
   assert.equal(out.get(id).x,out.get(parent).x);
   assert.equal(out.get(id).parent,parent);
  }
  assert(out.get('answer').x<out.get('host').x);
  if(slots===10)assert(out.get('answer').y>out.get('login').y);
  if(slots===16)assert(out.get('answer').x<out.get('bridge').x);
 }
}
console.log('47 topology fixtures passed');
