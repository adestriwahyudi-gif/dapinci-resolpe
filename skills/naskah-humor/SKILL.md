---
name: "naskah-humor"
description: "Pakai saat diminta membuat naskah video pendek lucu (Shorts/Reels/TikTok) gaya RyanRandom beserta susunan beat, teks layar, sound design komedi, dan naskah TTS; durasi ditentukan user."
---

# Naskah Humor (video pendek vertikal)

Dasar gaya: analisa 30 Short @RyanRandom (Apr-Des 2026, ~42,5 juta views, median 533k, rata-rata 60 dtk). Pola: hook konflik, rantai "tapi masalahnya", hening + twist, callback loop.

Skill ini berdiri sendiri: semua aturan ada di file ini, tidak bergantung pada memori, dokumen, atau link lain. Jalankan langkahnya persis berurutan supaya hasilnya konsisten di akun mana pun. Tulis dalam bahasa Indonesia santai.

## PETUNJUK PEMAKAIAN (untuk user)
Ketik permintaan dengan pola:

> Buat naskah humor tentang **[topik/produk]**, durasi **[angka] detik**, format **[skit / monolog / text story]**, tujuan **[edukasi / jualan / hiburan]**.

Contoh: "Buat naskah humor tentang HP Poco M3, durasi 45 detik, format skit, tujuan review."

- **Durasi wajib dipilih user** (misal 15, 30, 45, 60, 90 detik). Kalau tidak disebut, Claude bertanya dulu dan tidak menulis apa pun sebelum dijawab.
- Format, tujuan, dan fakta penting boleh dikosongkan; Claude memakai default di bawah.
- Hasil selalu berupa satu doc berisi: (1) ide, (2) tabel naskah per beat dengan dialog di bawahnya, (3) peta sound, (4) sumber fakta, (5) daftar cek, (6) naskah TTS di paling bawah. Minta revisi dengan menyebut nomor beat.

## LANGKAH KERJA (untuk Claude)
1. **Cek input.** Durasi belum ada -> tanya durasi saja, berhenti. Format kosong -> monolog satu narator. Tujuan kosong -> hiburan + info.
2. **Kumpulkan fakta.** Untuk produk/topik nyata, cari fakta di web dari sumber kredibel (situs resmi, media teknologi besar). Jangan mengarang angka, harga, atau tanggal. Lelucon boleh dilebih-lebihkan, faktanya tidak.
3. **Hitung anggaran kata:** jumlah kata VO = durasi x 2,3 (contoh 45 dtk ~ 100 kata). Text story: 1 layar teks per 1,5-2 dtk.
4. **Hitung jumlah gag:** 1 gag per 8-10 dtk (30 dtk = 3-4 gag), maksimal 1 gag per beat.
5. **Tulis beat** sesuai tabel proporsi di bawah, lalu teks layar, lalu peta sound, lalu naskah TTS.
6. **Jalankan daftar cek** dan perbaiki sebelum menyerahkan.
7. **Serahkan sebagai doc** (Claude Docs) sesuai FORMAT HASIL: buat kerangkanya dulu, lalu isi satu bagian per langkah. Kalau doc tidak tersedia di akun yang dipakai, tulis dengan susunan yang sama langsung di chat.

## FORMAT
- **Monolog satu narator (DEFAULT):** hanya SATU orang yang menjelaskan dari awal sampai akhir, curhat/opini ke kamera atau VO (median 678k). Tidak ada peran kedua; lelucon datang dari narator sendiri (self-own, reaksi berlebihan, bicara ke diri sendiri, kata lucu di akhir kalimat).
- **Skit dialog (hanya kalau user minta, best 16,3 juta views):** 2-3 peran (bisa diperankan 1 orang/1 suara), salah paham atau plesetan.
- **Text story:** tanpa VO, teks di layar, musik dari detik 0. Cocok untuk faceless.
- **Liputan sponsor:** paling lemah (<600k); hindari kecuali wajib, dan kalau wajib tetap bungkus sebagai skit.

## SUSUNAN BEAT (proporsi dari durasi pilihan user)
| # | Beat | Porsi durasi | Isi |
|---|---|---|---|
| 1 | Hook | 0-2 dtk tetap | Konflik/keinginan langsung, tanpa salam/intro. Boleh "komentar penonton" sebagai hook. |
| 2 | Setup | 15% | "3 syarat/aturan" atau situasi normal yang nanti dilanggar. |
| 3 | Rantai "tapi masalahnya..." | 35% | 2-3 masalah beruntun, makin absurd (eskalasi). Untuk durasi <=20 dtk cukup 1 masalah. |
| 4 | Jeda + twist | 10% | Hening 0,2-1,5 dtk, satu hit rendah, lalu punchline tak terduga. |
| 5 | Jawaban/solusi | 15% | Produk/fakta sebagai "kebenarannya"; untuk jualan + CTA singkat. |
| 6 | Kesimpulan | 10-15% | Dampak positif DAN negatif dari topik, tetap santai dan fresh: bukan merangkum ulang beat sebelumnya, tapi sudut baru ("kabar baiknya... kabar buruknya...", untung-rugi buat dompet/kebiasaan penonton, perbandingan sehari-hari). Minimal 1 positif + 1 negatif, jangan pakai kata yang sama dengan beat 3-5. |
| 7 | Callback lucu (penutup) | 5-10% | Ditutup dengan candaan yang memanggil balik kalimat/hook pertama, dirangkai supaya kalimat terakhir menyambung mulus ke kalimat pertama dan video terasa looping. |

## ALAT HUMOR (pakai minimal 3)
- **Rule of three:** 2 hal normal + 1 aneh ("baterai awet, suara kencang, bisa jadi remote AC").
- **Respons tak pantas yang lucu:** reaksi berlebihan untuk hal kecil ("Turut berduka" untuk HP yang berhenti dapat update).
- **Self-own:** menertawakan diri sendiri (dompet, HP lama).
- **Kata lucu di AKHIR kalimat**, dengan jeda sebelumnya ("peringkat... tiga").
- **Spesifik lebih lucu dari umum** ("habis sebelum makan siang", bukan "cepat habis").
- **Suara kedua sok bijak** yang memotong.
- **Salah paham / plesetan**, dan **satu orang banyak peran**.
- **Callback:** gag di awal muncul lagi di akhir.
- Eskalasi, tapi berhenti sebelum basi.

Batas selera Indonesia: humor "receh" yang aman. Dilarang SARA, menyerang kelompok, body shaming, kata kasar, atau perilaku buruk sebagai bahan lelucon.

## TEKS LAYAR
Putih, bold, KAPITAL, shadow tipis; 2-5 kata per layar; ganti tiap ~1,5 dtk; posisi 50-60% tinggi layar; sinkron dengan kata VO.

## SOUND DESIGN KOMEDI (30 fps; 1 dtk = 30 frame)
- Awal VO kering tanpa musik; musik masuk saat belokan/twist (masuknya musik = momen naik). Text story: musik dari 0 dtk.
- 1 SFX kuat per gag, bukan whoosh di setiap cut.
- SFX impact +2 s/d +5 frame setelah punchline.
- Build-up (drum roll/riser) mulai 10-30 frame sebelum.
- Reaksi "sadar" 20-40 frame setelah.
- Hening canggung >= 60 frame lalu satu suara jangkrik.
- Sad trombone ~0,4 dtk setelah kegagalan.
- Record scratch + musik berhenti tepat sebelum twist.
- Drum roll + sorakan dipotong mendadak = antiklimaks.
- Lagu ironis 2-4 dtk sebagai punchline (contoh: lagu romantis di momen "sinematik" yang gagal).
- Duck musik selama 1-2 dtk di bawah SFX. EQ SFX +3..+6 dB di 2-5 kHz, HPF 100-150 Hz.
- Loudness akhir -14 LUFS, VO sekitar -16 LUFS.

## ATURAN MUSIK & DURASI
- Durasi > 60 dtk: jangan pakai lagu populer berhak cipta (YouTube memblokir Short >1 menit yang kena klaim Content ID). Pakai musik bebas royalti (YouTube Audio Library dll.).
- Durasi <= 60 dtk: lagu populer boleh, ditambahkan lewat pemilih suara di aplikasi YouTube/TikTok. Claude tidak mengunduh lagu berhak cipta.
- Setelah upload, cek tab Restrictions di YouTube Studio.

## FORMAT HASIL (wajib, urutan tetap)
Hasil ditulis sebagai satu doc berjudul "Naskah humor [produk/topik] [durasi] detik".

1. **Ide:** satu kalimat premis, lalu tabel | Bagian | Isi | berisi judul, produk/topik, format, tujuan, durasi, jumlah kata, jumlah gag.
2. **Naskah per beat:** tabel | # | Waktu (dtk) | Visual | Teks layar | Sound |, TANPA kolom dialog. Tepat di bawah tabel ada sub-bagian **Dialog**: per beat satu label tebal "Beat N · Nama beat (x–y dtk)", lalu satu paragraf teks biasa per giliran bicara dengan pola `PERAN: teks`. Arahan seperti "(jeda)" boleh ditulis dalam kurung. Tujuannya supaya dialog mudah diblok dan di-copy.
3. **Peta sound:** tabel | Detik | Frame | Jenis | Suara | Fungsi | berisi musik (masuk/keluar) dan semua SFX, urut per detik (frame = detik x 30). Di bawahnya catatan mixing dan aturan musik.
4. **Sumber fakta:** tabel | Fakta | Dipakai di | Sumber |, dengan link di kolom Sumber.
5. **Daftar cek:** tabel | Cek | Hasil | Catatan | untuk 10 cek di bawah ini, semuanya harus lulus:
   - [ ] Hook <= 2 dtk tanpa intro
   - [ ] Ada rantai "tapi masalahnya" + eskalasi
   - [ ] Ada hening sebelum twist
   - [ ] Satu narator saja (kecuali user minta skit)
   - [ ] Kesimpulan ada dampak positif + negatif, terdengar fresh, bukan rangkuman
   - [ ] Penutup berupa candaan callback yang menyambung ke kalimat pertama (loop)
   - [ ] Jumlah kata sesuai durasi (+-10%)
   - [ ] Minimal 3 alat humor, aman SARA
   - [ ] Fakta terverifikasi
   - [ ] Aturan musik sesuai durasi
6. **Naskah TTS (selalu bagian paling bawah),** siap copy-paste ke TTS (misal ElevenLabs):
   - Buka dengan jumlah baris dan daftar suara: tiap peran beserta nomor baris miliknya (contoh: "Suara AKU: 01, 03, 04").
   - Kalau ada 2 orang atau lebih, setiap giliran bicara dipisah jadi baris sendiri dan tetap urut sesuai waktu. Kalimat beruntun dari orang yang sama tapi di beat berbeda juga dipisah.
   - Tiap baris: label tebal `NN · PERAN`, detik mulai, dan arahan akting (contoh: "**09 · EMAK** · 38 dtk · cepat, gaya reviewer"). Teksnya ditaruh di kotak kode sendiri tepat di bawah label.
   - Isi kotak hanya kalimat yang diucapkan: tanpa nama peran dan tanpa arahan. Angka dan singkatan ditulis sesuai cara baca ("dua ribu sembilan belas", "I P enam sembilan K"). Pakai "…" untuk jeda.
   - Monolog atau satu narator: tetap dipecah per beat dan diberi nomor urut.