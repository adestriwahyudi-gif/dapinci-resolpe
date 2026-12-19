# 03 · Workflow Resolve yang efektif + shortcut

## Setup sekali
- Preferences > User > Project Save and Load: **Live Save** + **Project Backups** aktif.
- Proyek Shorts: 1080x1920, 30 fps. Banyak video sekaligus? Satu timeline per video (Stacked Timelines), render lewat Render Queue.
- Playback berat: Generate Proxy / Optimized Media, Render Cache Smart, proxy timeline Half/Quarter, Render in Place untuk FX berat.
- Font Poppins/Montserrat harus terinstal di Windows (font Reactor tidak muncul di daftar font subtitle). Restart Resolve setelah instal.

## Color management
- DaVinci YRGB Color Managed, working space DaVinci Wide Gamut / Intermediate, output **Rec.709 Gamma 2.4**.
- Urutan node: NR (UltraNR + temporal) > balance/exposure > kontras > saturasi > sekunder (Magic Mask, window, ColorSlice, Color Warper) > look (LUT / Film Look Creator) > output.
- Pakai group (pre-clip, post-clip, timeline) dan shared node supaya konsisten. Baca waveform/parade/vectorscope, bukan mata saja.
- 21: Magic Mask render-in-place menghemat GPU. Detail grading untuk Short: [07-color-grading](07-color-grading.md).

## Edit cepat
- Edit berbasis teks (transcribe), IntelliScript untuk konten bernaskah, IntelliCut hapus hening, SmartSwitch untuk podcast.
- Detect Music Beats + snap, Music Editor untuk menyesuaikan panjang lagu.
- Animated Subtitles untuk sosial media, Smart Reframe / timeline vertikal untuk 9:16.

## Audio
- Dialogue Separator / Voice Isolation, Dialogue Leveler, Ducker FX, Audio Assistant.
- Target loudness: YouTube/streaming **-14 LUFS**, podcast -16, broadcast EBU R128 -23; true peak -1 dBTP.
- Final cepat: Deliver > Normalize Audio -14 LUFS. Untuk Short dari pipeline: 2-pass loudnorm di `mkfinal.py` (lihat toolkit).

## Shortcut (Windows Ctrl = Mac Cmd)
**Edit**: J/K/L putar, I/O in-out, A select, B blade, T trim, W dynamic trim, Ctrl+B potong di playhead, Shift+Backspace ripple delete, Ctrl+Shift+[ / ] ripple trim ke playhead, F9 insert, F10 overwrite, F11 replace, F12 place on top, Shift+F12 append, N snapping, Ctrl+Shift+L linked selection, D enable/disable klip, Ctrl+R retime, Ctrl+T transisi, M marker, Alt+V paste attributes, Shift+Z zoom to fit, Y pilih ke depan.

**Color**: Alt+S serial node, Shift+S node sebelum, Alt+P parallel, Alt+L layer, Alt+O outside, Ctrl+D matikan node, Shift+D bypass grade, Shift+H highlight, Ctrl+Alt+G grab still, = grade sebelumnya.

**Fusion**: Shift+Space tambah tool, 1/2 tampilkan di viewer. Ctrl+Alt+K atur keyboard.

## Inspector
Kolom angka: klik sekali, ketik, Return. **Jangan Ctrl+A** di sana (memilih semua klip timeline).
