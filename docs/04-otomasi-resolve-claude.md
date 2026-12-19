# 04 · Otomasi Resolve dengan Claude

Tiga jalur, dipilih sesuai pekerjaan:

| Jalur | Dipakai untuk | Batas |
|---|---|---|
| **MCP bawaan Resolve 21.1** (`run_script`, `run_script_unsafe`) | hampir semua: baca status, bangun timeline, impor comp, grading, render | 60 detik per panggilan |
| **Hub Claude Build** (menu Workspace > Scripts) | pekerjaan > 60 s, atau saat pemilik ingin menekan tombol sendiri | dijalankan dari dalam Resolve |
| **File saja** (generate .comp, tekstur, audio di container/VM) | semua persiapan sebelum Resolve disentuh | tanpa Resolve |

## 1. MCP bawaan (Resolve Studio 21.1+)
- Setup: File > Setup AI Assistants > centang Claude > restart penuh aplikasi Claude. Kalau putus: Preferences > System > General > External scripting using = Local.
- Tool: `get_resolve_status`, `run_script` (sandbox Python, tanpa os/sys/file/jaringan; `resolve` dan `project` sudah tersedia; isi variabel `result`), `run_script_unsafe` (akses penuh: file, ffmpeg, jaringan), `get_scripting_api` / `search_scripting_api` / `get_scripting_docs`, `get_whats_new`, `launch_resolve`, LUT dan DCTL (di Support\LUT\MCP).
- **Kode dikirim di parameter `script`**, bukan `code` (kalau salah, hasilnya diam: "script completed with no output"). `timeout` maks 60.
- Pola aman: setiap script yang mengubah sesuatu memeriksa `project.GetName()` lalu berhenti kalau berbeda. Baca-saja boleh kapan saja.
- Pipeline per video (`pipe_*.py` di tiap proyek) di-`exec` lewat `run_script_unsafe`, satu fungsi per panggilan: `setup()`, `video(a,b)`, `finish_video()`, `audio()`, `grade()`, `save()`, `render_final()`, `clear_jobs()`, `recomp(a,b)`.

## 2. Hub Claude Build
Isi folder: `toolkit/claude-build/` (hub) — README di dalamnya.
- Stub menu (`Claude Build.py`, `Claude Status.py`) disalin ke `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility`. Stub hanya meng-`exec` `core\build.py` / `core\status.py` lewat konstanta `HUB`.
- Task = `tasks\NNN_nama.py`, baris awal: `# TASK: <teks untuk pemilik>`, `# PROJECT: <nama proyek Resolve persis atau *>`, opsional `# ROOT: <folder kerja>`. Isi biasanya `from claude_lib import *`; global tersedia: `resolve, fusion, bmd, ROOT, HUB, PROJECT, TASK`; isi `NOTE = "..."` untuk pesan akhir.
- Saat diklik: task dengan PROJECT cocok dijalankan urut nama file, lalu dipindah ke `tasks\done\<stempel>_nama.py`. Log di `logs\launcher.log`.
- `claude_lib` 1.0: setup_log, log, step, write_json/read_json, tell, tc, project, find_timeline, use_timeline, item_at, find_clip, import_media, swap_comp, clear_render_queue, still_job, mp4_job, start_render, save. Tambah helper di sana, naikkan VERSION + riwayat di README. `claude_lib` dimuat ulang setiap klik (tanpa restart Resolve).

## 3. Kerja berbasis file
- Comp Fusion digenerate dari Python (`toolkit/fusion-kit/fgen.py`) di container atau VM perangkat, lalu `ImportFusionComp` di Resolve.
- Tekstur (Pillow/numpy), audio (scipy/ffmpeg), LUT (.cube) semua dibuat sebagai file.
- QA tanpa Resolve: simulator numpy + Lua (`qa_*.py` di proyek Oppo, Komodo, Pixel XL) meniru node Fusion yang dipakai, menghasilkan contact sheet. Hasilnya cocok dengan Resolve dan menangkap bug sebelum Resolve dibuka.

## Jebakan API yang sudah terbukti
- `ImportFusionComp` (21.1) mengganti isi comp aktif **di tempat** dan mempertahankan namanya. Jangan rename dulu.
- `DuplicateTimeline` menyimpan comp yang independen (aman untuk backup).
- `comp.Render()` meninggalkan dialog modal "Render completed!" yang membuat semua panggilan API gagal sampai ditutup (WM_CLOSE). **Jangan pakai comp.Render()**; render lewat Render Queue.
- `AppendToTimeline` mengabaikan `recordFrame` untuk klip subtitle. Hapus + tambah ulang 80 subtitle pernah membuat Resolve crash. Tidak ada API untuk gaya subtitle.
- Still image mengabaikan startFrame/endFrame (selalu 150 frame). Untuk tepat 1 frame: `clip.SetMarkInOut(0,0)` lalu AppendToTimeline tanpa start/end.
- `endFrame` bersifat eksklusif; salah hitung = celah hitam 1 frame di setiap potongan.
- Color page: `AddColorGroup` + `TimelineItem.AssignToColorGroup`; `GetPreClipNodeGraph`/`GetPostClipNodeGraph` masing-masing mulai dengan 1 node; `Graph.SetLUT(1, path)` jalan setelah .cube disalin ke `C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT\<sub>\` + `project.RefreshLUTList()`. **Tidak ada SetNodeLabel**: label node diisi manual.
- `MediaPool.RelinkClips` mengembalikan True tapi tidak memindah item Subtitle; solusi: ImportMedia file baru, hapus item lama.
- `VideoQuality=16000` ditolak untuk H264_NVIDIA. Format render kembali ke default setelah restart.
- `p.ExportCurrentFrameAsStill` di Color page = still QA cepat tanpa render. Untuk still resmi pakai render_stills di Render Queue.

## Jebakan jendela (Windows)
- Membuka aplikasi Resolve lewat computer-use saat Resolve sudah jalan **membuka instance kedua**. Cek `tasklist /fi "imagename eq Resolve.exe"` dulu (instance crash bisa tertinggal).
- `launch_resolve` membuka Resolve diminimalkan di belakang. Bawa ke depan via ctypes user32 (cari MainWindowHandle, ShowWindow 9, AttachThreadInput + SetForegroundWindow).
- Resolve pernah menutup sendiri tepat setelah setup() dan setelah render; launch_resolve membukanya lagi dan proyek utuh.

## Transfer file ke PC
- `device_commit_files` tepat setelah menulis file bisa mengirim versi LAMA. Tunggu ~10 s, lalu cek md5 di perangkat.
- File besar: tar dipecah 23 MB, satu panggilan commit, lalu `cat` + `tar x` di VM perangkat, cek md5 gabungan.
- Folder kerja di PC tidak mengizinkan hapus dari sesi: timpa file, jangan hapus. Sisa `_kirim` dibersihkan manual.
- Mount VM bisa telat setelah menulis tekstur (FileNotFoundError): jalankan ulang saja.
- `/mnt/project-files` meng-encode ulang PNG dan me-remux MP4 (md5 beda, piksel/stream sama): verifikasi per piksel, bukan md5.

## Unduhan dari PC
- Container dan device_bash tidak punya internet umum. `run_script_unsafe` Resolve punya jaringan penuh: jalankan `python.exe <script>` terpisah (Popen detached).
- Mixkit, Freesound (preview CC0), situs resmi brand, CDN press kit bisa lewat cara ini. Pixabay menolak urllib (403).
- Mode otomatis menolak yt-dlp lewat run_script_unsafe. Solusi: skrip + wheel yt-dlp + `.bat` yang diklik pemilik.
