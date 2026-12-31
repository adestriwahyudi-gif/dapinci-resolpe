# bandingkan suara render cek dengan campuran acuan di container
import subprocess, numpy as np, sys
D = '/tmp/pc/Trailer Channel/9 Hasil Render/_cek/cek_%s.mp4'
def baca(f, a=0, d=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-']; return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
for n, a, b in [(1, 0, 240), (2, 240, 540), (3, 540, 780), (4, 780, 1027), (5, 1027, 1290), (6, 1290, 1500), (7, 1500, 1800), (8, 1800, 2040), (9, 2040, 2280)]:
    x = baca(D % n); y = baca('/tmp/musik/campur_uji.wav', a / 30, (b - a) / 30); m = min(len(x), len(y)); 
    if m < 1000: print(n, 'tanpa suara', len(x)); continue
    X, Y = np.fft.rfft(x[:m], 2 * m), np.fft.rfft(y[:m], 2 * m); c = np.fft.irfft(X * np.conj(Y)); k = int(np.argmax(c)); k = k - 2 * m if k > m else k
    r = float(np.corrcoef(x[:m], np.roll(y[:m], k))[0, 1]); print(f'cek_{n}: rms {db(x[:m]):.1f} acuan {db(y[:m]):.1f}  geser {k / 48:.1f} ms  mirip {r:.3f}  puncak {np.abs(x).max():.2f}')
