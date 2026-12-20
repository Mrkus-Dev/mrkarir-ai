(() => {
  const root=document.querySelector('[data-opsi]')
  if(!root || root.hidden)return
  const pref=()=>document.cookie.match(/(?:^|; *)__Host-pilihanIklan=(ya|tidak)(?:;|$)/)?.[1]
  const status=root.querySelector('[data-status]')
  if(navigator.globalPrivacyControl===true){root.hidden=true;return}
  if(pref())status.textContent=pref()==='ya'?'Iklan diizinkan di perangkat ini':'Iklan ditolak di perangkat ini'
  root.querySelectorAll('button').forEach(btn=>btn.addEventListener('click',()=>{
    document.cookie='__Host-pilihanIklan='+btn.value+'; Path=/; Secure; SameSite=Lax; Max-Age=7776000'
    if(pref()===btn.value)location.reload()
    else status.textContent='Pilihan belum dapat disimpan. Periksa pengaturan cookie.'
  }))
})()
