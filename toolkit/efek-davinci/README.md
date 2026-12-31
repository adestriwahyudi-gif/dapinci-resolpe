# efek-davinci

Alat untuk memakai teknik dari [docs/19](../../docs/19-teknik-editing-dari-44-tutorial.md) lewat skrip. Contoh pemakaian utuh ada di
[`proyek/18-trailer-channel-game/`](../../proyek/18-trailer-channel-game/).

| File | Fungsi | Jalan di |
|---|---|---|
| `fus.py` | penulis file `.comp` Fusion: judul Text+ dengan Follower (`judul(...)`), speed ramp (`ramp_asli`), freeze (`beku`), topeng pena beranimasi (`Poli`), comp untuk klip yang diperlambat (`Comp(n, skala=...)`) | Python biasa |
| `efek.py` | tampilan yang sama tanpa Resolve: potongan tokoh (`Pemotong`), pelacak bidang (`lacak`, `tempel`), judul, ramp, glitch, VHS, kaleidoskop | Python + OpenCV |
| `preset.py` | menulis 14 judul animasi sebagai preset `.setting` untuk Effects > Titles | Python biasa |
| `fusion-id.md` | nama asli semua node, preset, dan transisi Resolve 21.1, plus angka yang sudah terbukti | bacaan |
| `youtube-belajar.js` | menampilkan banyak momen satu video YouTube dalam satu layar, untuk belajar tanpa mengunduh | konsol browser |
| `cek/` | memeriksa hasil render: lembar gambar (`lihat.py`, `bingkai.py`), frame hitam dan lompatan (`hitam.py`), pinggir alpha (`lihat_alpha.py`), suara terhadap campuran acuan (`cek_suara.py`), sambung render cek jadi satu film (`pratinjau.py`) | Python + OpenCV |

## Mulai cepat

```python
from fus import *
c = Comp(90)                                                   # 90 frame, 30 fps, 1920x1080
k = judul(c, 'Judul', 'PISAU HITAM', 'tajam', .5, .16, .165, (1, 1, 1), mulai=20, jeda=1.1, cahaya=.8)
c.simpan('judul.comp', k)                                      # lalu di Resolve: klip.ImportFusionComp('...judul.comp')
```

Gerakan yang tersedia: `naik`, `sebar`, `besar`, `letup`, `tajam`, `fokus`, `pantul`, `kata`, `celah`, `ketik`, `kedip`, `diam`.
Pasang comp di atas video transparan (ProRes 4444), karena foto diam di timeline selalu berdurasi 5 detik.

## Memasang preset judul

1. `python3 preset.py "Judul Channel"` membuat 14 file `.setting`.
2. Salin foldernya ke `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Templates\Edit\Titles\`.
3. Buka ulang Resolve, lalu cari di Edit > Effects > Titles.

Status 31 Des 2026: 14 dari 14 preset sudah dicoba di Resolve Studio 21.1, di timeline 16:9 dan 9:16. Semua muncul di Effects > Titles, teksnya
bisa diganti di Inspector, latarnya transparan, dan animasi keluarnya mengikuti panjang klip (klip dipotong jadi 60 frame tetap memudar di akhir).

- File `.setting` baru terlihat setelah Resolve dibuka ulang. Kalau isinya saja yang berubah, Resolve langsung memakai versi barunya, tetapi klip
  yang sudah ada di timeline tetap memakai versi lama.
- Lewat skrip: `timeline.SetCurrentTimecode(...)`, lalu `timeline.InsertFusionTitleIntoTimeline('SE Naik')`. Hasilnya klip 5 detik di V1.

## Jalur folder
`/tmp/pc/` = folder kerja di PC yang disalin ke mesin skrip, `/tmp/bersama/` = folder bersama, `/tmp/klip/` = klip kerja. Ganti sesuai tempatmu.
