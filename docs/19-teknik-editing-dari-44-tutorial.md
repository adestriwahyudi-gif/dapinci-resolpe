# 19 · Teknik editing dari 44 tutorial (dan cara menjalankannya lewat skrip)

Rangkuman dari satu playlist YouTube berisi 44 tutorial DaVinci Resolve milik *Sergio Mota | Academy*
([playlist](https://www.youtube.com/playlist?list=PLANur_n6I_vAGjwsVjVVyKLgNwrwlw-aZ)), dipelajari 30 Des 2026.
Semua ditulis ulang dengan kata sendiri. Angka diambil dari layar tutorial. 38 dari 44 teknik sudah dicoba di Resolve Studio 21.1 dalam satu trailer
76 detik; yang tidak dipakai: proxy/cache, green screen, situs stok, stacked timeline, Voice Isolation, dan pemasangan.
Alat siap pakai: [`toolkit/efek-davinci/`](../toolkit/efek-davinci/). Contoh utuh: [`proyek/18-trailer-channel-game/`](../proyek/18-trailer-channel-game/).

## Pilih efek dari momennya

| Momen | Teknik | Lama |
|---|---|---|
| 2 detik pertama | judul di belakang tokoh + slow motion, atau cepat-lambat-cepat | 2-3 s |
| Tokoh baru | freeze frame + potongan tokoh + nama raksasa di belakangnya | 1,5-3 s |
| Pukulan, lompatan | speed ramp melambat tepat di hantaman, Drop Warp atau guncangan | 0,3-1 s |
| Tempat dan tahun | kata naik dari balik garis (reveal) | 1,5-2,5 s |
| Seram | teks mengetik, gaya CCTV, kedip, hening lalu kejutan | 1-3 s |
| Pembuka bab | video di dalam huruf, lalu masuk lewat satu huruf | 2-3 s |
| Kalimat penting | kata besar yang menajam, gambar pelan, tanpa efek lain | 2 s |
| Deretan game atau produk | zoom di ketukan musik, efek kecil yang berbeda tiap potongan | 0,5 s per klip |

Aturan rasa: satu efek per momen, jangan menumpuk dua efek besar. Keyframe selalu diberi ease. Judul yang bergerak selalu memakai
motion blur. Teks harus menyatu dengan gambar (di belakang, menempel, atau ikut cahayanya). Potong di ketukan, dan beri suara untuk tiap gerakan.
Untuk video cerita, 8 sampai 10 teknik per video sudah cukup. Trailer latihan itu memakai hampir semuanya dan terasa padat.

## Teks (Text+ dan Follower)

1. Text+ > klik kanan kotak teks > Follower. Yang dianimasikan ada di **dalam** Follower (Offset, Size, Opacity, Softness), bukan di Text+.
2. `Delay` = jarak frame antar huruf (1-3). Kunci di Spline diberi Ease Out Cubic; Out Back Cubic untuk pantulan kecil.
3. Text+ > Settings: Motion Blur, Quality 8-10, Shutter Angle 180.
4. Keluar = gerakan yang sama dibalik, kira-kira dua kali lebih cepat.

| Gerakan | Isi | Cocok untuk |
|---|---|---|
| naik | Offset Y -0,3 ke 0, Opacity 0 ke 1, 15 frame, Delay 2 | judul biasa |
| besar | Size 0 ke 1, 15 frame, Delay 2 | kata kunci |
| sebar | Character Spacing 0,6 ke 1, atau 1,4 ke 1 supaya merapat | kata megah |
| tajam | Softness 20 ke 0 + Opacity, lalu Soft Glow | kalimat serius |
| fokus | seperti tajam, urutan acak satu-satu | misteri |
| pantul | Offset Y 0,34 ke 0, 20 frame, Out Back, Angle Z 9 ke 0 | lucu |
| celah | kotak masker rapat, kata naik dari bawah | nama tempat, tahun |
| ketik | Opacity 0 ke 1 dalam 1 frame, Delay 2, tanpa motion blur | CCTV, laporan |
| kedip | Opacity 0/1/0/1 tiap 5 frame, acak | lampu, seram |

Neon: salinan hitam = lampu mati, salinan berwarna di atasnya, tiga lapis Glow (kecil, 50-90, 150-200). Lampu rusak = kunci Blend 0/1 tiap 1-2 frame.
Tulisan tangan: MaskPaint menelusuri huruf, kunci Write On. Simpan judul jadi: pilih node > Group > Settings > Save As `.setting` ke folder
`Templates\Edit\Titles`, lalu muncul di Effects > Titles. Generator 14 preset: [`preset.py`](../toolkit/efek-davinci/preset.py), sudah dicoba di video lebar dan tegak.

## Kecepatan, zoom, dan transisi

- **Speed ramp**: cepat sebelum hantaman, lambat saat hantaman, normal sesudahnya. Kurva di Keyframe Editor bisa melewati batas 800% dari menu.
  Motion blur hanya di bagian cepat.
- **Slow motion**: Optical Flow + Enhanced Better. Adegan tenang 15-25%, adegan ramai 50-80%. Jangan melewati potongan.
- **Klip diam**: Dynamic Zoom dengan ease, atau Camera Shake tipis (motion 0,6, speed 0,5, rotation 0,1).
- **Stabilisasi**: urutan coba Perspective, Similarity, Translation. Cropping Ratio lebih kecil = lebih stabil tapi lebih terpotong.
- **Zoom ketukan**: transisi `Zoom In and Out`, 6 frame, tepat di ketukan, pusat zoom di wajah.
- **Freeze**: `TimeStretcher` dengan SourceTime tetap di Fusion, bukan kecepatan 0% (itu menampilkan frame terakhir). Animasi lain di comp tetap jalan.
- **Hantaman**: `Drop Warp` 8-10 frame. **Glitch** hanya 3-6 frame. **VHS** 2-4 detik sebagai kenangan, 0,5 detik sebagai aksen.
- **Video dalam huruf**: video di atas (Composite: Foreground), teks tebal di bawahnya (Composite: Alpha), latar paling bawah.
- **Sapuan benda**: benda melintas menutup layar, masker mengikuti tepinya, klip berikutnya ada di bawah.
- **Zoom ke mata**: kunci posisi pupil dulu, buat lubang berbulu di pupil, adegan berikutnya di bawah, lalu zoom masuk.

## Tracking dan masker

| Yang ditempeli | Alat |
|---|---|
| dinding, papan, layar HP | Planar Tracker (Fusion) atau Surface Tracker (Color) |
| baju, bendera | Surface Tracker dengan jaring titik |
| teks berdiri di dunia 3D | Camera Tracker + Text3D |
| benda bergerak | Classic Stabilizer > Cloud Tracker, atau pelacak planar di `efek.py` |
| tokoh | Magic Mask, satu goresan, lacak dua arah |

- **Teks di belakang tokoh**: V1 gambar asli, V2 judul, V3 gambar yang sama tapi tokohnya sudah dipotong. Tutup 2-3 huruf saja supaya tetap terbaca.
- **Kedalaman**: Depth Map, jauh dikaburkan atau diberi kabut. **Langit**: masker langit, langit baru, lalu samakan warna depannya.
- **Relight**: arah cahaya mengikuti cahaya di gambar, pelan saja, dibatasi masker.

## Warna, suara, dan hasil akhir

- Urutan node: bersihkan noise, koreksi, look (LUT), area per area, glow, tajamkan di akhir.
- Noise: Temporal 5 frame Better ambang 10-19, Spatial hanya chroma. Dipakai untuk footage lama dan rekaman HP.
- Power window: gelapkan sekitar tokoh dengan oval besar yang lembut dan dibalik.
- Ganti satu warna: Hue vs Hue atau Color Warper, dibatasi masker.
- LUT per game lewat **Color Group**: satu node di Post-Clip mewarnai semua klip dalam grup itu.
- Voice Isolation sekitar 80%, jangan 100. Subtitle paling banyak 42 huruf per baris.
- Versi vertikal: duplikat timeline > Use vertical resolution > Smart Reframe. YouTube 1080p H.264 sekitar 16 Mbps, 4K sekitar 65 Mbps.
- Garis hitam gaya film tetap di dalam file 16:9, supaya end screen YouTube tidak ditolak.

## Mana yang bisa lewat skrip (API 21.1)

| Bisa | Harus manual di Resolve |
|---|---|
| kecepatan, freeze, Optical Flow, Dynamic Zoom, stabilisasi | Planar, Surface, dan Camera Tracker (perlu klik titik), diganti pelacak `efek.py` + CornerPositioner |
| transisi beserta setelannya | Magic Mask (goresan), diganti potongan tokoh dari `efek.py` |
| komposisi Fusion utuh dari file `.comp` | gaya subtitle, nama node Color |
| Color Group, LUT, CDL | kurva Hue vs Hue, power window di Color |
| trek subtitle dari SRT, asal masuk paling dulu | Voice Isolation, Smart Reframe |
| ProRes 4444 dengan alpha, render berantai | ganti langit ResolveFX, diganti masker + klip langit sendiri |
| masker pena beranimasi, Depth Map, Relight, Noise Reduction, Analog Damage | |

Nama asli (id) semua node, preset, dan transisi: [`toolkit/efek-davinci/fusion-id.md`](../toolkit/efek-davinci/fusion-id.md).

## Daftar video

1. [speed ramp](https://www.youtube.com/watch?v=nO4gAUv8Zyo)
2. [planar tracker](https://www.youtube.com/watch?v=YDgTZmxGeXY)
3. [transisi sapuan masker](https://www.youtube.com/watch?v=7nLEsjllPH0)
4. [Magic Mask](https://www.youtube.com/watch?v=HAlfApCFQwI)
5. [motion blur di Fusion](https://www.youtube.com/watch?v=ovTCaoE0hwM)
6. [fitur Studio](https://www.youtube.com/watch?v=DYU3YvK56mo)
7. [proxy dan cache](https://www.youtube.com/watch?v=mf_8mrxq1OA)
8. [Dynamic Zoom](https://www.youtube.com/watch?v=o6rnuaJlB9M)
9. [animasi teks](https://www.youtube.com/watch?v=XVqGWCFHiVE)
10. [stabilisasi](https://www.youtube.com/watch?v=Y1CImnDVH9A)
11. [power window](https://www.youtube.com/watch?v=EA1NX0mxzhw)
12. [efek teks](https://www.youtube.com/watch?v=rXA7JBzmlWI)
13. [efek halaman Color](https://www.youtube.com/watch?v=T1HLdtoxSwk)
14. [camera tracker](https://www.youtube.com/watch?v=hqiy-fje84g)
15. [green screen](https://www.youtube.com/watch?v=tNeUs79W8eA)
16. [subtitle](https://www.youtube.com/watch?v=4_nUPV6mBxQ)
17. [dasar teks](https://www.youtube.com/watch?v=CXHOwEHVA5k)
18. [video di dalam teks](https://www.youtube.com/watch?v=RR0elhXIB3A)
19. [depth map](https://www.youtube.com/watch?v=qHtjxyu_Jsk)
20. [flare, tepi menyala, dunia ganda, guncangan, sinar](https://www.youtube.com/watch?v=l1ZwAZHEN6M)
21. [export](https://www.youtube.com/watch?v=6IprQEFwtWE)
22. [video vertikal](https://www.youtube.com/watch?v=pLhGocq9NRI)
23. [setelan export](https://www.youtube.com/watch?v=VNuMz9AgcF4)
24. [situs stok](https://www.youtube.com/watch?v=Kk2eDaT1D-s)
25. [surface tracker](https://www.youtube.com/watch?v=50Rfs6unex4)
26. [teks reveal](https://www.youtube.com/watch?v=aTMIfOZ0X68)
27. [freeze frame](https://www.youtube.com/watch?v=bMqJyQ9Vluw)
28. [slow motion](https://www.youtube.com/watch?v=d8oT028f5OY)
29. [Follower](https://www.youtube.com/watch?v=1kintzkqiFQ)
30. [Follower lanjutan](https://www.youtube.com/watch?v=Ez1On4OmqSE)
31. [teks kata per kata](https://www.youtube.com/watch?v=LKpwPxPB9Xg)
32. [noise reduction](https://www.youtube.com/watch?v=AFXZ8d5clN8)
33. [efek mengikuti musik](https://www.youtube.com/watch?v=KLlaFN6BUcQ)
34. [ganti langit](https://www.youtube.com/watch?v=CsDT-T6snfU)
35. [zoom ke mata](https://www.youtube.com/watch?v=HRDxk6JRKYo)
36. [relight](https://www.youtube.com/watch?v=nlN88ERW4vY)
37. [LUT](https://www.youtube.com/watch?v=fP6xbXstxaE)
38. [ganti warna](https://www.youtube.com/watch?v=-3W44Fr2jCM)
39. [teks menempel pada benda](https://www.youtube.com/watch?v=HnrBGr5FxHE)
40. [stacked timeline](https://www.youtube.com/watch?v=BUfBzKLIdGo)
41. [voice isolation](https://www.youtube.com/watch?v=HBwaxV0IxPw)
42. [simpan judul jadi preset](https://www.youtube.com/watch?v=Ktvvgpo0aC4)
43. pemasangan dan dasar DaVinci Resolve
44. [speed ramp di Keyframe Editor](https://www.youtube.com/watch?v=dyDoa3-FYgg)
