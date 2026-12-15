"""Check publication contracts, infographic validity, uniqueness and internal links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, re, xml.etree.ElementTree as ET
root=Path('public')
manifest=json.loads(Path('editorial/manifest.json').read_text())
assert manifest['count']==100
articles=manifest['articles'];assert len(articles)==100
assert all(n==10 for n in manifest['categories'].values()) and len(manifest['categories'])==10
for key in ['url','title','image','sha256']:
 assert len({a[key] for a in articles})==100, f'Duplicate {key}'
assert min(a['words'] for a in articles)>=155
for name in ['index.html','404.html','sitemap.xml','robots.txt','index.xml','index.json','_headers','_redirects','assets/site.css','assets/site.js','tentang/index.html','privasi/index.html','ketentuan/index.html', 'disclaimer/index.html', 'redaksi/index.html', 'riwayat/index.html', 'assets/theme.js','kontak/index.html','lowongan/index.html','sumber/index.html']:
 assert (root/name).is_file(),name
index=json.loads((root/'index.json').read_text());assert len(index)>=100
assert {a['url'] for a in articles}.issubset({i['url'] for i in index})
assert len({i['url'] for i in index})==len(index)
for item in index:
 assert (root/item['url'].lstrip('/')/'index.html').is_file(),item['url']
 assert item.get('image') and (root/item['image'].lstrip('/')).is_file(),item['url']
class Links(HTMLParser):
 def __init__(self):super().__init__();self.paths=[];self.images=[];self.ids=set();self.canonical=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.add(a['id'])
  if tag=='link' and a.get('rel')=='canonical':self.canonical=a.get('href')
  if tag=='img':self.images.append(a)
  for key in ['href','src']:
   url=a.get(key,'')
   if url.startswith('/') and not url.startswith('//'):self.paths.append(unquote(urlsplit(url).path).lstrip('/'))
parsers={};pages=list(root.rglob('*.html'))
for p in pages:
 text=p.read_text();assert '<title>' in text,p
 parser=Links();parser.feed(text);parsers[p]=parser
 assert parser.canonical and parser.canonical.startswith('https://'),p
 for path in parser.paths:
  target=root/path
  assert target.is_file() or (target/'index.html').is_file(),(p,path)
 for img in parser.images:assert 'alt' in img and img.get('width') and img.get('height'),(p,img)
for item in index:
 parser=parsers[root/item['url'].strip('/')/'index.html']
 assert any(i.get('src')==item['image'] and i.get('alt') for i in parser.images),item['url']
for a in articles:
 path=root/a['url'].strip('/')/'index.html';assert path.is_file(),a['url']
 parser=parsers[path]
 assert any(i.get('src')==a['image'] and i.get('alt') for i in parser.images),a['url']
 ET.parse(root/a['image'].lstrip('/'))
 text=path.read_text();assert 'Contoh latihan' in text and 'Coba sekarang' in text,a['url']
 assert 'JobPosting' not in text
assert not list(root.rglob('*.php'))
assert not list(root.rglob('*.sqlite*'))
assert not list(root.rglob('.env*'))
print(f'PASS: {len(pages)} HTML pages, {len(index)} articles, original 100 SVGs and 10 categories preserved, images/links/canonical/output isolation valid.')

# Validate the actual crawler output, not just the presence of files.
base = parsers[root/'index.html'].canonical
assert base.endswith('/'), ('Invalid homepage canonical', base)
production = base == 'https://mrkarirai.web.id/'
ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
sitemap = ET.parse(root/'sitemap.xml')
locations = [node.text for node in sitemap.findall('s:url/s:loc', ns)]
assert locations, 'Empty or invalid sitemap'
assert len(locations) == len(set(locations)), 'Duplicate sitemap URLs'
expected = {base.rstrip('/') + a['url'] for a in articles}
assert expected.issubset(set(locations)), ('Missing article URLs', sorted(expected - set(locations)))
for a in articles:
 path = root/a['url'].strip('/')/'index.html'
 assert parsers[path].canonical == base.rstrip('/') + a['url'], ('Incorrect article canonical', a['url'])
assert all(url and url.startswith(base) for url in locations), 'Unexpected sitemap host'
robots = {line.strip() for line in (root/'robots.txt').read_text().splitlines() if line.strip()}
assert 'User-agent: *' in robots
if production:
 assert 'Allow: /' in robots and 'Disallow: /' not in robots, 'Production blocked by robots.txt'
 assert 'Sitemap: ' + base + 'sitemap.xml' in robots, 'Missing production sitemap directive'
else:
 assert 'Disallow: /' in robots, 'Preview crawler restriction missing'
print('PASS: sitemap article coverage, canonical URLs and robots directives.')
