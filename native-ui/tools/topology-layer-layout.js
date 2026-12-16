// Depth-first relationships are preserved; only display coordinates change.
 const pitch=cardWidth+24,levelStep=cardHeight+36,rowGap=cardHeight+22;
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
 const isTerminal=n=>n.kind==='client'&&!(children.get(n.id)||[]).length&&n.info.manual_icon!=='switch';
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
  for(const g of groups)g.cols=g.min;
  let spare=slots-groups.reduce((sum,g)=>sum+g.cols,0);
  // Allocate only to branches that actually have descendants at this depth.
  // Empty neighboring ports do not reserve any downstream slots.
  while(spare>0){
   const candidates=groups.filter(g=>g.cols<g.kids.length);
   if(!candidates.length)break;
   candidates.sort((a,b)=>(b.kids.length/b.cols)-(a.kids.length/a.cols));
   candidates[0].cols++;spare--;
  }
  let cursor=0,remaining=groups.reduce((sum,g)=>sum+g.cols,0),maxRows=1;
  for(const g of groups){
   remaining-=g.cols;
   const p=positioned.get(g.parent),desired=Math.round(((p?.x||rootX)-origin)/pitch-g.cols/2);
   const start=Math.max(cursor,Math.min(slots-g.cols-remaining,desired));
   cursor=start+g.cols;
   const ordered=[...g.fixed,...g.leaves];
   const lane=center(start)-cardWidth/2-7;
   const rows=Math.ceil(ordered.length/g.cols);maxRows=Math.max(maxRows,rows);
   for(let i=0;i<ordered.length;i++){
    const item=ordered[i],row=Math.floor(i/g.cols),col=i%g.cols;
    const count=Math.min(g.cols,ordered.length-row*g.cols);
    const x=center(start+col+(g.cols-count)/2),top=y+row*rowGap;
    const n={...item,x,y:top+cardTop,zone:'main'};
    if(p){
     const from=p.y+cardHeight-cardTop,join=top-10;
     const branchY=Math.min(y-12,from+12);
     // Wrapped clients use a side lane, never a vertical line through a card.
     const bus=row?lane:p.x;
     n.edge='M '+p.x+' '+from+' V '+branchY+' H '+bus+' V '+join+' H '+x+' V '+top;
    }
    positioned.set(n.id,n);
   }
  }
  lastBottom=y+(maxRows-1)*rowGap+cardHeight;
  y=lastBottom+levelStep-cardHeight;
 }
 const tree={width:canvas,height:lastBottom-36};
