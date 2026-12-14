(() => {
 'use strict';
 const key='mrkarir-saved-v1'; let saved=new Set();
 try { const v=JSON.parse(localStorage.getItem(key)||'[]'); if(Array.isArray(v)) saved=new Set(v.filter(x=>typeof x==='string'&&x.startsWith('/')&&!x.startsWith('//')).slice(0,300)); } catch(_){}
 const cards=[...document.querySelectorAll('[data-card]')], filters=[...document.querySelectorAll('[data-filter]')], search=document.querySelector('#search'), more=document.querySelector('#load-more');
 let filter='all',limit=12;
 function update(){
  document.querySelectorAll('[data-save]').forEach(b=>{const on=saved.has(b.dataset.save);b.hidden=false;b.setAttribute('aria-pressed',String(on));b.textContent=on?'Tersimpan':'Simpan';});
  const count=document.querySelector('#saved-count');if(count)count.textContent=String(saved.size);
  const query=(search?.value||'').toLocaleLowerCase('id').trim();let matches=0,shown=0;
  cards.forEach(c=>{const ok=(filter==='all'||(filter==='saved'?saved.has(c.dataset.id):c.dataset.category===filter))&&c.dataset.search.includes(query);if(ok)matches++;c.hidden=!ok||matches>limit;if(!c.hidden)shown++;});
  const label=document.querySelector('#result-count');if(label&&cards.length)label.textContent=`${matches} artikel ditemukan · ${shown} ditampilkan`;
  const empty=document.querySelector('#empty');if(empty)empty.hidden=matches!==0;
  if(more)more.hidden=shown>=matches;
  filters.forEach(b=>{const on=b.dataset.filter===filter;b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on));});
 }
 document.querySelectorAll('[data-save]').forEach(b=>b.addEventListener('click',()=>{const id=b.dataset.save;if(saved.has(id))saved.delete(id);else saved.add(id);try{localStorage.setItem(key,JSON.stringify([...saved]));}catch(_){}update();}));
 filters.forEach(b=>b.addEventListener('click',()=>{filter=b.dataset.filter;limit=12;update();}));
 search?.addEventListener('input',()=>{limit=12;update();});more?.addEventListener('click',()=>{limit+=12;update();});
 document.querySelectorAll('[data-show-saved]').forEach(a=>a.addEventListener('click',()=>{if(cards.length&&search){filter='saved';search.value='';limit=12;update();}else{try{sessionStorage.setItem('mrkarir-open-saved','1');}catch(_){}}}));
 try{if(cards.length&&sessionStorage.getItem('mrkarir-open-saved')==='1'){filter='saved';sessionStorage.removeItem('mrkarir-open-saved');}}catch(_){}
 const tools=document.querySelector('#search-tools');if(tools)tools.hidden=false;update();
})();
