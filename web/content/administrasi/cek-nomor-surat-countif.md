{
  "title": "Cara memeriksa nomor surat ganda dengan COUNTIF",
  "description": "Latih pemeriksaan register surat di Google Sheets. Unduh lima baris contoh dan bedakan pengiriman ke dua bagian dari kesalahan input.",
  "date": "2026-12-21T02:00:00+07:00",
  "guide": true,
  "categoryLabel": "Administrasi",
  "image": "/images/editorial/computer-1.webp",
  "imageAlt": "Laptop, tetikus, dan ponsel di atas meja",
  "photo": {
    "src": "/images/editorial/computer-1.webp",
    "alt": "Laptop, tetikus, dan ponsel di atas meja",
    "caption": "Laptop, tetikus, dan ponsel di atas meja.",
    "file": "Computer mouse laptop and phone on a desk.jpg",
    "width": 840,
    "height": 473,
    "creator": "Enoch Leung",
    "license": "CC BY-SA 2.0",
    "licenseurl": "https://creativecommons.org/licenses/by-sa/2.0",
    "source": "https://commons.wikimedia.org/wiki/File:Computer_mouse_laptop_and_phone_on_a_desk.jpg",
    "dateoriginal": "2017-12-05 11:18",
    "modified": "Ukuran diubah dan disimpan sebagai WebP."
  },
  "assisted": true
}

Satu nomor surat muncul dua kali dalam rekap. Apakah staf memasukkan data dua kali, atau surat yang sama memang dikirim ke dua bagian? Sebelum menghapus baris, tentukan dulu apa yang diwakili satu baris. Keputusan kecil ini mengubah cara kita membaca hasil COUNTIF di Google Sheets.

## Coba dengan lima surat

Buka [berkas latihan CSV](/latihan/register-surat.csv) di lembar kosong. Kolom A berisi nomor surat dan kolom B berisi tujuan. Urutan nomornya SR-01, SR-02, SR-03, SR-02, dan SR-04. Dua entri SR-02 ditujukan ke bagian yang berbeda.

Ketik **Frekuensi** di C1. Di C2 masukkan rumus berikut, lalu salin sampai C6.

`=COUNTIF($A$2:$A$6;A2)`

Tanda dolar menjaga agar kelima nomor tetap ikut diperiksa ketika rumus disalin. Bagian terakhir, A2, bergeser mengikuti baris. Jika lembar kerja memakai koma sebagai pemisah argumen, ganti titik koma dengan koma.

## Baca kedua hasil yang bernilai dua

Hasil dari atas ke bawah seharusnya **1, 2, 1, 2, 1**. Angka dua pada baris 3 dan 5 menunjukkan satu nomor yang muncul berulang. Menghitung kedua sel sebagai dua kesalahan akan membuat laporanmu keliru.

Dalam daftar pengiriman per bagian, kedua baris SR-02 masih berguna. Dalam daftar induk surat, kamu mungkin memerlukan satu baris dan catatan terpisah mengenai kedua tujuan. Periksa dokumen asal dan tanyakan aturan daftar kepada penanggung jawab sebelum mengubah data kerja.

## Coba sekarang

Di salinan latihan, ganti SR-04 menjadi sr-02. Tiga baris kini bernilai tiga karena COUNTIF mengabaikan perbedaan huruf besar dan kecil. Jika kode organisasimu membedakan keduanya, catat keterbatasan itu sebelum menyerahkan rekap.

Untuk menindaklanjuti hasilnya, [saring kolom frekuensi](/administrasi/filter-data-untuk-pemeriksaan/) dan tulis alasan singkat di samping setiap nomor yang diperiksa.

## Rujukan

[Bantuan Google Sheets tentang COUNTIF](https://support.google.com/docs/answer/3093480?hl=id) menjelaskan rentang, kriteria, dan perilaku huruf besar serta kecil. Register dan contoh keputusan di atas merupakan latihan redaksi dengan data rekaan.

