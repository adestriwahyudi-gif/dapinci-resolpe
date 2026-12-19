# 06 · Fusion, 3D, dan shot sinematik

## Performa (wajib)
- Renderer3D **GPU (OpenGL)**, jangan Software. Shot A kopi: CPU 107 s, GPU 71 s, ramping+GPU 28 s. Video penuh 21 menit -> 9 menit.
- Bake semua set statis ke PNG + Loader. Audit kopi: 3848 tool dalam 10 shot; set kafe (~265 tool) dibangun ulang di 6 shot; papan menu 105 tool -> dipangkas jadi ~1750 tool.
- Satu Text+ dengan ekspresi waktu untuk penghitung, bukan 4 Text+ digit.
- Bloom/Vignette di satu adjustment layer, bukan per shot.
- Hindari Renderer3D untuk shot panjang yang berat; shot F kopi dipindah ke 2D (kanvas 3000 px + Transform pan + Merge zoom).
- Tes comp baru kecil dulu sebelum impor besar.

## Jebakan Fusion
- Ekspresi `iif()` panjang membekukan impor: pakai ekspresi pendek.
- RGB premultiplied: kirim warna*alpha.
- sOutline pada sMerge menggaris semua sub-shape.
- Text+ outline = Enabled2, Thickness2 0,14, OutsideOnly2.
- Transform: atur Pivot saja untuk memutar (Center ikut menggeser).
- Satu Renderer3D untuk beberapa HP yang tumpang tindih salah urut kedalaman di 21.1 (bagian belakang menimpa depan) walau Sorted transparency. Solusi: **satu Renderer3D + satu render refleksi per HP**, di-merge dari belakang ke depan.
- Bidang beam di z -1,2 memotong kedalaman apa pun di dekatnya: jaga props di z >= -0,6.
- Focus plate harus di-clamp atau muncul pita hitam.
- Group: pembaca dari luar harus merujuk tool di dalam group dengan namanya.
- Setelah adegan direvisi manual, jangan generate ulang dari kode tanpa menggabungkan editan manual.

## Batas Fusion (sampaikan dari awal)
- Fusion = rasterizer: kaca/caustic hanya dipalsukan (Reflect + HDRI CC0, Falloff, OpenPBR 21.1).
- Tanpa rig dan fisika (domino = rotasi berwaktu). Volumetrik via Fog3D/Volume Fog/Rays.
- 2.5D (foto jadi 3D) tahan ±10-20 derajat. Model 3D dari foto (AI) menebak sisi tersembunyi.
- Butuh Blender: refraksi kaca asli, fisika, karakter ber-rig, terrain/volumetrik berat.

## Resep berguna
- Kinetic type: Text+ + Follower (21: styling per karakter).
- 2.5D parallax: Magic Mask cutout + ImagePlane3D di beberapa kedalaman + Camera3D push.
- Rute peta: Paint stroke Write On. Dokumen highlight: Rectangle kuning, Multiply.
- Krokodove 21.1: Connect 3D (benang plexus), Tube Create 3D (pita, rel, DNA), Heightfield Create 3D (terrain).
- Fairlight Animator: audio menggerakkan parameter.
- Lottie dengan alpha; transisi di adjustment clip (21.1).
- Teks/callout 3D: garis leader putih tipis + label tebal + sub-baris tipis, pop-in dengan overshoot, menghadap kamera.

## Shot sinematik (gabungan cinema-skill + animasi-3d-resolve)
Kapan: satu shot sinematik / widget motion graphic / title card / b-roll dokumenter, atau 3D untuk Short (produk, foto jadi 3D, hologram UI di footage, karakter).

1. Cek alat diam-diam: konektor Resolve, generator gambar referensi, Blender MCP. Resolve dulu; Blender hanya untuk yang tidak sanggup Fusion.
2. Cek Resolve terbuka dan bebas. Jangan timpa yang asli; comp/timeline baru, simpan tiap tahap, builder .py di folder video.
3. **Frame referensi dulu**, minta persetujuan. Tanpa generator gambar: mock-up PIL (`ref_mock.py`). Lalu plate (latar, subjek cut-out, label, layar).
4. Brief shot + beat sheet dalam frame: teks layar persis, gerak kamera, lampu, finishing, aset, output.
5. Bangun bertahap (satu run_script_unsafe < 60 s per tahap): timeline/comp, aset, material, lampu, kamera, animasi, finishing. GPU, aset statis di-bake, tiap objek di SceneInput sendiri, node dinamai + group per aset, klip "Adegan 01".
6. Cek: still via render queue di frame awal/hero/akhir, contact sheet, safe zone. Tanpa video preview.
7. Render final hanya kalau diminta: ukur 20 frame, beri estimasi (target < 1 jam, jangan > 3 jam), queue_render, cek sekali. Grade di Color page.

Aturan 9:16: subjek di 60% tengah, 20% bawah bebas UI, label disusun vertikal, orbit 10-30° (sinematik) / maks 30-90° (3D), kamera selalu bergerak pelan dengan easing, berakhir di momen diam. Gambar bersih, bloom lembut hanya di bagian terang, key+rim+fill+haze, latar diterangi (jangan 3D di atas hitam). Spesifikasi dan angka dari riset, bukan ingatan.

Pola prompt sinematik yang layak dipakai ulang: subjek + setting, material spesifik, teks layar persis (label tebal + sub-baris tipis), animasi bertiming detik, lampu per fungsi (key/rim/kicker/practical), finishing (grade, bloom, vignette, grain sangat sedikit), koreksi dari render sebelumnya, cek sebelum render.

Template terbaik untuk Short HP: Versus Comparison, HP di pedestal dengan cincin harga LED berputar, reveal kartu HP, mockup layar HP, gaya callout ala stasiun, bar chart / tumpukan uang, rute peta, koran.

Helper: `toolkit/fusion-kit/cs_fusion.py` (create_shot, merge3d, camera_rig, orbit, push_in, animate/pop_in/pop_out/flicker_on/hold_keys, renderer_gl, render_stills, queue_render; diuji di 21.1, 13 Des 2026).
