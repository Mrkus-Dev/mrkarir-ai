+++
title = "Memahami CSV sebelum mengimpor data kerja"
description = "CSV menyimpan data berbentuk teks dengan aturan pemisah dan kutip."
date = 2026-12-15T00:00:00+07:00
guide = true
categoryLabel = "Kerja digital"
image = "/images/belajar-csv.svg"
imageAlt = "Infografik tiga langkah: Periksa format; Uji nilai khusus; Validasi hasil impor"
editorial = 'Panduan orisinal; disusun dengan bantuan AI'
+++
CSV menyimpan data berbentuk teks dengan aturan pemisah dan kutip. Tampilan tabel yang benar di satu aplikasi belum menjamin file akan dibaca sama oleh aplikasi lain.

## 1. Periksa format

Ketahui pemisah, encoding, dan keberadaan baris judul. Jangan mengandalkan ekstensi file saja untuk menyimpulkan struktur isinya.

## 2. Uji nilai khusus

Gunakan contoh nama yang mengandung koma, kode dengan nol depan, dan teks non-ASCII. Periksa apakah setiap nilai tetap berada pada kolom yang tepat.

## 3. Validasi hasil impor

Bandingkan jumlah baris, kolom, dan beberapa nilai dengan sumber. Jangan menimpa file asli sebelum hasilnya benar-benar diperiksa.

## Contoh latihan

Data latihan yang berisi nama barang Kotak, besar memerlukan penanganan kutip agar koma tidak dianggap pemisah kolom baru. Gunakan parser CSV aplikasi atau bahasa pemrograman.

## Hal yang perlu dihindari

Memisahkan setiap baris hanya berdasarkan koma dapat gagal pada data yang memiliki tanda kutip atau pemisah di dalam nilai.

## Coba sekarang

Buat file contoh kecil dengan nilai khusus. Impor melalui pengaturan aplikasi dan catat pilihan yang menghasilkan data konsisten.

## Bacaan terkait

[Python — CSV file reading and writing](https://docs.python.org/3/library/csv.html). Rujukan ini melengkapi topik; contoh dan latihan pada artikel merupakan susunan orisinal MrKarir AI. Tautan bukan tanda afiliasi atau jaminan hasil.
