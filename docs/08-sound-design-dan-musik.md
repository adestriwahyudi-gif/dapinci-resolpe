# 08 · Sound design dan musik

## Hierarki
VO > SFX kunci > musik > ambience. Musik di-duck di bawah VO (sidechain/Ducker). Cek di speaker HP (80 Hz-8 kHz).

## Level yang terbukti
| Elemen | Level |
|---|---|
| VO | -15 / -16 LUFS (loudnorm), kompres + limit |
| Musik | ~-29 LUFS di bawah VO (gain -17 s/d -22 dB tergantung lagu) |
| SFX | puncak maks -4 dBFS, diukur dari 400 ms terkeras vs VO |
| Mix referensi | -14 s/d -17 LUFS, master final -14 LUFS TP < -1 |

## Musik per mood (template produk)
- Intro/fitur: misteri/teknologi.
- Mulai "Tapi...": tegang/gelap, atau breakdown.
- Reveal + CTA: cerah/teknologi.
- Offset lagu berlanjut antar adegan di track yang sama.
- Upgrade: tahan musik sampai titik balik, masuknya musik itu sendiri jadi "lift"; pasang **drop** lagu tepat di impact reveal (Oppo: drop di 48,25 s = adegan 15).
- Hening asli (bukan sekadar pelan) di "TAPI..." terasa kuat (Komodo).

## Aturan SFX
- SFX bertingkat, **satu boom utama** di reveal.
- Whoosh hanya di gerakan nyata (kamera), bukan di setiap potongan.
- Riser hanya sebelum sesuatu yang besar.
- 200-500 ms hening sebelum reveal.
- SFX 1-2 frame sebelum/sesudah visual.
- Tanpa suara kartun di topik keuangan serius.
- Ambience jangan restart di setiap potongan.
- Pemetaan: pop di badge, ui_click di ring, ding di poin positif, error di poin minus, stamp, cash di harga, impact + chime di reveal brand.

## Sound komedi
- Satu suara kuat per gag, 3-4 gag per 30 s, maks satu gag per bagian naskah.
- Impact +2..+5 frame setelah beat; build-up (drum roll, riser) 10-30 frame sebelum; realisasi 20-40 frame sesudah.
- Hening canggung >= 60 frame lalu satu jangkrik.
- Sad trombone ~0,4 s setelah gagal. Record scratch + musik berhenti sebelum twist.
- Muffle VO/musik sebagai gag (speaker ditutup jempol), lalu buka lagi sebagai callback.
- Lagu ironis 2-4 s. Drum roll + sorak yang dipotong mendadak = antiklimaks.
- Duck musik 1-2 s di bawah SFX. EQ SFX +3..+6 dB di 2-5 kHz, HPF 100-150 Hz.
- Hindari banjir SFX dan suara stok yang terlalu sering dipakai.

## Pola RyanRandom (30 Short)
- Skit: musik baru masuk setelah setup (13-39 s). Text story: lagu dari detik 0.
- >= 11/30 memakai 0,2-1,5 s hening total lalu satu pukulan rendah sebelum punchline.
- SFX jarang (crash, slap, sting), tanpa whoosh per potongan.
- Loudness rata-rata -16,3 LUFS; -14 kita lebih baik.

## Musik dan hak cipta
- Short **> 60 s** dengan klaim Content ID aktif **diblokir global**. Video > 60 s: hanya musik bebas klaim (Mixkit, YouTube Audio Library, Pixabay, original).
- Lagu populer hanya di Short <= 60 s, dari file yang disediakan pemilik atau ditambahkan lewat sound picker aplikasi YouTube. Claude tidak me-rip lagu.
- Musik klasik domain publik (mis. Chopin Marche funèbre, rekaman CC0) boleh.
- Eleven Music paket gratis: generate bisa, unduh tidak diizinkan.
- Lagu "dinyanyikan" VO: pakai tag `[sings]` di TTS di atas bed musik bebas lisensi, pitch disesuaikan ke nada yang ditahan.

## Pustaka
Ambil dulu dari Pustaka Audio ([12-aset-lisensi-dan-pustaka](12-aset-lisensi-dan-pustaka.md)).
