const assert=require('node:assert/strict'),fs=require('node:fs');
const source=fs.readFileSync(process.argv[2],'utf8');
const {projectNodes,layoutNodes}=Function(source.split('return baseclass.extend')[0]+';return {projectNodes,layoutNodes}')();
for(const guest of [false,true])for(const count of [1,2]){
 const owner=guest?'vm':'router';
 const rows=[{id:'router',kind:guest?'hypervisor':'router',label:'root',info:{openwrt_node:owner}}];
 if(guest)rows.push({id:owner,parent:'router',kind:'vm_router',label:'OpenWrt',info:{}});
 for(let i=1;i<=count;i++)rows.push({id:'w'+i,parent:owner,kind:'interface',device:'eth'+i,label:'WAN'+i,logical:i===1?['wan','wan_6']:['wan2'],info:{pve_local:guest,role:guest&&i===2?undefined:'uplink',pve_mappings:[{net:'net'+i,device:'eth'+i}],internet_links:[{device:'pppoe-'+i}]}});
 const nodes=layoutNodes(rows,'',false,new Map(),1200,true,true).nodes;
 assert(!nodes.some(n=>n.kind==='wan_group'));
 assert.equal(nodes.filter(n=>n.kind==='upstream').length,count);
 for(const w of rows.filter(r=>r.device)){
  const card=nodes.find(n=>n.id===w.id);
  assert.equal(card.parent,owner);
  assert.deepEqual(card.info.pve_mappings,w.info.pve_mappings);
  assert.deepEqual(nodes.find(n=>n.kind==='upstream'&&n.parent===w.id).info.internet_links,w.info.internet_links);
 }
 const physical=projectNodes(rows,false);
 assert(!physical.some(n=>n.kind==='upstream'));
 for(const w of rows.filter(r=>r.device))assert.equal(physical.find(n=>n.id===w.id).parent,w.parent);
 const port={id:'if:eth9',kind:'port',device:'eth9',parent:'router',label:'eth9',info:{physical:true,port_roles:['uplink']}};
 const ports=projectNodes([...rows,port],false);
 assert.equal(ports.filter(n=>n.kind==='upstream'&&n.parent===port.id).length,1);
 const collapsed=layoutNodes(rows,'',false,new Map(),1200,true,true,false,new Set(['w1']));
 assert(!collapsed.nodes.some(n=>n.kind==='upstream'&&n.parent==='w1'));
 assert.equal(collapsed.nodes.filter(n=>n.kind==='upstream').length,count-1);
}
