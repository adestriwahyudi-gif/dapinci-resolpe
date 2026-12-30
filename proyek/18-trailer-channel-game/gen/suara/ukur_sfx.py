import subprocess, numpy as np, glob, os, json
from concurrent.futures import ThreadPoolExecutor
F = sorted(f for d in glob.glob('/tmp/sfx/*/') for f in glob.glob(d + '*'))
def baca(f, sr=24000):
    d = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(d, np.float32)
def ukur(f):
    y = baca(f); sr = 24000
    if len(y) < 200: return None
    h = 240; n = len(y) // h; e = np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12); m = e.max(); on = np.argmax(e > m * .08) * .01; pk = np.argmax(e) * .01
    c = np.cumsum(e ** 2); ak = np.searchsorted(c, c[-1] * .97) * .01
    s = np.abs(np.fft.rfft(y[max(0, int((pk - .05) * sr)):int((pk + .35) * sr)] * 1.)); fr = np.fft.rfftfreq(max(1, 2 * (len(s) - 1)), 1 / sr); cen = (s * fr).sum() / s.sum()
    return dict(f=f, d=round(len(y) / sr, 2), mulai=round(float(on), 2), puncak=round(float(pk), 2), habis=round(float(ak), 2), rms=round(float(20 * np.log10(m)), 1), hz=int(cen))
with ThreadPoolExecutor(4) as ex: R = [r for r in ex.map(ukur, F) if r]
json.dump(R, open('/tmp/musik/sfx.json', 'w'))
for r in R: print(os.path.basename(os.path.dirname(r['f'])) + '/' + os.path.basename(r['f'])[:52], r['d'], 'on', r['mulai'], 'pk', r['puncak'], 'end', r['habis'], r['rms'], r['hz'])
