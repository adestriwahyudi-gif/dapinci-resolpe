# Nama asli (id) efek DaVinci Resolve 21.1 untuk skrip

Semua sudah dicoba lewat skrip di Resolve Studio 21.1.0.14 pada 30 Desember 2026, kecuali yang diberi tanda (belum).

## Transisi lewat `item.AddTransition({...})`
`{'type': NAMA, 'category': 'simple'|'fusion'|'ofx', 'position': 'start'|'end', 'alignment': 'center', 'duration': frame}`
- fusion: Zoom In and Out, Zoom In, Camera Shake, Drop Warp, Glitch, Block Glitch, Brightness Flash, Warp, Spin, Rotate, Mosaic, Cube, Circles, Slide Up, Slice Push, Noise Dissolve, Tunnel of Light, Cross Dissolve
- simple: Cross Dissolve, Smooth Cut, Dip To Color Dissolve, Blur Dissolve, Additive Dissolve, Non-Additive Dissolve, Push, Slide, Split, Radial/Band/Edge/Center/Clock/Spiral/X/Venetian Blind Wipe, Barn Door, Diamond/Arrow/Cross/Oval/Hexagon Iris, Star, Heart
- ofx: Burn Away
- Pengaturannya: `c = t.GetFusionCompByIndex(1)`, lalu node Group. Zoom In and Out: Input7 = Zoom Scale (bawaan 0.938), Input1 = Zoom Position, Input2 = Motion Blur, Input3 = Quality, Input4 = Shutter Angle.
  Camera Shake: Input8 = Shake Speed, Input15 = Shake Strength, Input10 = Motion Blur. Drop Warp: Input1 = Warp Scale. Brightness Flash: Input1 = Brightness, Input2 = Saturation.
- `GetItemListInTrack` ikut mengembalikan transisi. Saring dengan `GetType() == 'video'`.

## Klip di timeline
- `SetSpeed({'Percentage': 50.0})`: panjang klip tetap. Dengan `'RippleTimeline': True` klip memanjang, tetapi klip di trek lain ikut terpotong (trek yang dikunci aman).
- Freeze lewat `SetSpeed` 0 menampilkan frame TERAKHIR dari potongan. Lebih tepat: `TimeStretcher` di Fusion dengan SourceTime tetap (fungsi `beku` di fus.py).
- `SetProperty('RetimeProcess', resolve.RETIME_OPTICAL_FLOW)`, `SetProperty('MotionEstimation', resolve.MOTION_EST_ENHANCED_BETTER)`
- `SetProperty('DynamicZoomEnabled', True)`, `SetProperty('DynamicZoomEase', resolve.DYNAMIC_ZOOM_EASE_IN_AND_OUT)`
- `AppendToTimeline`: `endFrame` tidak ikut dihitung (0 sampai 60 = 60 frame). Foto diam selalu jadi 5 detik, jadi untuk judul pakai video transparan (`dasar_transparan.mov`, ProRes 4444) sebagai alas comp.
- `InsertFusionTitleIntoTimeline('Text+')` selalu masuk ke V1 di posisi playhead.

## Follower (`StyledTextFollower`)
- Order: 0 kiri ke kanan, 1 kanan ke kiri, 2 dari tengah, 3 dari luar, 4 acak satu-satu, 5 acak penuh, 6 kurva, 7 otomatis (bawaan). DelayType 1 = antar huruf. Delay = frame antar huruf.
- Yang dianimasikan: CharacterOffset (titik), CharacterSizeX/Y, CharacterSpacing, CharacterAngleZ, WordSizeX/Y, WordOffset, Opacity1, SoftnessX1/SoftnessY1 (nyalakan SoftnessOnFillColorToo1).
- Sambungkan ke Text+: `StyledText = Input { SourceOp = "...Follower", Source = "StyledText" }`. Blur gerak ada di Text+: MotionBlur 1, Quality 8, ShutterAngle 180.

## Node Fusion
- Speed ramp: `Dimension.OpticalFlow` lalu `TimeStretcher` (SourceTime diberi kunci; InterpolateBetweenFrames 0 Nearest, 1 Blend, 2 Flow)
- `DepthMap` (Mode, DepthMapPreview, FarLimit, NearLimit, Gamma, Invert), `Relight` (LightingMode 0 arah, 1 titik, 2 sorot; LightSource, LightHeight, Brightness, Reach, Contrast, ShadowSoftness), `CornerPositioner` (TopLeft, TopRight, BottomLeft, BottomRight, MappingType 1 perspektif)
- ResolveFX: awalan `ofx.com.blackmagicdesign.resolvefx.` dan gambar masuk lewat `Source`:
  - AnalogDamage: pluginPreset (PRESET_CLEAN_VHS, PRESET_OLD_VHS, PRESET_SECURITY, PRESET_1960S_BW, PRESET_EARLY_TV) diabaikan kalau dipasang lewat file .comp, jadi isi parameternya satu per satu. Bawaannya bingkai TV 4:3: pakai scanAspect 1.7778, scanHShift 0, scanVShift 0, scanVScale 1, scanOverscan 0.9 (di atas 1 gambar mengecil), lalu zoom klipnya 1.10
  - Glow: threshold, spread, hvRatio, brightness, colorRed/Green/Blue, outputSelection
  - Lightray: threshold, xyPosition, length, soften, brightness, raysDirection RAYS_BEARING_RADIAL. Hasilnya berlatar hitam pekat, jadi klip judulnya wajib Composite Mode Screen.
  - MotionTrails: trailLength, dropoff. Mirror: mirrorPlacement MIRROR_PLACEMENT_KALEIDOSCOPE / _ROSETTE / _INDIVIDUAL, kaleidoscopeSize, kaleidoscopeSides, kaleidoscopeAngle, angle1
  - EdgeDetect: edgeWidth, Brightness, RGBColorRed/Green/Blue. CameraShake: MotionScale, SpeedScale, RAmpl, ZoomCrop, MotionBlurAmt
  - NoiseReduction: neighbourhoodWidth, temporalLumaThresh, temporalChromaThresh, spatialLumaThresh, spatialChromaThresh. CinematicHaze: atmStrength, atmDensity, atmScattering. FilmDamage, PrismBlur (BlurStrength, AberrationStrength), StopMotion (frameRepeat)
- Font yang dipakai: Poppins (semua tebal), Courier Prime, Segoe Script. Font yang tidak terpasang diam-diam diganti font lain, jadi cek dulu.

## Fakta tambahan dari pembuatan trailer (semua terbukti di Resolve 21.1.0.14)
**Waktu**
- Comp pada klip yang diperlambat, dipercepat, atau beda fps berjalan dalam frame SUMBER. Kalikan semua kunci dengan (frame sumber / frame timeline): `Comp(n, skala=...)` di fus.py sudah melakukannya.
- `MediaPoolItem.SetClipProperty('FPS', '30')` membuat klip 25 fps diputar 30 fps, gerak zoom jadi mulus.
- `Dimension.OpticalFlow` + `TimeStretcher` sekitar 0,4 detik per frame saat render. Pakai seperlunya.

**Bentuk dan posisi**
- Lebar 1 em Poppins = 0,5695 x Size (bagian dari lebar layar). Tinggi huruf besar 0,708 em, titik tengahnya 0,0306 em di atas Center.
- EllipseMask: Width dan Height sama = lingkaran. RectangleMask: Height dihitung dari TINGGI gambar.
- PolylineMask beranimasi: BezierSpline dengan `Flags = { Linear = true, LockedY = true }` dan `Value = Polyline { Closed = true, Points = { { Linear = true, X = , Y = } } }`, X dan Y dihitung dari tengah layar (kelas `Poli` di fus.py).
- Kotak di belakang teks: `Enabled4 = 1, ElementShape4 = 2, Level4 = 0, ExtendHorizontal4, ExtendVertical4, Round4, Red4, Green4, Blue4, Opacity4`.
- Transform dengan Size mendekati 0 membuat render macet (kanvas raksasa). Mulai dari 0,5 lalu pudarkan. `Edges = 3` = pinggir bercermin.
- Tilt negatif di halaman Edit menurunkan gambar: tilt = -(540 - y_tengah) x zoom.

**Lain-lain**
- Trek subtitle: `AppendToTimeline` SRT PALING DULU di timeline kosong (31 baris jatuh tepat), beri nama, matikan, kunci (`SetTrackLock('subtitle', 1, True)`), baru susun yang lain.
- `SetName` menolak tanda ":". `ImportFusionComp` mengganti comp yang ada. `SetRenderSettings` kadang membalas False padahal jobnya benar: cek `GetRenderJobList`.
- Drop Warp perlu `alignment: 'right'` kalau klip berikutnya tidak punya sisa frame di depan.
- Glow tunggal pada benda kotak menghasilkan pita keras. Beri titik cahaya kecil yang lembut, itu yang dijadikan garis lensa.
- Frame pertama sumber kadang hitam di Resolve walau di pemutar lain tidak. Mulai dari frame 1 dan pindai frame hitam di hasil render.
- Judul jadi preset (sudah dicoba): MacroOperator di file `.setting`, taruh di `Templates\Edit\Titles\<nama>` (lihat preset.py). Di dalamnya
  `comp.RenderEnd` ikut berubah kalau klipnya dipotong, jadi animasi keluar bisa dihitung dari sana.
- Ganti warna atau gambar di tengah animasi: pakai `Dissolve`, bukan Merge bertumpuk. Dengan Merge, tepi lembut gambar bawah tetap terlihat sebagai garis warna.
- Jarak antar baris di video tegak: rasio layar = `comp:GetPrefs("Comp.FrameFormat.Width")/comp:GetPrefs("Comp.FrameFormat.Height")`, pakai untuk merapatkan posisi Y.
