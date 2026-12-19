---
name: "naskah-konten-produk"
description: "Riset smartphone dari web dan sumber kredibel, lalu susun naskah konten video pendek (Hook, Inti, Penutup, CTA) dengan pilihan berkode A-Z. Pakai saat diminta riset HP atau bikin naskah konten HP."
---

# Naskah Konten Smartphone

Cara pakai: `/naskah-konten-produk <nama HP>`
Contoh: `/naskah-konten-produk Samsung Galaxy S25 Ultra`, `/naskah-konten-produk Infinix GT 30 Pro`

Skill ini khusus smartphone. Kalau yang diminta bukan HP, beri tahu pengguna dan tanya apakah tetap ingin dilanjutkan.

## Tahap 1: Riset web (WAJIB sebelum menulis apa pun)
Jangan menulis ringkasan, spesifikasi, atau naskah dari ingatan. Selalu cari di web dulu.

1. Cari dan buka minimal 3 sumber, campuran dari:
   - **Spesifikasi:** GSMArena, situs resmi brand (versi Indonesia bila ada).
   - **Harga Indonesia:** official store di marketplace, situs resmi brand Indonesia, Pricebook.
   - **Review dan berita Indonesia:** Selular.id, Gizmologi, Jagat Review, Gadgetren, IndoTelko, Antara Tekno.
   - **Review global:** GSMArena review, Android Authority, The Verge, TechRadar.
2. Cek apakah HP **dijual resmi di Indonesia** atau hanya global.
3. Setiap angka spesifikasi dan harga harus berasal dari halaman yang benar-benar dibuka. Tandai angka yang belum terverifikasi.
4. Cari 2-3 **HP pesaing di kelas harga yang sama**, untuk menentukan apa yang benar-benar langka.

## Tahap 2: Ringkasan dan tabel spesifikasi
Ringkasan singkat: apa HP-nya, kapan rilis, kenapa menarik. Lalu **selalu** tabel ini:

| Komponen | Isi |
|---|---|
| Rilis & harga | tanggal rilis, harga resmi Indonesia dalam Rupiah per varian |
| Layar | ukuran, panel, resolusi, refresh rate |
| Chipset | nama chipset (+ skor AnTuTu bila tersedia dari sumber) |
| RAM / Memori | varian, slot microSD ada/tidak |
| Kamera belakang | jumlah, resolusi, fungsi (utama, ultrawide, tele, zoom) |
| Kamera depan | resolusi |
| Baterai & charging | kapasitas, daya fast charging, wireless |
| OS & update | versi Android/iOS, janji update |
| Konektivitas | 5G, NFC, jack audio 3,5 mm, USB |
| Ketahanan | rating IP, pelindung layar |
| Dimensi & bobot | ukuran, berat |

**Harga selalu dalam Rupiah.** Kalau tidak dijual resmi di Indonesia, konversi dengan kurs saat rilis dan tulis "setara ±RpX". Cantumkan semua link sumber.

## Tahap 3: Keunggulan dan kekurangan
- **Keunggulan:** fitur yang hanya dimiliki atau jarang dimiliki HP di kelas harganya, beserta penjelasan singkat.
- **Kekurangan:** nilai minus beserta apa yang seharusnya diperbaiki.
- Satu kalimat kesimpulan sebagai benang merah narasi.

## Tahap 4: Naskah (HOOK → INTI → PENUTUP → CTA)
**Aturan misteri:** HOOK dan INTI tidak menyebut brand atau seri HP. Brand baru dibuka di PENUTUP.
- **HOOK:** 3 pilihan (keunggulan, kekurangan, hal menarik). Harus langsung menarik dalam 3 detik pertama.
- **INTI:** bagian bernomor, masing-masing 50-100 karakter (hitung dengan script), minimal 2 bagian. Bagian terakhir cukup sebut harga, tanpa tebak-tebakan.
- **DURASI:** pilihan ±15, ±30, ±60 detik beserta nomor bagian yang dipakai.
- **PENUTUP:** 2 pilihan, sebut brand + seri + penjelasan kecil.
- **CTA:** 6 pilihan (2 pertanyaan, 2 looping ke Hook, 2 hal konyol), tanpa memakai kata yang sama dengan Hook/Inti.
- **Kode pilihan:** satu urutan abjad A-Z untuk semua pilihan (Hook A-C, Durasi D-F, Penutup G-H, CTA I-N). Inti tetap pakai angka. Beri 2-3 saran kombinasi.

## Gaya bahasa
- Santai (kamu/kalian), kata sehari-hari yang langsung dimengerti. Hindari kiasan, plesetan, dan selipan bahasa Inggris.
- Konkret: angka dan akibat nyata ("10 detik", "foto ulang"), bukan kata samar.
- Spesifikasi yang dikenal orang awam (nama chipset, MP, mAh, watt). Buang istilah terlalu teknis seperti aperture f/1.8.
- Klaim adil, tidak dilebih-lebihkan.

## Tahap 5: Finalisasi
1. Pengguna membalas kode (misal "b,f,h,j"), lalu rakit naskah final siap baca tanpa label.
2. Hitung kata dan perkiraan durasi (±2,5-3 kata per detik).
3. Simpan di /mnt/project-files/naskah/<nama-hp>-final.md (versi lengkap di <nama-hp>.md).
4. Revisi dari pengguna diterapkan persis apa adanya; hanya tanyakan typo yang jelas. Catat pola perubahannya sebagai pelajaran gaya.
5. "Buat ulang naskahnya" setelah revisi = kirim naskah lengkap terbaru dalam satu pesan.