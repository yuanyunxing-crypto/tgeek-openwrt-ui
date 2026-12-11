(function(){
 'use strict';
 const script=document.currentScript;
 const version=script&&script.dataset.version;
 function render(){
  const footer=document.querySelector('body > footer');
  if(!footer||footer.querySelector('.tgeek-footer-signature'))return;
  const row=document.createElement('div');row.className='tgeek-footer-signature';
  const brand=document.createElement('a');brand.className='tgeek-footer-brand';brand.href='https://www.tgeektech.com/';brand.target='_blank';brand.rel='noopener noreferrer';brand.textContent='TGEEK · 钛极生活';
  row.appendChild(brand);
  if(version){const label=document.createElement('span');label.className='tgeek-footer-version';label.textContent='TGEEK UI V'+version;row.appendChild(label)}
  footer.prepend(row);
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',render,{once:true});else render();
})();
