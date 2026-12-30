# dapinci resolpe

Semua ilmu, alur kerja, skrip, dan skill dari proyek **Editor Profesional** (Des 2026): membuat YouTube Shorts
faceless (review HP, explainer "kenapa?", sains hewan, animasi bisnis) di **DaVinci Resolve Studio 21**
dengan bantuan Claude. Isinya sudah dirapikan dan di-upgrade dari catatan kerja harian.

## Isi repo

| Folder | Isi |
|---|---|
| [`docs/`](docs/) | 19 panduan bahasa Indonesia: aturan kerja, fitur Resolve 21, otomasi lewat Claude, alur produksi, Fusion 3D, color, sound, naskah, caption, gaya visual, aset & lisensi, VO, kebijakan YouTube, riset HP 2026, ide konten, transisi, jebakan & solusi, teknik dari 44 tutorial |
| [`skills/`](skills/) | skill Claude buatan sendiri (editor Resolve v2, naskah produk, naskah humor) siap dipasang di akun lain |
| [`toolkit/`](toolkit/) | generator comp Fusion dari Python, hub Claude Build, paket 18 transisi `.drfx`, efek dan judul animasi lewat skrip, pembuat pustaka audio/footage, audit node |
| [`proyek/`](proyek/) | arsip 18 video: skrip generator, naskah, storyboard, daftar lisensi, LUT |
| [`CLAUDE.md`](CLAUDE.md) | aturan untuk sesi Claude yang membuka repo ini |

## Mulai dari mana
1. Baca [docs/01-aturan-kerja.md](docs/01-aturan-kerja.md) (aturan tetap) dan
   [docs/05-alur-produksi-short.md](docs/05-alur-produksi-short.md) (alur dari naskah sampai render).
2. Pasang skill dari [`skills/`](skills/) di Claude.
3. Untuk transisi siap pakai: klik dua kali `.drfx` di dalam
   [`toolkit/transisi-smooth/`](toolkit/transisi-smooth/) (zip), lalu restart Resolve.
4. Untuk otomasi: salin [`toolkit/claude-build/`](toolkit/claude-build/) ke folder kerja, ikuti `README.txt`.

## Catatan penting
- Semua jalur folder memakai placeholder **`D:/Video Kerja`** (dan `C:/Users/NAMA` untuk font). Ganti sesuai PC.
- Repo ini **publik**: tidak berisi media pihak ketiga (musik, SFX, footage, foto press, klip promo), data akun,
  atau kredensial. Skrip pustaka mengunduh ulang aset dari sumbernya; daftar lisensinya ikut disertakan.
- Versi Resolve yang dipakai: Studio 21.1 (rilis terbaru per 19 Des 2026: 21.2.1, sengaja belum di-update).
