"""Produce closed, stable same-site shortcuts for every article in the Hugo index."""
from pathlib import Path
import hashlib,json,re
out=Path('public')
links={}
for item in json.loads((out/'index.json').read_text(encoding='utf8')):
    url=item['url']
    assert re.fullmatch(r'/[a-z0-9-]+/[a-z0-9-]+/',url)
    alias={'/administrasi/cek-nomor-surat-countif/':'surat','/usaha/rekap-pesanan-sumif/':'dapur'}.get(url,hashlib.sha256(url.encode()).hexdigest()[:8])
    assert alias not in links
    links[alias]=url
base=Path('static/_redirects')
(out/'_redirects').write_text((base.read_text('utf8') if base.exists() else '')+'\n'+''.join(f'/s/{a} {u} 302\n' for a,u in sorted(links.items())),encoding='utf8')
print(len(links),'shortcuts')
