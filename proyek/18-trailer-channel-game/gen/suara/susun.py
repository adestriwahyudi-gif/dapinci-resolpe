# susun suara trailer 76 detik: VO rata, musik dengan ducking, SFX pas ketukan. Hasil: klip WAV terpisah + campuran uji
import json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln, os, glob, warnings
from scipy.signal import butter, sosfiltfilt, resample_poly
warnings.filterwarnings('ignore')
SR, DUR = 48000, 76.
O = '/tmp/audio/'; os.makedirs(O, exist_ok=True)
for f in glob.glob(O + '*.wav'): os.remove(f)
met = pyln.Meter(SR)
db = lambda x: 10 ** (x / 20)
def baca(f, a=0., b=None):
    d = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    y = np.frombuffer(d, np.float32).reshape(-1, 2).astype(np.float64); return y[int(a * SR):int(b * SR) if b else None].copy()
def pudar(y, m=.004, k=.03):
    n = min(len(y) // 2, int(m * SR)); q = min(len(y) // 2, int(k * SR)); y = y.copy()
    if n: y[:n] *= np.linspace(0, 1, n)[:, None]
    if q: y[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None]
    return y
lolos = lambda y, hz, jenis='lowpass': sosfiltfilt(butter(4, hz, jenis, fs=SR, output='sos'), y, axis=0)
# ---- VO
M = dict(V1a=0., V1b=3.6, V2=9.7, V3=15.3, V4=19.95, V5=32.1, V6=41., V7=51.1, V8=56.1, V9=68.)
VO, isi = [], np.zeros((int(DUR * SR), 2))
for i, (k, t) in enumerate(M.items()):
    y = baca(f'/tmp/musik/vo/{k}.wav'); y = lolos(y, 70, 'highpass'); y *= db(-14.5 - met.integrated_loudness(y))
    p = np.abs(y).max(); y = np.tanh(y / .8) * .8 if p > .8 else y
    a = int(round(t * 30)) / 30; VO.append((f'VO {i + 1:02d}', a, pudar(y, .005, .05)))
    n = int(a * SR); isi[n:n + len(y)] += y[:len(isi) - n]
# ---- musik: susunan bait (tujuan <- asal)
m0 = baca('/tmp/pc/Pustaka Footage/Pustaka Audio/BGM/11_horor_gelap/horor_gelap_06_sparta_arulo_mixkit370.mp3')
B0 = .02
S = [(0, 8, 0, 0), (8, 18, 32, 0), (20, 28, 24, 0), (28, 32, 32, 0), (32, 40, 16, 0), (40, 48, 64, 0), (48, 50, 72, 0), (50, 54.5, 0, 1), (56, 60, 76, 0), (60, 68, 80, 0), (68, 72, 92, 0), (72, 76, 96, 0)]
mus = np.zeros_like(isi)
for a, b, s, rendah in S:
    x = .012; p = m0[int((B0 + s - x) * SR):int((B0 + s + b - a + x) * SR)]; p = p[:int((b - a + 2 * x) * SR)]
    if rendah: p = lolos(p, 420)
    p = pudar(p, .012, .024 if b not in (18, 54.5, 76, 50) else {18: .12, 54.5: .5, 76: 1.6, 50: .02}[b]); n = int((a - x) * SR); q = max(0, -n); mus[n + q:n + len(p)] += p[q:][:len(mus) - n - q]
ker = lambda y, a, b: met.integrated_loudness(y[int(a * SR):int(b * SR)])
# tiap bagian diratakan ke sasaran tanpa VO, lalu dikecilkan waktu ada VO
T = [(0, 8, -21), (8, 18, -15), (20, 28, -18), (28, 32, -13.5), (32, 40, -20), (40, 50, -22), (50, 56, -26), (56, 60, -18), (60, 68, -13), (68, 72, -16), (72, 76, -16)]
g = np.ones(len(mus))
for a, b, s in T:
    k = ker(mus, a, b); g[int(a * SR):int(b * SR)] = db(s - k) if k > -60 else 1; print('musik', a, b, 'asal', round(k, 1), 'jadi', s)
lebar = int(.03 * SR); g = np.convolve(np.pad(g, lebar, mode='edge'), np.ones(2 * lebar + 1) / (2 * lebar + 1), 'valid'); mus *= g[:, None]
e = np.sqrt(np.convolve((isi ** 2).mean(1), np.ones(480) / 480, 'same')); ada = (e > .012).astype(float)
def tahan(a, serang=.06, lepas=.35):                                         # amplop ducking halus
    z = np.zeros_like(a); h = 48; a2 = a[::h]; v, w = 0., np.zeros(len(a2)); ks, kl = 1 - np.exp(-h / SR / serang), 1 - np.exp(-h / SR / lepas)
    for i, x in enumerate(a2): v += (x - v) * (ks if x > v else kl); w[i] = v
    return np.interp(np.arange(len(a)), np.arange(len(a2)) * h, w)
d = tahan(np.roll(ada, -int(.05 * SR))); turun = np.full(len(d), 9.)
for a, b, x in [(8, 18, 12.5), (20, 28, 10), (28, 32, 6), (56, 60, 9), (68, 72, 10.5)]: turun[int(a * SR):int(b * SR)] = x
mus *= db(-turun * d)[:, None]
# ---- SFX: (nama, berkas, detik kena, RMS puncak dB, awal, akhir relatif puncak, saring)
J = {os.path.basename(r['f']): r for r in json.load(open('/tmp/musik/sfx.json'))}
def cari(p): return next(r for n, r in J.items() if n.startswith(p))
X = [
 ('Buka', 'impact_hit_06', .10, -13, -.1, 1.6), ('Judul naik', 'whoosh_01', 1.25, -21, -.5, .5), ('Lari', 'transisi_03', 3.08, -19, -.4, .3), ('Lambat', 'impact_hit_13', 3.42, -15, -.35, 2.0),
 ('Rumput', 'langkah_kaki_01', 5.45, -27, -.45, .55), ('Pisau', 'whoosh_09', 6.80, -17, -.09, .25), ('Hitam', 'drum_roll_04', 7.12, -13, -.05, .8), ('Drop', 'impact_hit_03', 8.0, -9, -.7, 1.4),
 ('Zoom 1', 'whoosh_13', 8.5, -19, -.15, .3), ('Zoom 2', 'whoosh_13', 9.0, -19, -.15, .3), ('Huruf', 'drum_roll_03', 9.5, -13, -.05, .6), ('Masuk huruf', 'whoosh_02', 11.42, -14, -.8, .2),
 ('Kamu', 'notifikasi_09', 12.02, -19, -.1, .3), ('Angka', 'ketik_keyboard_08', 14.0, -25, -.55, .75), ('Kembar 1', 'pop_06', 13.77, -23, -.1, .1), ('Kembar 2', 'pop_06', 14.03, -23, -.1, .1), ('Kali', 'drum_roll_05', 14.80, -13, -.05, .75),
 ('Lompat', 'whoosh_06', 16.0, -17, -.5, 1.0), ('Beku', 'kamera_shutter_11', 17.0, -14, -.06, .4), ('Sukarela', 'pop_13', 17.08, -19, -.05, .35), ('Stempel', 'stamp_01', 19.12, -7, -.1, .5), ('Stempel berat', 'stamp_05', 19.12, -10, -.05, .3), ('Kasir', 'uang_koin_13', 19.52, -20, -.1, .42),
 ('Kratos', 'impact_hit_02', 20.0, -9, -.45, 1.3), ('Kilat kartu', 'kamera_shutter_01', 20.02, -17, -.05, .25), ('Sapu', 'transisi_06', 22.4, -21, -.7, .6), ('Guntur', 'ledakan_02', 24.63, -11, -.5, 1.6), ('Bilah', 'whoosh_15', 26.02, -17, -.1, .1), ('Kena', 'impact_hit_01', 27.33, -8, -.3, .75), ('Meledak', 'ledakan_01', 27.36, -13, -.05, 1.0),
 ('Seluncur', 'transisi_01', 28.05, -17, -.25, .3), ('Lambat 2', 'impact_hit_13', 28.55, -15, -.2, 1.0), ('Kapak', 'whoosh_09', 29.55, -14, -.09, .3), ('Tebas', 'ledakan_10', 30.25, -11, -.55, .8), ('Es', 'drum_roll_04', 31.53, -11, -.05, .55),
 ('Judul GoW', 'whoosh_05', 32.35, -25, -.35, .15), ('Sakelar', 'glitch_15', 35.93, -18, -.03, .05), ('Neon', 'error_salah_08', 36.2, -23, -.3, .5), ('Ayah', 'ui_click_11', 37.52, -25, 0, .2), ('Anak', 'ui_click_11', 38.23, -25, 0, .2), ('Mata', 'whoosh_01', 40.75, -17, -.55, .5),
 ('Mengetik', 'ketik_keyboard_10', 41.9, -30, -.7, 1.0), ('Langkah', 'langkah_kaki_02', 44.6, -19, -1.35, .4), ('Langkah atas', 'langkah_kaki_02', 46.5, -17, -1.35, .55), ('Statis', 'glitch_03', 47.25, -21, -.25, .5), ('Merekam', 'beep_scan_hightech_05', 47.6, -27, -.2, .1),
 ('Jack', 'impact_hit_08', 50.0, -5, 0, 1.5), ('Jack drum', 'drum_roll_04', 50.03, -7, -.03, 1.0), ('Kata 1', 'pop_09', 51.78, -25, -.05, .1), ('Kata 2', 'pop_09', 52.35, -25, -.05, .1), ('Kata 3', 'pop_09', 52.90, -25, -.05, .1), ('Papan', 'glitch_06', 55.28, -21, -.03, .2),
 ('Mati 1', 'impact_hit_14', 56.2, -11, -.1, .5), ('Rusak 1', 'glitch_09', 56.2, -21, 0, .3), ('Bangun 1', 'heartbeat_13', 57.3, -12, -.17, .4), ('Mati 2', 'impact_hit_14', 58.38, -11, -.1, .5), ('Rusak 2', 'glitch_09', 58.38, -21, 0, .3), ('Naik', 'riser_swell_12', 59.98, -17, -1.9, .05), ('Bangun 2', 'heartbeat_13', 59.3, -12, -.17, .4),
 ('Drop 2', 'impact_hit_03', 60.0, -8, -.1, 1.4), ('Potong 1', 'whoosh_13', 61.0, -20, -.15, .25), ('Monster', 'drum_roll_05', 62.0, -12, -.05, .75), ('Potong 2', 'whoosh_13', 63.0, -20, -.15, .25), ('Kaleido', 'magic_sparkle_04', 64.2, -22, -.35, .3), ('Leon', 'impact_hit_02', 65.0, -11, -.2, .8), ('Leon foto', 'kamera_shutter_01', 65.02, -16, -.05, .25),
 ('Panel 1', 'whoosh_05', 66.05, -17, -.25, .1), ('Panel 2', 'whoosh_05', 66.55, -17, -.25, .1), ('Panel 3', 'whoosh_05', 67.05, -17, -.25, .1), ('Klik', 'ui_click_03', 69.35, -15, -.06, .2), ('Lonceng', 'notifikasi_01', 69.42, -20, -.05, 1.2),
 ('Logo', 'impact_hit_02', 72.0, -10, -.6, 1.4), ('Kilau', 'nokia_reveal_1', 72.7, -21, -.3, 1.2)]
def rmsp(y): h = 480; n = len(y) // h; return np.sqrt((y[:n * h] ** 2).mean(1).reshape(n, h).mean(1)).max()
SFX = []
for nama, p, t, lv, a, b in X:
    r = cari(p); y = baca(r['f']); s, u = max(0., r['puncak'] + a), min(len(y) / SR, r['puncak'] + b); y = y[int(s * SR):int(u * SR)]
    if nama == 'Langkah atas': y = lolos(y, 480)
    if nama == 'Langkah': y = lolos(y, 3800)
    y = pudar(y, .003 if a > -.12 else min(.25, -a * .6), min(.35, (u - s) * .35)); y *= db(lv) / max(1e-6, rmsp(y))
    t0 = t - (r['puncak'] - s); f0 = np.floor(t0 * 30 + 1e-6) / 30; y = np.vstack([np.zeros((int(round((t0 - f0) * SR)), 2)), y]); SFX.append([nama, f0, y, os.path.basename(r['f'])])
# mesin tik CCTV: satu tombol per huruf (15 huruf, 2 frame)
k = baca(cari('ketik_keyboard_03')['f'])[:int(.12 * SR)]; k = pudar(k, .001, .06); k *= db(-23) / rmsp(k); z = np.zeros((int(1.3 * SR), 2)); acak = np.random.RandomState(3)
for i in range(15):
    if 'TIDAK ADA ORANG'[i] != ' ': n = int(i * 2 / 30 * SR); z[n:n + len(k)] += k * db(acak.uniform(-3, 1))
SFX.append(['Mesin tik', 48.6667, z, os.path.basename(cari('ketik_keyboard_03')['f'])])
# ---- campur, limiter bersama, simpan
total = isi + mus
for _, a, y, _ in SFX: n = max(0, int(round(a * SR))); total[n:n + len(y)] += y[:len(total) - n]
L = met.integrated_loudness(total); G = db(-14.15 - L); print('campuran', round(L, 2), 'puncak', round(20 * np.log10(np.abs(total).max()), 2))
def batas(y, lim=db(-1.6), lihat=.004, lepas=.09):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    p = np.abs(resample_poly(y, 4, 1, axis=0)).reshape(-1, 4, 2).max((1, 2)); g = np.minimum(1, lim / np.maximum(p, 1e-9)); w = int(lihat * SR) * 2 + 1; g = minimum_filter1d(g, w)
    k = np.exp(-1 / (lepas * SR)); h = np.empty_like(g); v = 1.
    for i in range(len(g)): v = min(g[i], 1 - (1 - v) * k) if g[i] < 1 or v < 1 else 1.; h[i] = v
    return uniform_filter1d(h, w)
env = np.ones(len(total))
for _ in range(3):
    env = batas(total * G); L = met.integrated_loudness(total * G * env[:, None]); G *= db(-14.0 - L)
env = batas(total * G); print('jadi', round(met.integrated_loudness(total * G * env[:, None]), 2), 'puncak asli', round(20 * np.log10(np.abs(resample_poly(total * G * env[:, None], 4, 1, axis=0)).max()), 2), 'limiter terdalam', round(20 * np.log10(env.min()), 1), 'rata', round(20 * np.log10(env.mean()), 2))
rencana = []; uji = np.zeros_like(total)
def simpan(nama, a, y, trek, asal=''):
    n = max(0, int(round(a * SR))); y = y[:len(total) - n] * G * env[n:n + len(y)][:, None]; r = int(np.ceil(len(y) / 1600)) * 1600 - len(y); y = np.vstack([y, np.zeros((r, 2))]); f = f'{nama}.wav'; sf.write(O + f, y, SR, 'PCM_24'); q = min(len(y), len(uji) - n); uji[n:n + q] += y[:q]
    rencana.append(dict(nama=nama, file=f, rec=int(round(a * 30)), len=len(y) // 1600, trek=trek, asal=asal))
for n, a, y in VO: simpan(n, a, y, 1)
simpan('Musik Sparta (Arulo)', 0., mus, 2, 'horor_gelap_06_sparta_arulo_mixkit370.mp3')
akhir = {3: 0, 4: 0, 5: 0, 6: 0}
for i, (n, a, y, s) in enumerate(sorted(SFX, key=lambda x: x[1])):
    f = int(round(a * 30)); t = next((t for t in akhir if akhir[t] <= max(0, f)), None); assert t, (n, a); akhir[t] = max(0, f) + int(np.ceil(len(y) / 1600)) + 1; simpan(f'SFX {i + 1:02d} {n}', max(0, f) / 30, y, t, s)
json.dump(rencana, open(O + 'rencana_audio.json', 'w')); sf.write('/tmp/musik/campur_uji.wav', uji, SR, 'PCM_24')
print('uji jumlah', round(met.integrated_loudness(uji), 2), round(20 * np.log10(np.abs(resample_poly(uji, 4, 1, axis=0)).max()), 2), 'klip', len(rencana), 'trek', max(r['trek'] for r in rencana), 'MB', round(sum(os.path.getsize(O + r['file']) for r in rencana) / 1e6, 1))
for a, b in [(0, 8), (8, 18), (20, 28), (28, 32), (32, 41), (41, 50), (50, 56), (56, 60), (60, 68), (68, 76)]: print(a, b, 'total', round(ker(uji, a, b), 1), 'VO', round(ker(isi * G, a, b), 1), 'musik', round(ker(mus * G, a, b), 1))
