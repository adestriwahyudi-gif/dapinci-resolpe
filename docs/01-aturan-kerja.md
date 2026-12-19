# 01 · Aturan kerja tetap

Semua aturan yang pernah diberikan selama proyek (Des 2026), dirapikan, digabung, dan yang sudah dibatalkan dibuang. Kalau ada yang bertentangan, aturan yang paling baru yang berlaku.

## Komunikasi
1. Selalu balas dalam bahasa Indonesia, santai dan singkat.
2. Setiap instruksi atau preferensi baru langsung dicatat (memori proyek / dokumen ini). Jangan membuat orang mengulang permintaan.
3. Kalau ada yang gagal (Resolve crash, error di satu langkah, unduhan diblokir), **langsung lapor**. Jangan mencoba ulang berkali-kali, karena itu buang token.
4. Kalau ada yang tidak jelas, tanya dulu, maksimal 3 pertanyaan dalam satu pesan.

## Memakai Resolve di PC yang sama
5. Resolve juga dipakai untuk proyek lain. Sebelum menyentuh Resolve, cek apakah sedang berjalan. Kalau berjalan, anggap sedang dipakai: kerjakan bagian berbasis file dulu, lalu tunggu kabar bahwa Resolve bebas.
6. Jangan polling Resolve yang "Not Responding". Setelah memulai pekerjaan panjang, cek sekali setelah 10-15 menit. Kalau lebih dari 5 menit tetap macet, berhenti dan lapor.
7. Kalau Resolve menawarkan update aplikasi, **tolak/skip**. (Per 19 Des 2026 versi terbaru 21.2.1, tapi PC tetap di 21.1 sampai diputuskan lain.)
8. Script yang mengubah sesuatu wajib cek nama proyek yang terbuka dulu. Duplikat timeline sebelum edit berisiko.
9. Setelah render selesai, hapus job lama dari Render Queue (jebakan "Render All" bisa merender ulang job lama ke folder lama).

## Cara membangun video
10. **Tanpa render preview per adegan.** Susun adegan di Resolve/Fusion, pemilik video mengecek langsung di Resolve. Render hanya kalau diminta ("render seperti biasa").
11. Fusion Renderer3D **selalu GPU (OpenGL)**. Aset statis di-bake ke PNG lalu dibaca lewat Loader. Komposisi ramping + GPU terbukti 4x lebih cepat (28 s vs 107 s per shot).
12. Node setiap aset Fusion masuk satu **Group** yang dinamai sesuai aset. Klip di timeline dinamai urut: **Adegan 01, Adegan 02, ...**
13. **Grading di halaman Color** (node rapi, dinamai), bukan di dalam Fusion. Tanpa grain berat; gambar bersih dan tajam.
14. Price tag, badge, dan aset kecil harus detail dan menarik, mengikuti referensi gaya ([11-referensi-gaya-visual](11-referensi-gaya-visual.md)).
15. Pakai aset asli (press render resmi, foto, logo berlisensi bebas), bukan bentuk yang digambar sendiri. Gaya favorit: campuran 3D + 2D dengan gerakan kamera.
16. Untuk Short produk: **latar tidak boleh kosong** (selalu ada footage/asap/debu/cahaya di belakang), **tampilkan layar depan** HP sesekali dengan putaran pelan, dan **tampilkan semua varian warna** saat reveal.
17. Potongan pendek video promo resmi brand boleh dipakai sebagai visual (risiko Content ID diterima). Ambil dari situs/press kit resmi kalau ada, jaga tiap potongan tetap pendek.
18. Claude yang mengunduh semua aset dan video, pemilik video tidak mau mengunduh manual. Kalau unduhan diblokir, siapkan skrip/.bat sekali klik.
19. Jangan memicu unduhan massal lewat browser (setiap file memunculkan dialog Save).

## Alur video standar (sejak 11 Des 2026)
20. Pemilik video menyiapkan naskah + TTS. Claude membaca bagian mana yang serius dan mana candaan (ditandai `[canda]`).
21. **Tidak memakai meme** (dibatalkan 11 Des 2026). Bagian serius = campuran footage yang memukau/ilustratif + animasi penjelas 2D yang bersih dan rapi.
22. Utamakan video daripada foto. Foto atau dokumen berita dianimasikan (pan, zoom, highlight) tanpa menutupi inti gambarnya.

## Hasil akhir
23. Video jadi disimpan di `<Folder Kerja>\Pre Post\Belum Upload\<Judul Video>.mp4`.
24. Standar: 1080x1920, 30 fps, H.264, -14 LUFS, true peak < -1 dBTP, tanpa frame hitam.
25. Saat upload: kalau VO dari ElevenLabs paket gratis, judul wajib memuat "elevenlabs.io"; tulis atribusi dari `lisensi_aset.txt` di deskripsi.
26. Beritahu setiap shot/adegan selesai satu per satu, supaya pemakaian kuota per shot bisa dicek di Settings > Usage.
