/* Reuse the selected TGEEK Login image without touching its config. */
(function(){
 'use strict';
 const script=document.currentScript;
 const raw=script&&script.dataset.logo||'';
 const path=raw.startsWith('/www/')?raw.slice(4):raw;
 const fallback=/^\/luci-static\/tgeek-login\/uploads\/[A-Za-z0-9_.-]+\.(?:png|jpe?g|webp|svg)$/i.test(path)?path:'';
 const img=new Image();
 img.alt='TGEEK';img.className='tgeek-shared-brand';
 img.onload=function(){
  const brand=document.querySelector('body > header .brand');
  if(brand){brand.prepend(img);brand.classList.add('tgeek-has-shared-brand')}
  // Fit the same source artwork inside a square favicon without distortion.
  let href=img.src;
  try{
   const canvas=document.createElement('canvas');canvas.width=64;canvas.height=64;
   const ctx=canvas.getContext('2d'),scale=Math.min(64/img.naturalWidth,64/img.naturalHeight);
   const w=img.naturalWidth*scale,h=img.naturalHeight*scale;
   ctx.drawImage(img,(64-w)/2,(64-h)/2,w,h);href=canvas.toDataURL('image/png');
  }catch(e){}
  document.querySelectorAll('link[rel~="icon"]').forEach(link=>link.remove());
  const favicon=document.createElement('link');favicon.rel='icon';favicon.href=href;favicon.type=href.startsWith('data:')?'image/png':img.src.endsWith('.svg')?'image/svg+xml':'';
  document.head.appendChild(favicon);
 };
 img.onerror=function(){if(fallback&&img.getAttribute('src')!==fallback){img.src=fallback}else img.onerror=null};
 img.src='/luci-static/tgeek-ui-brand/logo.png?v='+Date.now();
})();
