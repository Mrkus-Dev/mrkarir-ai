# Frontend publik MrKarir AI

Implementasi di `web/` adalah frontend statis Hugo yang dapat diterbitkan ke Cloudflare Pages. Backend PHP/SQLite dan pengujiannya pada root dipertahankan. Tidak ada PHP atau database yang termasuk output Pages.

## Konfigurasi Pages

| Pengaturan | Nilai |
| --- | --- |
| Repository | Mrkus-Dev/mrkarir-ai |
| Branch produksi | main |
| Root directory | web |
| Build command | bash build.sh |
| Output directory | public |
| Hugo | 0.172.3, checksum rilis resmi |
| Domain canonical | https://mrkarirai.web.id/ |

Git integration Pages menerbitkan perubahan main setelah build berhasil. Workflow `web-verify.yml` memeriksa build secara terpisah tanpa credentials deploy. GitHub checks tidak menjadi jaminan otomatis bahwa suatu fakta benar.

## Inventaris awal

- 100 panduan orisinal, masing-masing 165–202 kata termasuk heading dan rujukan.
- 10 kategori, masing-masing 10 artikel.
- 100 infografik SVG orisinal yang merangkum urutan langkah; bukan foto pihak ketiga.
- Pencarian lokal, filter, tombol tampilkan lebih banyak, simpanan localStorage.
- Halaman pengelola, kontak/koreksi, editorial, privasi, disclaimer, sumber bacaan dan kanal lowongan resmi.
- Sitemap, RSS, canonical, 404, security headers dan redirect www ke apex.

Konten adalah panduan ringkas; tidak ada lowongan palsu atau klaim semua program sedang terbuka. Naskah disusun dengan bantuan AI dan contoh latihan. `web/editorial/manifest.json` merekam inventaris serta hash isi.

## Proses editorial berikutnya

Edit `web/editorial/articles.tsv`, jalankan `python3 web/scripts/materialize-editorial.py` dari root, tinjau Markdown/infografik yang berubah, lalu build ulang. 100 artikel awal tetap diperiksa sebagai baseline manifest. Artikel tambahan dapat ditambahkan sebagai Markdown ber-frontmatter `guide=true`, `image`, dan `imageAlt` tanpa mengubah baseline menjadi jumlah tepat 100. Build tetap memeriksa URL, gambar, alt, dan keberadaan semua artikel. Jangan menonaktifkan pemeriksaan hanya agar build berhasil.

Untuk mencegah publikasi tanpa pemeriksaan, pekerjaan konten berikutnya sebaiknya diajukan lewat branch dan review. Tidak ada scheduler yang mengarang fakta, mengambil seluruh artikel orang lain, atau menerbitkan konten baru tanpa sumber.

## DNS

Nameserver yang ditampilkan zone Cloudflare pada saat penyiapan: hal.ns.cloudflare.com dan magali.ns.cloudflare.com. Rute web lama perlu diarahkan ke proyek Pages sebenarnya setelah deployment tersedia. Record MX, DKIM, dan SPF tidak termasuk perubahan frontend dan dipertahankan.

Status aktivasi aktual harus diperiksa pada Cloudflare dan lewat HTTPS publik; dokumen ini adalah konfigurasi, bukan bukti domain sudah aktif. Simpan nilai sebelum perubahan untuk rollback.

## Batas

n8n, Hermes, STB heartbeat, chat AI, lowongan live, AdSense, pembayaran dan penerbitan generatif berulang belum diaktifkan oleh frontend ini. Memasang frontend tidak mengaktifkan layanan tersebut secara otomatis.
