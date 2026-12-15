# MRKX AI Control

Aplikasi Android native dengan paket `id.mrkx.aicontrol`. Build awal memeriksa koneksi ke dashboard HTTPS dan situs publik. Login dashboard dibuka di browser perangkat agar Cloudflare Access menangani autentikasi, jika tersedia. Aplikasi menyimpan alamat dashboard yang dapat diubah.

Build memerlukan JDK 17, Gradle 8.9, Android SDK 35, dan SDK Build Tools 35.0.0. Jalankan `gradle assembleDebug lintDebug` dari folder ini. Workflow GitHub Actions menguji paket dan tanda tangan APK debug, lalu menyediakan APK dan checksum sebagai artefak.

Tampilan status dashboard saat ini memakai respons HTTP. Integrasi task, agent, n8n, Hermes, telemetri dan backup menunggu API dashboard yang dapat diakses pengguna terautentikasi.
