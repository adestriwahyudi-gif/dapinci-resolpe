# 05 · Alur produksi Short v2 (gabungan semua pelajaran)

Versi pertama berasal dari Nokia 9 PureView (disetujui tanpa revisi, 2 Des 2026). Versi ini menambahkan semua pelajaran dari Huawei, Xiaomi, Nothing, Poco, Pixel, Oppo, Cinema Shots, dan Komodo.

## 0. Struktur folder per video
```
<Folder Kerja>\<Judul Video>\
  01_Naskah_VO\     naskah final, VO mentah, vo_final.wav
  02_Storyboard\    storyboard.md (+ link dokumen)
  03_Aset\          foto, logo, footage, emoji, font, lisensi_aset.txt
  04_Edit\
    gen\            semua skrip Python (salin dari toolkit/fusion-kit)
    tex\            tekstur hasil generator
    comp\           .comp hasil generator
    audio\<video>\  stem VO/musik/SFX + items.json
    latar\          sekuens JPG latar hidup
    lut\            .cube
    cek\            contact sheet QA
    render\         hasil render Resolve
```
Hasil akhir: `<Folder Kerja>\Pre Post\Belum Upload\<Judul Video>.mp4`.

## 1. Naskah dan VO
- Naskah dari skill `naskah-konten-produk` (produk) atau `naskah-humor` (lucu), pilihan berkode A-Z. Satu baris naskah = satu adegan.
- Identitas produk disembunyikan sampai reveal (logo di-paint out, bukan di-blur), lalu reveal dengan flash.
- VO: file dari pemilik, atau ElevenLabs ([13-voiceover-elevenlabs](13-voiceover-elevenlabs.md)).
- Waktu: `vo_align.py` (bentuk lisan: "AI" = "e ai", "GB" = "ji bi") -> words.json; `mkscenes_*.py` memotong adegan di jeda VO (ffmpeg silencedetect -38 dB 0,12 s) -> scenes.json.
- Video > 60 s: hanya musik bebas klaim.

## 2. Storyboard dan aset
- Storyboard: per adegan gambar, teks layar, gerak kamera, aset, SFX.
- Aset asli dan berlisensi jelas ([12-aset-lisensi-dan-pustaka](12-aset-lisensi-dan-pustaka.md)), dicatat di `lisensi_aset.txt` lewat `mklisensi.py`.
- Kalau tidak ada foto bebas lisensi (mis. Poco M3), HP digambar ulang dari referensi dengan `prep_hp.py`.

## 3. Gaya ("kit gaya")
Setiap video punya satu kelas gaya di `gaya_<video>.py`, di atas `fgen.py` + `common.py` + `k2d.py` + `k3d.py` + `tx.py`:
- **Panggung 3D** (Nokia/Pixel): stage(), phone(), card(), camera(), label leader line, bloom LED.
- **Blueprint Kenapa** (Oppo): latar navy + grid biru bergulir, pita gambar tengah y 470-1330, chip y 404, kata hantu raksasa y 262, caption ALL CAPS y 1446.
- **Adalah.67** (Komodo): foto hewan nyata + mata kartun, plate hidup, doodle putih, kartu teks satu kata kunci kuning.
- Wajib: latar hidup (`latar_*.py` + `mklatar_*.py`: footage Pustaka diperlambat 0,7-0,8x, 540x960 JPG sequence, lapisan plate/plate2/haze/dust), layar depan sesekali, semua warna di reveal.
- Semua animasi pakai ekspresi (ease_expr/pop_expr), bukan spline, supaya comp > 150 frame bisa dipecah `_b`, `_c`.
- Skala yang terbukti: tinggi HP 3 unit, kamera z 2,5-13, Text3D ~0,11, Text+ 0,08-0,16. Bidang terlihat: tinggi ~0,497*d, lebar ~0,28*d.

## 4. Generate comp + QA tanpa Resolve
- `adegan_<video>.py` -> satu comp per adegan (dipecah per 150 frame).
- QA di container: validasi ekspresi (Lua via lupa), simulator numpy (`qa_*.py`), contact sheet. Cek: tidak ada yang terpotong/tertutup, teks terbaca, tidak tabrakan dengan lensa atau tepi, safe zone 9:16.
- Jebakan yang ditangkap QA: `a--0.5` adalah komentar Lua (tulis `- -`), rotasi Transform memotong tekstur non-persegi (pakai kanvas persegi), Poppins tidak punya glyph ▲ (gambar panah sendiri).

## 5. Audio
- `mkaudio_<video>.py` (container, scipy) membuat stem stereo 48 kHz 24-bit + `items.json` (frame + track).
- Track: A1 VO, A2 musik, A3+ SFX (tanpa tumpang tindih per track).
- Level: VO -15/-16 LUFS; musik ~-29 LUFS di bawah VO; SFX diukur dari 400 ms terkeras vs VO, puncak maks -4 dBFS.
- Peta musik per mood; musik bisa masuk di titik balik dan "drop"-nya dipaskan dengan reveal. Detail: [08-sound-design-dan-musik](08-sound-design-dan-musik.md).
- Jebakan: beberapa SFX pustaka (blip, vibrate, thud) fasenya terbalik L/R dan hilang di mono -> pakai kanal kiri saja.

## 6. Bangun di Resolve
- `pipe_<video>.py` lewat `run_script_unsafe`, satu fungsi per panggilan (3-6 s tiap panggilan):
  `setup()` -> `video(1,5)`, `video(6,10)`, ... -> `finish_video()` (nama Adegan NN, warna, marker, cek gap) -> `audio()` -> `grade()` -> `save()`.
- Comp dibaca dengan jalur Windows (ganti prefix VM `/sessions/<id>/mnt/...` dengan jalur folder kerja).
- Revisi: duplikat timeline sebagai backup -> `recomp(a,b)` -> `verify()` -> `save()`.

## 7. Grading
Color group per mood ("Utama", "Tapi"/"Minus"), pre-clip LUT Balance + post-clip LUT Finish (`mklut_*.py`). Detail: [07-color-grading](07-color-grading.md).

## 8. Cek oleh pemilik
Tanpa render preview. Pemilik membuka timeline dan mengecek gerak di Resolve, lalu memberi revisi atau "render seperti biasa".

## 9. Render final
- `render_final()`: MOV H264_NVIDIA + PCM 24-bit di `04_Edit\render`.
- `mkfinal.py` (VM perangkat, env `FINAL_DST`, `FINAL_LIMIT` mis. 0,70): video stream-copy, audio 2-pass loudnorm I=-14 TP=-1,5 linear, AAC 320k 48 kHz, `-dn -write_tmcd 0 -map_metadata -1 +faststart`, metadata judul.
- Cek: durasi, jumlah frame, ebur128, blackdetect, contact sheet. Simpan ke `Pre Post\Belum Upload`.
- Hapus job dari Render Queue.

## 10. Upload
Judul (+ "elevenlabs.io" kalau VO paket gratis), atribusi dari `lisensi_aset.txt`, cek tab Restrictions di YouTube Studio untuk klaim musik.

## Ceklist sebelum render
- [ ] Visual berguna di detik 1, hook selesai di 3 s
- [ ] Tidak ada 4 s tanpa perubahan visual
- [ ] Teks di 60% tengah, terbaca di HP
- [ ] Satu boom besar di reveal, hening sebelum momen kunci
- [ ] Latar hidup, layar depan tampil, semua warna di reveal
- [ ] Ending loop ke hook
- [ ] -14 LUFS, TP < -1, tanpa frame hitam
- [ ] Format berbeda dari video sebelumnya ([14-youtube-kebijakan-dan-musik](14-youtube-kebijakan-dan-musik.md))
