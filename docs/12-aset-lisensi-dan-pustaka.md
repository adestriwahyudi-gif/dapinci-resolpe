# 12 · Aset, lisensi, dan pustaka

## Prinsip
- Pakai aset asli: press render resmi, foto, logo, footage, ikon. Catat semuanya di `03_Aset/lisensi_aset.txt` (dibuat `mklisensi.py`): file, sumber, pembuat, lisensi, halaman, url.
- Hanya atribusi yang memang diminta lisensinya yang ditulis di deskripsi YouTube (mis. Fluent Emoji MIT, Android robot CC BY 3.0, foto CC BY/BY-SA).
- Referensi gaya (Pinterest, video kreator lain) **tidak pernah** dipakai sebagai aset.

## Sumber yang terbukti
| Sumber | Isi | Catatan |
|---|---|---|
| Mixkit | musik, SFX, video | lisensi gratis termasuk YouTube, tanpa atribusi. Cek `"license":"https://mixkit.co/license/#videoFree"` di halaman item |
| Freesound CC0 | SFX | preview hq bisa diunduh tanpa login: `cdn.freesound.org/previews/<id/1000>/<id>_<user>-hq.mp3` |
| Pixabay | musik | halaman menolak urllib (403) |
| Wikimedia Commons | foto CC0/CC BY, logo PD | 429 kalau terlalu cepat: jeda 8-12 s, backoff panjang |
| Press kit / situs resmi brand | render produk, video promo | Sony press (prezly CDN), oppo.com, Google Store sebagai referensi desain |
| Fluent Emoji 3D | emoji | MIT, atribusi |
| NOAA | foto hewan laut | buatan NOAA tidak berhak cipta, tapi sebagian ilustrasi buatan kontraktor: cek satu per satu |

Hindari: GSMArena (mengalihkan agen AI ke paywall Tollbit), archive.org (butuh alasan dari pengguna), unduhan massal via browser.

Kalau tidak ada foto bebas lisensi untuk sebuah HP: gambar ulang dari referensi (`prep_hp.py`, contoh Poco M3 dan Xiaomi 17T Pro).

Cut-out: rembg `u2net` bekerja di subjek sulit (isnet gagal pada buaya di batu). Label cut-out dengan scipy label.

## Pustaka Audio
Lokasi: `<Folder Kerja>\Pustaka Audio`. Pembuat ulang: `toolkit/pustaka-audio/unduh_pustaka.py` (bisa dijalankan ulang, melewati file yang sudah ada; edit daftar BGM/SFX untuk menambah kategori).
- `BGM\01_misteri .. 12_romantis_hangat`: misteri, tegang_thriller, cerah_upbeat, santai_chill_lofi, epik_cinematic, teknologi_futuristik, sedih_emosional, lucu_playful, inspiratif_corporate, energik_sport, horor_gelap, romantis_hangat.
- `SFX\<kategori>` (~29): whoosh, pop, impact_hit, riser_swell, ding_chime, benar_sukses, error_salah, notifikasi, ui_click, transisi, glitch, kamera_shutter, stamp, uang_koin, ketik_keyboard, jam_tik_countdown, magic_sparkle, tepuk_tangan_sorak, tawa_reaksi, lucu_kartun, drum_roll, heartbeat, beep_scan_hightech, ledakan, telepon, kertas_halaman, langkah_kaki, game_arcade, ambience_suasana.
- `lisensi_pustaka_audio.csv` + `DAFTAR_AUDIO.html` (pemutar + pencarian).

## Pustaka Footage
Lokasi: `<Folder Kerja>\Pustaka Footage`. Alat: `toolkit/pustaka-footage/` (picks.json, unduh_footage.py, unduh_sisa.py, cek_footage.sh, buat_daftar.py, lisensi_pustaka_footage.csv).
- `Hook\01_gelap_cahaya .. 14_pabrik_logistik`: gelap_cahaya, asap_kabut, partikel_bokeh, uang_bisnis, kota_timelapse, hp_teknologi, api_percikan, toko_belanja, kopi_makanan, waktu_jam, alam_dramatis, abstrak_glitch, tangan_kerja, pabrik_logistik.
- 95 klip Mixkit (3,4 GB): 47 vertikal 1080x1920, 19 horizontal 1080p, 29 horizontal 720p (bagus sebagai overlay Screen, lembut kalau di-crop penuh). Nama file `<kat>_NN_<slug>_<V|H>_mixkit<id>.mp4`.
- Cara unduh Mixkit: halaman item -> opsi `/free-stock-video/download/<id>/?type=1080p` -> HTML itu berisi `data-download--modal-url-value` = mp4 asli. Cari kandidat dengan fetch `/free-stock-video/discover/<q>/`; lewati item Envato Elements.
- **Jebakan 429**: cek file sudah ada SEBELUM mengambil halamannya, satu permintaan tiap ~4 s, backoff 60 s+.

## Latar hidup dari pustaka
`latar_*.py` (rencana per adegan) + `mklatar_*.py` (ffmpeg di PC: diperlambat 0,7-0,8x, 540x960 JPG sequence) -> Loader sequence di group sendiri (Latar_Footage, Latar_Footage_2, Kabut_Asap, Debu_Melayang). Loader JPG sequence: StartFrame 0, Length, TrimIn 150*part, LengthSetManually.
