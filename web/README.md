# MrKarir AI — frontend publik

Frontend Hugo di direktori `web/`, terpisah dari MVP PHP pada root repository. Build output lokal `web/public/`, sehingga source PHP dan data SQLite tidak terunggah ke Pages.

## Build

Linux amd64/arm64, Python 3 dan Bash:

```bash
cd web
bash build.sh
```

Cloudflare Pages: repository `Mrkus-Dev/mrkarir-ai`, branch `main`, root directory **web**, build command **bash build.sh**, output **public**. Hugo 0.172.3 dipin dan diverifikasi checksum rilis resmi.

## Konten

100 panduan orisinal dalam 10 kategori, 100 infografik SVG, sumber terkait, pencarian, filter, muat lebih banyak, simpanan lokal, sitemap, RSS, halaman editorial/legal, 404 dan headers keamanan.

`editorial/articles.tsv` berisi naskah terstruktur. `scripts/materialize-editorial.py` membuat Markdown dan infografik; jalankan saat rekaman editorial berubah, lalu periksa hasil. `editorial/manifest.json` mencatat jumlah, kategori, gambar dan hash konten.

Ini bukan crawler atau generator artikel tanpa pengawasan. Git integration mempublikasikan perubahan main setelah build lolos. Konten adalah panduan ringkas, bukan lowongan fiktif atau jaminan hasil kerja. Gambar adalah infografik, bukan foto.

## Batas

Frontend ini tidak menjalankan PHP/API SQLite lama, tidak mengumpulkan CV, dan tidak mengaktifkan chat AI, n8n, Hermes, pembayaran, atau AdSense. Jangan mengklaim fitur tersebut aktif sampai integrasi tersendiri diuji. Backend root dan workflow pengujiannya tetap dipertahankan.
