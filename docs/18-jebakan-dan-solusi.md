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
| Subtitle mendarat di akhir timeline | AppendToTimeline abaikan recordFrame untuk subtitle | masukkan SRT PALING DULU di timeline kosong, lalu kunci treknya; kalau timeline sudah berisi, drag manual dari media pool |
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
| Klip di trek lain terpotong setelah mengubah kecepatan | SetSpeed dengan RippleTimeline | kunci trek lain, atau ubah kecepatan tanpa ripple |
| Animasi Fusion meleset di klip yang diperlambat | comp berjalan dalam frame sumber, bukan frame timeline | kalikan kunci dengan frame sumber / frame timeline (`Comp(n, skala=...)`) |
| Freeze menampilkan frame yang salah | SetSpeed 0 memakai frame terakhir potongan | TimeStretcher dengan SourceTime tetap |
| Render macet di judul yang membesar dari nol | Transform Size mendekati 0 membuat kanvas raksasa | mulai dari 0,5 dan pudarkan |
| Gambar di bawah judul jadi hitam | ResolveFX Light Rays berlatar hitam pekat | Composite Mode Screen untuk klip itu |
| Pinggir hitam di efek TV / CCTV | Analog Damage bawaannya bingkai 4:3, preset lewat .comp diabaikan | isi parameter satu per satu, scanOverscan 0,9, zoom klip 1,10 |
| Pita cahaya keras mendatar | Glow dipasang pada benda berbentuk kotak | beri Glow satu titik cahaya kecil yang lembut |
| Satu frame hitam di awal klip | frame 0 sumber terbaca hitam di Resolve | mulai dari frame 1, pindai hasil render dengan `cek/hitam.py` |
| Drop Warp gagal dipasang | klip berikutnya tidak punya sisa frame di depan | `alignment: 'right'` |
| SetRenderSettings membalas False | jobnya tetap benar | cek lewat GetRenderJobList |
| Klip judul sepanjang ratusan juta frame | InsertFusionTitleIntoTimeline tepat sesudah DeleteClips dalam skrip yang sama | hapus timeline uji itu, buat timeline kosong, pasang judul berurutan dari frame 0 |
| Preset judul baru tidak ada di Effects > Titles | daftar judul dibaca waktu Resolve dibuka | buka ulang Resolve |
| Garis warna di tepi tombol yang berganti warna | dua gambar ditumpuk dengan Merge, tepi lembut gambar bawah masih terlihat | pakai node Dissolve |
