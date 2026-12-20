// Only article sections are routed here. A declined or absent choice never loads advertising.
export async function onRequest({request,next}) {
  const host=new URL(request.url).hostname
  const res=await next()
  if(!['mrkarirai.web.id','peluangku.web.id'].includes(host)||request.cf?.country!=='ID'||request.method!=='GET'||res.status!==200||!(res.headers.get('content-type')||'').includes('text/html'))return res
  const ok=/(?:^|; *)__Host-pilihanIklan=ya(?:;|$)/.test(request.headers.get('cookie')||'') && request.headers.get('Sec-GPC')!=='1'
  const copy=new Response(res.body,res)
  copy.headers.set('Cache-Control','private, no-store')
  for(const k of ['ETag','content-length','last-modified'])copy.headers.delete(k)
  copy.headers.set('X-Content-Type-Options','nosniff')
  copy.headers.set('Referrer-Policy','strict-origin-when-cross-origin')
  copy.headers.set('X-Frame-Options','DENY')
  copy.headers.set('Permissions-Policy','camera=(), microphone=(), geolocation=()')
  const rewrite=new HTMLRewriter().on('[data-opsi]',{element(el){el.removeAttribute('hidden')}})
  if(!ok) {
    copy.headers.set('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; font-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'")
    return rewrite.transform(copy)
  }
  const nonce=crypto.randomUUID().replaceAll('-','')
  copy.headers.set('Content-Security-Policy', "script-src 'nonce-"+nonce+"' 'strict-dynamic'; style-src 'self' 'unsafe-inline' https:; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests")
  let article=false
  return rewrite.on('script',{element(el){
    if(el.getAttribute('type')==='application/ld+json')article=true
    if(['/assets/site.js','/assets/theme.js','/assets/pilihan.js'].includes((el.getAttribute('src')||'').split('?')[0]) || el.getAttribute('type')==='application/ld+json') el.setAttribute('nonce',nonce)
  }}).on('head',{element(el){el.onEndTag(tag=>{
    if(article) tag.before('<script async nonce="'+nonce+'" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8443638076744597" crossorigin="anonymous"></script>',{html:true})
  })}}).transform(copy)
}
