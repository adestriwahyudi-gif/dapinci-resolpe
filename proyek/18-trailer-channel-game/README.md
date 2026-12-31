# 18 · Trailer channel game (76 detik)

Latihan memakai 38 dari 44 teknik di [docs/19](../../docs/19-teknik-editing-dari-44-tutorial.md) dalam satu film: trailer channel berisi cerita
Elden Ring, God of War, dan Resident Evil. Landscape 1920x1080, 30 fps, 2280 frame. Dibuat 30 Des 2026 di Resolve Studio 21.1.

**Isi timeline:** 131 klip di 7 trek video, 96 komposisi Fusion, 10 transisi, 4 Color Group dengan LUT sendiri, 31 baris subtitle (dimatikan),
10 potongan narasi, 1 lagu, 74 efek suara. Volume akhir -14 LUFS, puncak -1,4 dBTP.

**Render final:** H.264 High 16 Mbps, 153 MB, 7,5 menit di PC. Sudah dicek sampai frame terakhir: 2280 frame, tidak ada frame hitam.

| Trek | Isi |
|---|---|
| V1 | footage |
| V2 | judul di belakang tokoh, langit, teks yang menempel di bidang |
| V3 | lapisan tambahan |
| V4 | potongan tokoh (alpha) |
| V5 | judul di depan |
| V6 | bara api (Screen) |
| V7 | nama teknik di pojok, bisa dimatikan |
| A1, A2, A3 sampai A5 | narasi, musik, efek suara |

## Urutan membuatnya
1. `gen/suara/potong_vo.py` memotong narasi, `gen/suara/ukur_sfx.py` mencari puncak tiap efek suara, `gen/suara/susun.py` menyusun semua suara
   (musik turun otomatis waktu ada narasi) dan menulis `rencana_audio.json`.
2. `gen/siap_potong.py`, `gen/halus.py`, `gen/kecilkan.py` membuat potongan tokoh ProRes 4444. `gen/lacak_data.py` melacak lantai, papan iklan, penunggang kuda, dan mata.
3. `gen/aset.py langit|logo|lut|srt` membuat langit badai, logo bergerak, 6 LUT, dan subtitle. `gen/lama_gow1.py` menyiapkan footage 2005 apa adanya.
4. `gen/trailer.py` menulis semua `.comp` dan `rencana.json`. Skrip ini juga memeriksa tabrakan klip dan celah di V1.
5. Di Resolve lewat `run_script_unsafe`: jalankan `gen/bangun.py`, lalu panggil `mulai()`, `pasang(a, b)`, `transisi()`, `warna()`, `stabil()`, `suara(a, b)`, `periksa()`.
   Tiap panggilan paling lama 60 detik, jadi `pasang` dibagi sekitar 30 klip sekali jalan.
6. Render cek 960x540 per bagian, periksa dengan `toolkit/efek-davinci/cek/`, perbaiki dengan `ganti(n)` atau `comp_baru(n)`, lalu render final.

Satu klip bisa diperbaiki tanpa menyusun ulang: `comp_baru(n)` hanya mengganti isi Fusion, `ganti(n)` memasang ulang klipnya beserta warna dan kecepatannya.

## Yang dipelajari
- Subtitle harus masuk paling dulu di timeline kosong, lalu treknya dikunci.
- Comp di klip yang diperlambat berjalan dalam frame sumber, jadi kuncinya harus diskalakan.
- Terlalu banyak teknik dalam 76 detik terasa padat. Di video cerita, 8 sampai 10 teknik sudah cukup.

Bahan dan lisensinya: [lisensi_aset.txt](lisensi_aset.txt). Narasi: [naskah.md](naskah.md).
