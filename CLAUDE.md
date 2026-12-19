# CLAUDE.md

Panduan untuk sesi Claude yang bekerja di repo ini.

- Balas pemilik repo dalam **bahasa Indonesia**, santai dan singkat.
- Aturan kerja tetap ada di [docs/01-aturan-kerja.md](docs/01-aturan-kerja.md). Kalau ada aturan baru dari
  pemilik, tambahkan di sana (yang terbaru menang, aturan yang dibatalkan dihapus atau ditandai).
- Cara Claude mengendalikan Resolve di PC (MCP bawaan, Claude Build, jebakan jendela): [docs/04](docs/04-otomasi-resolve-claude.md).
- Jebakan yang sudah pernah terjadi beserta solusinya: [docs/18](docs/18-jebakan-dan-solusi.md). Cek dulu sebelum debug.

## Repo ini publik
Sebelum commit, pastikan tidak ada:
- jalur folder asli PC atau nama user Windows (pakai `D:/Video Kerja` dan `C:/Users/NAMA`);
- email, data akun/paket, token, API key, password;
- link artifact/dokumen Claude pribadi;
- media pihak ketiga: musik, SFX, footage, foto press, klip promo brand, unduhan YouTube, materi tutorial kreator lain.

Yang boleh masuk: catatan, naskah, skrip, comp, LUT, skill, dan file buatan sendiri.

## Struktur
- `docs/` panduan, `skills/` skill Claude, `toolkit/` alat bersama, `proyek/NN-nama/` arsip per video.
- Proyek baru: buat `proyek/NN-nama-video/` (gen, naskah, lisensi_aset.txt) dan tambah barisnya di `proyek/README.md`.
