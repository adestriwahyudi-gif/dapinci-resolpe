# 18 · Jebakan dan solusi (rangkuman cepat)

| Gejala | Penyebab | Solusi |
|---|---|---|
| Resolve "Not Responding" saat impor comp | ekspresi `iif()` panjang / comp terlalu berat | ekspresi pendek, tes comp kecil dulu, bake aset statis |
| Render Fusion sangat lambat | Renderer3D Software, set statis dibangun ulang | GPU OpenGL + PNG + Loader (4x lebih cepat) |
| Semua panggilan API gagal setelah render | dialog modal "Render completed!" dari comp.Render() | jangan pakai comp.Render(); tutup dialog (WM_CLOSE) |
| run_script tidak menjalankan apa-apa | kode dikirim di `code` | pakai parameter `script` |
| Resolve kedua terbuka | membuka aplikasi lewat computer-use saat Resolve sudah jalan | cek tasklist dulu |
| Resolve terbuka diminimalkan | launch_resolve | ctypes user32 ShowWindow + SetForegroundWindow |
| Celah hitam 1 frame di setiap potongan | endFrame eksklusif dihitung n-1 | render frame g-1 jadi PNG, SetMarkInOut(0,0), append 1 frame |
| Still selalu 150 frame | still mengabaikan start/endFrame | SetMarkInOut sebelum AppendToTimeline |
| Subtitle mendarat di akhir timeline | AppendToTimeline abaikan recordFrame untuk subtitle | drag manual dari media pool di Edit page |
| Hapus + tambah 80 subtitle crash | bug Resolve | jangan; edit manual |
| Render All merender ulang job lama ke folder lama | job lama tidak dihapus | clear_jobs() setelah setiap render |
| Relink tidak memindah subtitle | RelinkClips abaikan item Subtitle | ImportMedia baru, hapus item lama |
| Bagian belakang HP menimpa depan | satu Renderer3D untuk banyak HP | satu Renderer3D + refleksi per HP, merge belakang ke depan |
| Setengah HP hilang | bidang beam di z -1,2 memotong kedalaman | props di z >= -0,6 |
| Pita hitam di plate | fokus plate tidak di-clamp | clamp |
| Jarum gauge terpotong saat diputar | Transform memotong tekstur non-persegi | kanvas persegi |
| Ekspresi rusak diam-diam | `a--0.5` = komentar Lua | tulis `- -` (fgen.Expr sudah memperbaiki) |
| Glyph ▲ tidak muncul | Poppins tidak punya glyph itu | gambar panah sendiri |
| SFX hilang di HP mono | fase L/R terbalik | pakai kanal kiri saja |
| True peak > -1 setelah final | limit loudnorm terlalu tinggi | env `FINAL_LIMIT=0.70` di mkfinal.py |
| File di PC masih versi lama | device_commit_files mendahului penyimpanan | tunggu ~10 s, cek md5 di perangkat |
| md5 PNG/MP4 beda setelah lewat project files | mount meng-encode ulang | verifikasi per piksel/stream |
| FileNotFoundError tekstur di VM | mount terlambat | jalankan ulang |
| HTTP 429 dari Mixkit/Wikimedia | permintaan terlalu cepat | jeda 4-12 s, backoff 60 s+, cek file ada sebelum fetch |
| GSMArena mengarah ke paywall | Tollbit untuk agen AI | jangan pakai |
| yt-dlp ditolak mode otomatis | kebijakan | .bat sekali klik untuk pemilik |
| Enter tidak tercatat di ElevenLabs | editor TipTap | satu paragraf |
| Tidak bisa menekan Save di dialog unduhan | dialog milik aplikasi Claude | pemilik tekan Save, watcher memindahkan file |
| Label node tidak bisa diisi lewat API | tidak ada SetNodeLabel | isi manual |
| Font tidak muncul di subtitle | font hanya di folder Reactor | instal per-user di Windows, restart Resolve |
| Ctrl+A di Inspector memilih semua klip | shortcut timeline | klik, ketik, Return |
