# 13 · Voiceover (ElevenLabs dan alternatif)

## Setelan yang dipakai
- Suara: "Andra - Indonesian Gaming Narrator" (Voice Library, PVC), voice id `VFXc6JwNno9BE0o1QwdU`.
- Model Eleven v4, stability 0,5, similarity 0,75.
- VO ekspresif: tag v4 `[mischievously]`, `[sighs]`, `[laughs]`, `[deadpan]`, `[excited]`, `[sad]`, `[sings]`; "..." untuk jeda.
- Angka dan satuan ditulis sebagai ucapan bahasa Indonesia ("dua puluh lima ribu").

## Kebiasaan halaman TTS
- Editor TipTap: Enter (paragraf baru) TIDAK tercatat. Ketik seluruh naskah sebagai **satu paragraf**. Cek penghitung "N / 100,000" sebelum generate.
- Satu klik "Generate speech" menghasilkan 2 take dengan harga satu.
- Unduhan: pilih WAV 48 kHz. Tombol Download membuka dialog Save Windows milik aplikasi Claude yang tidak bisa ditekan oleh Claude: pemilik menekan Save, lalu skrip watcher (`pindah_vo.py` di proyek Poco M3) memindahkan file dari Downloads ke folder video.

## Lisensi paket gratis
- Tanpa lisensi komersial; judul video wajib memuat "elevenlabs.io".
- Voice Library tidak tersedia lewat API di paket gratis (otomatisasi penuh butuh paket berbayar).
- Eleven Music gratis: generate bisa, unduh tidak.

## Edit VO
- `vo_edit_poco.py`: atempo 1,15 + jeda dibatasi, beat komedi diberi ruang (jangkrik setelah punchline, jeda drum roll, gap untuk baris nyanyi).
- Normalisasi: VO -15/-16 LUFS.

## Alternatif
- **AI Speech Generator** bawaan Resolve 21 (TTS / clone suara dari ~10 s rekaman) — tanpa batasan judul, cocok kalau mau lepas dari paket gratis ElevenLabs.
- VO rekaman sendiri (pemilik), dipakai apa adanya (Pixel 11 Pro).
- Narasi teks tanpa VO (Komodo): kartu teks + musik + SFX.
