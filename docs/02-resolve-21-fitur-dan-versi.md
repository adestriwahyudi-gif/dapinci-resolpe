# 02 · DaVinci Resolve 21: fitur, versi, dan yang diwarisi dari 19-20

Status per 19 Des 2026. PC kerja memakai **Resolve Studio 21.1** dan sengaja tidak di-update (lihat aturan 7).

## Riwayat versi 21
| Versi | Tanggal | Isi penting |
|---|---|---|
| 21 beta | 13 Apr 2026 (NAB) | Photo page, AI baru, Krokodove di Fusion |
| 21.0 | awal Jun 2026 | rilis final |
| 21.1 | 8 Sep 2026 | **server MCP bawaan untuk asisten AI** (Studio), preset Inspector, 25 angle multicam, transisi di adjustment clip, 25+ tool 3D Krokodove, OpenPBR, konsol Python bawaan, Python 2 dihapus, scripting lanjutan khusus Studio |
| 21.1.1 | 1 Okt 2026 | API scripting asinkron |
| 21.1.2 | 27 Okt 2026 | AI lebih cepat (IntelliSearch, SmartSwitch), OGraf 4x lebih cepat + responsif ke rasio timeline, **API Studio bisa memindah, trim, extend klip, hapus gap/hening, copy atribut, atur efek dan parameter grading**, scripting Photo page |
| 21.2 | ±5 Nov 2026 | LUT Gen 6, asisten AI di Color dan Fusion bisa unduh ekstra, ekspor frame, susun thumbnail grid; perbaikan AddTool/SetInput, OGraf dan Custom Tool |
| 21.2.1 | 2 Des 2026 | **MCP asisten AI dapat "skills" dan integrasi lebih dalam**, perbaikan format SRT, Magic Mask di node ber-keyframe, Film Look Creator flicker di Fusion, banyak perbaikan API |

Kompatibilitas: proyek yang dibuka di 21.x tidak bisa dibuka lagi di 20.3.2. Backup library + .drp dulu.

Layak dipertimbangkan kalau suatu saat update: 21.1.2/21.2 menambah API trim/extend klip dan hapus gap (banyak workaround di proyek ini jadi tidak perlu), dan 21.2.1 memperbaiki ekspor SRT.

## Fitur 21.0
- **Photo page**: grading node untuk foto, Albums, LightBox, RAW native (CR3, RAF, ARW, NEF, ProRAW), impor katalog Lightroom.
- **AI (Studio)**: CineFocus (fokus/bokeh setelah syuting), UltraSharpen, Motion Deblur, Face Age Transformer, Face Reshaper, AI Blemish Removal, IntelliSearch (cari objek, kata dialog, wajah), **AI Speech Generator** (TTS / clone suara dari ~10 s), UltraNR lebih baik.
- **Edit/Cut**: IntelliScript menerima Final Draft/teks biasa, efek Picture in Picture + Video Collage, keyframe ease (loop, pingpong, reverse, bezier 4 titik), klip OGraf HTML + Lottie dengan alpha, smart bin di Cut, timeline compare.
- **Fusion**: Krokodove (70+ grafis, 100+ tool MoGraph), Macro Editor baru (publish ke Edit), modifier Fairlight Animator (audio menggerakkan parameter), USD/Hydra 2.0, Text+ dengan styling per karakter, emoji, color font.
- **Color**: MultiMaster (banyak deliverable HDR/SDR dari satu timeline), Magic Mask render-in-place, tampilan node rows/layer list, stack sampai 8 layer.
- **Fairlight**: folder track. **Deliver**: preset VR180/VR360.
- Umum: Preferences dan Project Settings bisa dicari, media pool bertab, cloud sync ~3x lebih cepat.

## Harga dan kebutuhan
- Studio US$295 sekali bayar, update gratis. Versi gratis: maks UHD 60p, 10-bit terbatas, tanpa sebagian besar AI.
- Windows 10+, CUDA 12.8 / driver NVIDIA Studio 581.57+. 16 GB VRAM untuk AI lanjutan; 32 GB RAM + 12 GB VRAM untuk background render.

## Warisan Resolve 19 (masih inti di 21)
ColorSlice, UltraNR, **Film Look Creator**, IntelliTrack (Color + Fusion), Defocus Background, edit berbasis transkrip, deteksi pembicara, Dialogue Separator, Music Remixer, **Ducker** (musik otomatis turun di bawah dialog), Ambisonics, uVolume VDB, MultiPoly.

## Warisan Resolve 20
IntelliScript, **Animated Subtitles**, Multicam SmartSwitch, Audio Assistant (mix + master otomatis), Voice Convert, SuperScale 3x/4x, Set Extender, **IntelliCut** (hapus hening, pisah per pembicara), Dialogue Matcher, **Music Editor/Extender** (sesuaikan panjang musik), Detect Music Beats, Magic Mask v2, Depth Map v2, palet voiceover dengan prompter, keyframe editor, layout vertikal, Chroma Warp, deep EXR, MultiText, Text+ di sepanjang path, EQ Match, Level Matcher, Chain FX.

Sumber: readme dan siaran pers Blackmagic Design; Newsshooter (21.1.1, 21.1.2, 21.2, 21.2.1); Digital Production (21.1.2, 21.2).
