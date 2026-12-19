# 11 · Referensi gaya visual

## Tren editing 2026
Polesan sudah murah (AI/template). Yang menonjol: riset, timing, tekstur (kolase, hand-drawn), dan suara yang disengaja. Kinetic type sebagai visual utama, hybrid 2D+3D, micro-loop.

## Pola dari 21 referensi Pinterest (iklan produk 3D, 2D, faceless bisnis, footage, poster)
- Palet: warna produk + hitam (atau + off-white), **satu aksen** saja.
- Satu ide/kata per layar.
- Potongan ~1 s untuk hype HP, ~3 s untuk premium/penjelasan.
- **Reveal dari gelap** (siluet rim light dulu).
- **Kata/angka raksasa di BELAKANG produk.**
- Sapuan makro + exploded view.
- Varian warna ditumpuk **vertikal** untuk 9:16.
- Badge fitur menyatu di set 3D (pilar/plinth), bukan melayang 2D.
- Ending: lineup + kata kunci besar + CTA ("Komen X").
- Faceless bisnis: foto cut-out grayscale di atas off-white, satu aksen oranye (titik orbit, cincin %, garis bawah swoosh), wordmark serif, uang jatuh, kartu teks hitam sebagai jeda.
- Bagian "Tapi..." di-grade merah tua.

## Referensi Short yang sudah dianalisa
**"Kenapa Warung Ini Jual Steak 500 Ribu"** (bisnis animasi, 84 s, 60 fps, -14,3 LUFS): set 3D (warung/resto/panggung), karakter stick-figure 2D, kamera push/pan terus dengan DOF tipis, hanya 3 hard cut, narasi AI + music bed, caption putih tebal 2 kata di ~70% tinggi, pill kuning ("2x LIPAT"), flip counter, harga dicoret merah, bar chart, gauge, uang terbang.

**Mie Tek Tech "kenapa?"** (44,6 s): pertanyaan + kucing "??" + logo brand muncul tepat saat disebut, latar grid blueprint navy sepanjang video, gambar utama di pita tengah, potongan tiap 1,5-3,5 s (~16 shot), caption ALL CAPS 2-4 kata, beat musik bass berat datar dari 0,5 s.

**Adalah.67 "Kenapa cara berenang paus dan ikan berbeda"** (57,7 s, 60 fps, -13 LUFS): satu dunia kontinu, hanya ~10 hard cut, perubahan dari hewan masuk/keluar + drift kamera + morph. Hewan fotoreal di atas plate fotoreal (god rays bawah air, pantai, karang). **Mata kartun** (kelopak abu setengah, kedip, melirik) = sumber humor. Ikan blur di foreground untuk kedalaman. Doodle putih tangan (lingkaran gelembung, panah). Grade teal cerah tanpa grain. Hook 0-9,6 s hanya suara dengan hening ketat, bed musik dari ~10 s.
Pemetaan ke Resolve: plate dari Pustaka Footage atau rays+partikel Fusion, foto hewan berlisensi di-cut-out, path + Grid Warp atau rig pivot untuk berenang, node group mata kartun, rantai dissolve+warp untuk morph, Polyline write-on untuk doodle, Text+ satu kata.

## Cara mempelajari Short YouTube (yang terbukti)
- Buka di browser bawaan aplikasi Claude (container diblokir YouTube). Set `video.loop = true` supaya autoplay tidak lompat.
- Caption: setInterval membaca `.ytp-caption-segment` sambil diputar 1,5x (fetch timedtext kosong).
- Frame: seek + drawImage ke kanvas, tampilkan sheet di overlay (tanpa innerHTML karena TrustedHTML), lalu screenshot zoom.
- Level audio: WebAudio analyser pada elemen video.
- Jangan pakai ulang pot token timedtext untuk video lain.
- Pinterest: domain diblokir dari container, pakai browser bawaan; trik contact sheet = seek video pin ke 12 titik, drawImage ke kanvas, satu screenshot = 12 frame. Jangan panggil API internal Pinterest. Pin hanya referensi, bukan aset.
