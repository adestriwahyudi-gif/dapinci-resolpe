# 17 · Paket transisi Fusion (.drfx)

File siap instal: `toolkit/transisi-smooth/Paket Transisi Smooth - 18 Transisi.zip` (berisi `Smooth Transitions Pack.drfx`, CARA INSTAL, DAFTAR TRANSISI, pratinjau simulasi, cadangan .setting manual). Generator: `toolkit/transisi-smooth/gen/`.

Status: dibuat 18 Des 2026, **belum dites di dalam Resolve**.

## Isi (prefix "Smooth")
Zoom In, Zoom Out, Zoom In Out, Zoom Out In, Zoom In Spin, Zoom Out Spin, Zoom In Flash, Zoom Out Flash, Zoom Bounce, Zoom Shake, Zoom RGB, Cross Zoom, Whip Left/Right/Up/Down, Spin Left/Right.
Slider berbahasa Indonesia: Kekuatan Zoom, Kekuatan Blur, Putaran, Kilatan, Guncangan, Pecah Warna RGB, Jarak Geser.

## Instal
Klik dua kali file .drfx (Resolve terbuka), restart Resolve. Transisi muncul di Effects > Video Transitions > Fusion Transitions.

## Cara membuat .drfx sendiri
- .drfx = zip berisi `Edit/Transitions/<Paket>/<Nama>.setting` + `<Nama>.png` (480x270).
- Transisi = GroupOperator; MainInput1 = klip keluar (A), MainInput2 = klip masuk (B), output MainOutput1.
- Waktu: LUTLookup (Anim Curves) Source "Transition", Scale 1 -> Custom tool "Ctl" NumberIn1 = progres; NumberIn2..7 berisi fase ber-easing lewat ekspresi; Custom tool "Prm" menampung slider (InstanceInputs yang dipublikasi).
- Transform Edges = 3 (Mirror), MotionBlur Q12 (putar Q24), ShutterAngle dari slider blur; DirectionalBlur Length dari perubahan per frame via `Tool:GetValue(id, time±0.25)` (menyesuaikan durasi apa pun).
- Cek sintaks Lua + ekspresi per frame di container dengan lupa (`sim.py`), pratinjau numpy (`render_sim.py`).

## Risiko kalau ada masalah
Satuan DirectionalBlur Length / tepi frame gelap saat zoom blur; isolasi kanal BrightnessContrast di Zoom RGB.
