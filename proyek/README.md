# Arsip proyek

Skrip, naskah, storyboard, daftar lisensi, dan LUT dari setiap video yang dikerjakan di proyek "Editor Profesional" (Des 2026). Media (video, audio, foto, footage) **tidak** disimpan di sini; skrip membacanya dari folder kerja di PC.

Jalur folder di skrip memakai placeholder **`D:/Video Kerja`**. Ganti dengan folder kerja kamu sebelum menjalankan.

| # | Proyek | Format | Status (Des 2026) | Kit |
|---|---|---|---|---|
| 01 | Kenapa Kedai Ini Jual Kopi Rp150 Ribu? | animasi bisnis 3D+2D, 75 s | selesai (v2 subtitle burn-in) | generator awal (lib/stage/fgen lama) |
| 02 | Nokia 9 PureView | reveal produk 3D, 67 s | **selesai, template acuan** (disetujui tanpa revisi) | common.py Nokia |
| 03 | Huawei P30 Pro | reveal produk, 16 adegan, 77,7 s | selesai; revisi grading ke Color page + price tag detail | fgen/gfx2 Huawei |
| 04 | Xiaomi 17T Pro | produk, 23 adegan | dikerjakan | fgen/gfx2/mixcheck/tile dari 03 + mkaudio kit v4 |
| 05 | Nothing Phone 4a Pro | produk (pipeline v4) | dikerjakan | kit v4 |
| 06 | Minimal Phone | produk (pipeline v4) | dikerjakan | kit v4 |
| 07 | Samsung Galaxy Z TriFold | produk (pipeline v4) | dikerjakan | kit v4 |
| 08 | Vivo X300 Pro | produk (pipeline v4) | dikerjakan | kit v4 |
| 09 | Poco M3 | lucu gaya RyanRandom, 74,5 s | selesai | kit v4 (+mkfinal/mklisensi sendiri) |
| 10 | Google Pixel 11 Pro | sinematik + latar hidup, 91 s | selesai (revisi 1) | kit terbaru |
| 11 | Oppo A57 | explainer "kenapa?" (Blueprint Kenapa), 47 s | timeline jadi, menunggu cek + klip promo | kit terbaru |
| 12 | iPhone Air | edit footage + grafis | dikerjakan | sendiri |
| 13 | Cinema Shot Pixel 11 Pro XL | 1 shot 3D 6 s | selesai | kit terbaru |
| 14 | Cinema Shot Xperia 1 VIII | 1 shot 3D 8 s | selesai | kit terbaru |
| 15 | Demo Foto 3D HP | foto produk jadi 3D di Fusion | demo | sendiri |
| 16 | Komodo | sains hewan gaya Adalah.67, teks tanpa VO, 58 s | timeline jadi, menunggu cek | kit terbaru (common sendiri) |
| 17 | Lore Miya | audio VO + BGM + SFX | audio | sendiri |
| 18 | [Trailer channel game](18-trailer-channel-game/) | landscape 76 s, latihan 38 teknik dari 44 tutorial | selesai dirender dan dicek (31 Des 2026) | `toolkit/efek-davinci/` |

"Kit" = file bersama yang tidak diulang di folder proyek:
- **kit terbaru** = `toolkit/fusion-kit/` (common, fgen, k2d, k3d, tx, vo_align, mkfinal, mklisensi).
- **kit v4** = `toolkit/fusion-kit/arsip-v4/` + k2d/k3d/vo_align dari kit terbaru.

Salin file kit ke folder `gen` proyek sebelum menjalankan skripnya.

Pola nama skrip di setiap proyek:
- `prep*.py` / `tex*.py` / `gfx*.py`: tekstur dan grafis (Pillow).
- `gaya_*.py`: kit gaya video itu. `adegan*.py` / `aNN.py` / `shot_*.py`: generator comp per adegan.
- `latar_*.py` + `mklatar_*.py`: latar hidup dari footage.
- `mkaudio*.py`: stem audio + items.json. `mklut*.py`: LUT. `mkscenes*.py` + `vo_align*.py`: potongan adegan dari VO.
- `pipe_*.py` / `pipe4.py` / `pipe_resolve.py` / `build_resolve.py`: bangun proyek di Resolve lewat `run_script_unsafe`.
- `qa_*.py`: simulator QA tanpa Resolve.
