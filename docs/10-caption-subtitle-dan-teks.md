# 10 · Caption, subtitle, dan teks layar

## Aturan umum
- Teks di **60% tengah** layar (hindari 20% atas dan 25% bawah, tempat UI YouTube).
- Maks 2 baris, 48-60 pt di 1080x1920, putih + outline atau soft shadow, Montserrat/Poppins bold.
- Muncul 0,1-0,3 s sebelum kata diucapkan.
- "Hormozi klasik" sudah terlihat kuno. "Hormozi 2.0" = sans putih bersih, satu kata kunci berwarna, tanpa emoji/SFX per kata.
- Untuk Short produk: teks layar (badge, label, angka), **tanpa subtitle penuh**.

## Gaya per format
| Gaya | Spesifikasi |
|---|---|
| Explainer "kenapa" | putih tebal ALL CAPS 2-4 kata, tengah agak bawah (y ~1446), word-synced, shadow tipis |
| Adalah.67 | SATU kata per tampilan, ALL CAPS, sans bulat tebal (Poppins Black), outline hitam tebal + soft shadow, cap height ~63 px, y 322-385 (18% atas), ganti ~0,35 s |
| Narasi teks tanpa VO (Komodo) | kartu teks putih caps + outline tinta, satu kata kunci kuning, tengah y 345; durasi kartu = 0,55 s + 0,25 s/kata; sumber kecil di y 205 |
| Footnote klaim | "*klaim pabrikan" (jangan sebut brand sebelum reveal) |

## Subtitle SRT di Resolve (proyek kopi)
- `make_srt.py` -> SRT dari kata-kata (80 event, ms dibulatkan ke atas = pas frame).
- Ditaruh dengan drag dari media pool (Edit page; jatuh ~1 frame di kanan kursor). Resolve membuat track subtitle BARU yang nonaktif: hapus yang kosong, aktifkan track.
- Gaya track (Inspector > Track) yang mirip caption Fusion: Poppins Bold 38, putih; stroke hitam 16 Outside Only; drop shadow hitam offset 0/-6, blur 10, opacity 85; posisi X 540 Y 574.
- Animasi pop hilang kalau memakai subtitle biasa.
- Render burn-in: `ExportSubtitle=True`, `SubtitleFormat='BurnIn'`.
- Tidak ada API untuk gaya subtitle atau trim. AppendToTimeline mengabaikan recordFrame untuk subtitle.

## Alternatif
- Animated Subtitles (Resolve 20+) untuk caption sosial cepat.
- Text+ satu-kata word-synced di Fusion (paling fleksibel, berat kalau banyak).
