"""Render the reviewed original editorial records and exact SVG step diagrams.
No LLM calls, scraping, external images, credentials or invented live opportunities.
"""
from pathlib import Path
from html import escape
from collections import Counter
import csv, json, re, textwrap, hashlib, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
 'cv':('CV & profil','Menyiapkan CV yang relevan, jujur, dan mudah ditinjau.'),
 'lamaran':('Surat lamaran','Menyusun surat, email, berkas, dan proses pengiriman lamaran.'),
 'wawancara':('Wawancara','Melatih jawaban berbasis pengalaman dan memahami proses wawancara.'),
 'cari-kerja':('Cari kerja','Menata pencarian, memeriksa sumber, dan memilih langkah berikutnya.'),
 'keamanan':('Lamaran aman','Mengenali permintaan berisiko dan menjaga informasi pribadi.'),
 'administrasi':('Administrasi','Latihan pencatatan, spreadsheet, pengarsipan, dan laporan kerja.'),
 'digital':('Kerja digital','Belajar proyek web, pengelolaan kode, dan rancangan otomasi.'),
 'logistik':('Logistik','Panduan pencatatan dan komunikasi operasional dengan data latihan.'),
 'belajar':('Belajar skill','Memilih latihan, menguji pemahaman, dan mendokumentasikan hasil.'),
 'karier':('Dunia kerja','Menyiapkan komunikasi, kebiasaan kerja, dan pengembangan kemampuan.')
}
SOURCES = {
 'resume':('National Careers Service — Cara menulis CV','https://nationalcareers.service.gov.uk/careers-advice/cv-sections'),
 'letter':('National Careers Service — Menyusun surat lamaran','https://nationalcareers.service.gov.uk/careers-advice/covering-letter'),
 'interview':('National Careers Service — Persiapan wawancara','https://nationalcareers.service.gov.uk/careers-advice/interview-advice/interview-advice'),
 'virtual':('National Careers Service — Wawancara video','https://nationalcareers.service.gov.uk/careers-advice/how-to-do-well-in-video-interviews/'),
 'kemnaker':('Kemnaker — Cegah loker palsu','https://www.kemnaker.go.id/news/detail/cegah-loker-palsu-kemnaker-minta-masyarakat-pastikan-legalitas-perusahaan'),
 'ftc':('FTC — Job scams','https://consumer.ftc.gov/articles/job-scams'),
 'task':('FTC — Task scams','https://consumer.ftc.gov/consumer-alerts/2025/08/how-spot-avoid-task-scams'),
 'mfa':('Google Account Help — Verifikasi dua langkah','https://support.google.com/accounts/answer/185839'),
 'excel':('Microsoft — Basic tasks in Excel','https://support.microsoft.com/en-us/excel/basic-tasks-in-excel'),
 'sum':('Microsoft — SUM function','https://support.microsoft.com/en-us/excel/functions/sum-function'),
 'sort':('Microsoft — Sort data in a range or table','https://support.microsoft.com/en-us/excel/sort-data-in-a-range-or-table-in-excel'),
 'filter':('Microsoft — Filter data in a range or table','https://support.microsoft.com/en-us/excel/get-started/filter-data-in-a-range-or-table-in-excel'),
 'html':('MDN — Your first website','https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Your_first_website'),
 'css':('MDN — Getting started with CSS','https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics/Getting_started'),
 'readme':('GitHub Docs — About README files','https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes'),
 'git':('GitHub Docs — Hello World','https://docs.github.com/en/get-started/using-github/hello-world'),
 'python':('Python — Tutorial','https://docs.python.org/3/tutorial/'),
 'csv':('Python — CSV file reading and writing','https://docs.python.org/3/library/csv.html'),
 'n8n':('n8n — Build your first workflow','https://docs.n8n.io/build-your-first-workflow.md'),
 'gs1':('GS1 — Barcodes and GTIN','https://support.gs1.org/support/solutions/articles/43000734104-which-barcodes-are-used-to-represent-gtins-'),
 'skill':('Kemnaker — Skillhub','https://skillhub.kemnaker.go.id/')
}
DEFAULT_SOURCE={'cv':'resume','lamaran':'letter','wawancara':'interview','cari-kerja':'kemnaker','keamanan':'kemnaker','administrasi':'excel','digital':'html','logistik':None,'belajar':None,'karier':None}
OVERRIDES={'persiapan-wawancara-video':'virtual','tugas-online-deposit':'task','menilai-kerja-remote':'ftc','otp-untuk-pelamar':'mfa','akun-email-lamaran':'mfa','rumus-sum-dasar':'sum','sort-tanpa-merusak-data':'sort','filter-data-untuk-pemeriksaan':'filter','css-untuk-keterbacaan':'css','readme-proyek':'readme','commit-yang-jelas':'git','branch-dan-review':'git','skrip-python-untuk-rekap':'python','belajar-csv':'csv','rancangan-workflow-n8n':'n8n','portofolio-otomasi':'n8n','label-barcode-dan-data':'gs1','memilih-pelatihan-vokasi':'skill'}

def quoted(text): return json.dumps(text,ensure_ascii=False)
def svg_text(text,x,y,size,color,width,weight=500,max_lines=4):
 lines=textwrap.wrap(text,width=width,break_long_words=False,break_on_hyphens=False)
 if len(lines)>max_lines: raise ValueError(f'Text overflows diagram: {text}')
 return ''.join(f'<text x="{x}" y="{y+i*size*1.3}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(line)}</text>' for i,line in enumerate(lines))

def infographic(title,label,steps,slug):
 colors=['#dbeafe','#dcfce7','#ffedd5']; acc=['#1e40af','#166534','#9a3412']
 diagram=f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape("Urutan: "+"; ".join(s[0] for s in steps))}</desc><rect width="1200" height="675" fill="#f4f7fc"/><rect width="1200" height="12" fill="#12325b"/><rect x="56" y="48" width="180" height="32" rx="16" fill="#12325b"/><text x="74" y="70" fill="white" font-family="Arial,sans-serif" font-size="16">MRKARIR AI</text>'
 diagram+=svg_text(label.upper(),265,70,16,'#53647a',65,600,1)
 diagram+=svg_text(title,56,145,42,'#12325b',47,700,3)
 for i,(head,body) in enumerate(steps):
  x=56+i*366
  diagram+=f'<rect x="{x}" y="335" width="344" height="220" rx="18" fill="{colors[i]}"/><circle cx="{x+34}" cy="370" r="17" fill="{acc[i]}"/><text x="{x+29}" y="376" fill="white" font-family="Arial,sans-serif" font-size="16">{i+1}</text>'
  diagram+=svg_text(head,x+22,421,25,acc[i],22,700,3)
 diagram+='<line x1="56" y1="598" x2="1144" y2="598" stroke="#ccd5e2"/><text x="56" y="633" font-family="Arial,sans-serif" font-size="19" fill="#53647a">Infografik ringkasan · Baca konteks dan contoh di artikel</text><text x="920" y="633" font-family="Arial,sans-serif" font-size="19" fill="#12325b">mrkarirai.web.id</text></svg>'
 ET.fromstring(diagram)
 path=ROOT/'static'/'images'/(slug+'.svg');path.parent.mkdir(parents=True,exist_ok=True);path.write_text(diagram)
 return '/images/'+slug+'.svg'

rows=list(csv.reader((ROOT/'editorial/articles.tsv').open(),delimiter='|'))
assert len(rows)==100, len(rows)
assert all(len(r)==10 for r in rows),[(i,len(r)) for i,r in enumerate(rows) if len(r)!=10]
seen=set();manifest=[]
for i,row in enumerate(rows):
 cat,slug,title,intro,a,b,c,example,pitfall,task=row
 assert cat in CATEGORIES
 assert re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',slug),slug
 assert slug not in seen;seen.add(slug)
 steps=[x.split('::',1) for x in (a,b,c)];assert all(len(s)==2 for s in steps)
 label=CATEGORIES[cat][0]
 image=infographic(title,label,steps,slug)
 parts=[intro]
 for n,(head,body) in enumerate(steps,1): parts.append(f'## {n}. {head}\n\n{body}')
 parts += [f'## Contoh latihan\n\n{example}',f'## Hal yang perlu dihindari\n\n{pitfall}',f'## Coba sekarang\n\n{task}']
 key=OVERRIDES.get(slug,DEFAULT_SOURCE[cat]);refs=[]
 if key:
  name,url=SOURCES[key];refs=[{'name':name,'url':url}]
  parts.append(f'## Bacaan terkait\n\n[{name}]({url}). Rujukan ini melengkapi topik; contoh dan latihan pada artikel merupakan susunan orisinal MrKarir AI. Tautan bukan tanda afiliasi atau jaminan hasil.')
 else:
  parts.append('## Lingkup panduan\n\nArtikel ini merupakan panduan latihan dan komunikasi kerja yang disusun untuk MrKarir AI. Contoh bersifat ilustratif; prosedur dan kewenangan di tempat kerja tetap mengikuti ketentuan organisasi masing-masing.')
 body='\n\n'.join(parts)+'\n'
 words=len(re.findall(r'\S+',body));assert words>=155,(slug,words)
 path=ROOT/'content'/cat/(slug+'.md');path.parent.mkdir(parents=True,exist_ok=True)
 desc=intro.split('. ')[0]+'.'
 front=f'''+++\ntitle = {quoted(title)}\ndescription = {quoted(desc)}\ndate = 2026-12-15T00:00:00+07:00\nguide = true\ncategoryLabel = {quoted(label)}\nimage = {quoted(image)}\nimageAlt = {quoted('Infografik tiga langkah: '+ '; '.join(s[0] for s in steps))}\neditorial = 'Panduan orisinal; disusun dengan bantuan AI'\n+++\n'''
 path.write_text(front+body)
 manifest.append({'url':f'/{cat}/{slug}/','title':title,'category':cat,'words':words,'image':image,'sha256':hashlib.sha256(body.encode()).hexdigest(),'references':refs})
for cat,(label,desc) in CATEGORIES.items():
 (ROOT/'content'/cat/'_index.md').write_text(f'+++\ntitle = {quoted(label)}\n+++\n{desc}\n')
(ROOT/'editorial/manifest.json').write_text(json.dumps({'publication_date':'2026-12-15','count':len(manifest),'categories':dict(Counter(x['category'] for x in manifest)),'articles':manifest},ensure_ascii=False,indent=2)+'\n')
print(f'Created {len(manifest)} original guides and SVG infographics; words min={min(x["words"] for x in manifest)}, max={max(x["words"] for x in manifest)}.')
