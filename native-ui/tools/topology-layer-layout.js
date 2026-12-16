// Depth-first relationships are preserved; only display coordinates change.
 const pitch=cardWidth+24,levelStep=cardHeight+68,rowGap=cardHeight+42;
 const root=map.get('router'),positioned=new Map(),seen=new Set();
 const levels=[];
 let layer=[root];
 while(layer.length){
  const next=[];
  layer=layer.filter(n=>n&&!seen.has(n.id));
  if(!layer.length)break;
  for(const n of layer){seen.add(n.id);for(const c of children.get(n.id)||[])if(!seen.has(c.id))next.push(c);}
  levels.push(layer);layer=next;
 }
 // Only leaf endpoints can wrap. Keep network parents on the infrastructure row.
 const endpointKinds=new Set(['client','container','virtual','tunnel']);
 const isTerminal=n=>endpointKinds.has(n.kind)&&(n.kind==='client'||(!n.info?.pve_path&&
  !(typeof collapsedNodes!=='undefined'&&collapsedNodes?.has(n.id))))&&!(children.get(n.id)||[]).length&&n.info?.manual_icon!=='switch';
 const groupLayer=nodes=>{
  const groups=new Map();
  for(const n of nodes){const key=n.parent||'';if(!groups.has(key))groups.set(key,[]);groups.get(key).push(n);}
  return [...groups].map(([parent,kids])=>{
   const fixed=kids.filter(n=>!isTerminal(n)),leaves=kids.filter(isTerminal);
   return {parent,kids,fixed,leaves,min:Math.max(1,fixed.length+(leaves.length?1:0))};
  });
 };
 // Infrastructure at equal depth stays on one row. Grow the horizontal
 // canvas if those cards truly cannot fit; terminal-only groups may wrap.
 const groupsByDepth=levels.slice(1).map(groupLayer);
 const slots=Math.max(1,Math.floor((availableWidth-40)/pitch),...groupsByDepth.map(gs=>gs.reduce((sum,g)=>sum+g.min,0)));
 const canvas=slots*pitch,origin=20,center=i=>origin+(i+.5)*pitch;
 const rootX=origin+canvas/2;
 if(root)positioned.set(root.id,{...root,x:rootX,y:36+cardTop,zone:'main'});
 let y=36+levelStep,lastBottom=36+cardHeight;
 for(const groups of groupsByDepth){
  groups.sort((a,b)=>(positioned.get(a.parent)?.x||rootX)-(positioned.get(b.parent)?.x||rootX));
  // Reserve each parent's minimum footprint before growing any client row.
  let cursor=0,remaining=groups.reduce((sum,g)=>sum+g.min,0),maxRows=1;
  for(const g of groups){
   remaining-=g.min;
   g.anchor=((positioned.get(g.parent)?.x||rootX)-origin)/pitch-.5;
   const ideal=Math.round(g.anchor-(g.min-1)/2);
   g.left=Math.max(cursor,Math.min(slots-g.min-remaining,ideal));
   cursor=g.left+g.min;
   g.right=cursor-1;
  }
  // Claim the closest free adjacent slot. Never displace a sibling's anchor.
  for(;;){
   let best=null;
   groups.forEach((g,i)=>{
    if(g.right-g.left+1>=g.kids.length)return;
    const offer=(side,col)=>{
     const distance=Math.abs(col-g.anchor);
     if(!best||distance<best.distance)best={g,side,col,distance};
    };
    if(g.left>(groups[i-1]?.right??-1)+1)offer('left',g.left-1);
    if(g.right+1<(groups[i+1]?.left??slots))offer('right',g.right+1);
   });
   if(!best)break;
   best.g[best.side]=best.col;
  }
  // Separate overlapping horizontal runs. Route the inner bend first so
  // outer bends pass below neighboring stems and above their own children.
  const tracks=groups.map(g=>{
   const pad=g.kids.length>g.right-g.left+1?cardWidth/2+7:0;
   const x=positioned.get(g.parent)?.x??rootX;
   return {x,lo:Math.min(x,center(g.left)-pad),hi:Math.max(x,center(g.right)+pad),rank:0};
  });
  for(let i=0;i<tracks.length;i++){
   const a=tracks[i];
   for(let k=i-1;k>=0;k--){
    const b=tracks[k];
    if(a.lo>b.hi+6)break;
    if(a.lo<=b.x)a.rank=Math.max(a.rank,b.rank+1);
   }
  }
  for(let i=tracks.length-1;i>=0;i--){
   const a=tracks[i];
   for(let k=i+1;k<tracks.length;k++){
    const b=tracks[k];
    if(b.lo>a.hi+6)break;
    if(a.hi>=b.x)a.rank=Math.max(a.rank,b.rank+1);
   }
  }
  const trackTop=y-32;
  y+=Math.max(0,...tracks.map(t=>t.rank))*16;
  for(const [groupIndex,g] of groups.entries()){
   const p=positioned.get(g.parent),start=g.left;
   g.cols=g.right-start+1;
   const columns=Array.from({length:g.cols},(_,i)=>start+i);
   if(!g.fixed.length)columns.sort((a,b)=>Math.abs(a-g.anchor)-Math.abs(b-g.anchor));
   const ordered=g.cols===g.kids.length&&g.kids.some(n=>n.kind==='virtual'||n.kind==='tunnel')?g.kids:[...g.fixed,...g.leaves];
   const lane=g.anchor>(start+g.right)/2
    ?center(g.right)+cardWidth/2+7:center(start)-cardWidth/2-7;
   const rows=Math.ceil(ordered.length/g.cols);maxRows=Math.max(maxRows,rows);
   for(let i=0;i<ordered.length;i++){
    const item=ordered[i],row=Math.floor(i/g.cols),col=i%g.cols;
    const x=center(columns[col]),top=y+row*rowGap;
    const n={...item,x,y:top+cardTop,zone:'main'};
    if(p){
     const from=p.y+cardHeight-cardTop,join=top-21;
     const branchY=trackTop+tracks[groupIndex].rank*16;
     // Wrapped clients use a side lane, never a vertical line through a card.
     const bus=row?lane:x;
     n.edge='M '+p.x+' '+from+' V '+branchY+' H '+bus+(row?' V '+join+' H '+x:'')+' V '+top;
    }
    positioned.set(n.id,n);
   }
  }
  lastBottom=y+(maxRows-1)*rowGap+cardHeight;
  y=lastBottom+levelStep-cardHeight;
 }
 const tree={width:canvas,height:lastBottom-36};
