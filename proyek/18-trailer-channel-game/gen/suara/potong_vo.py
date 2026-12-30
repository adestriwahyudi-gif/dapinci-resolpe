import json, subprocess, numpy as np, soundfile as sf, librosa, pyloudnorm as pyln, warnings, os
warnings.filterwarnings('ignore')
SRC = dict(x='/tmp/bersama/vo/cerita/00.wav', er='/tmp/bersama/vo/elden-ring/00-pembuka.wav', gow='/tmp/bersama/vo/god-of-war/00.wav', re='/tmp/bersama/vo/resident-evil.wav')
V = json.load(open('/tmp/musik/vo.json')); os.makedirs('/tmp/musik/vo', exist_ok=True)
W = json.load(open('/tmp/eng/x/gen/waktu.json'))
# penutup: file 09 dimulai pada kata pertama 9.1
y9, sr = sf.read('/tmp/bersama/vo/cerita/09.wav')
e = np.abs(y9); on = np.argmax(e > .02) / sr; g0 = W['9.1'][0][1]; print('awal suara file 09', round(on, 3), 'waktu global kata pertama', g0)
geser = g0 - on
a, b = W['9.9'][4][1] - geser, W['9.9'][8][2] - geser
print('sampai jumpa', a, b, [w[0] for w in W['9.9'][4:9]])
V['V9'] = dict(p='x9', a=a, b=b, w=[[w[0], w[1] - geser, w[2] - geser] for w in W['9.9'][4:9]])
for k, v in V.items():
    if v['p'] == 'x9': y = y9
    else:
        s = max(0, int((v['a'] - .5) * 24000)); y, sr = sf.read(SRC[v['p']], start=0, stop=int((v['b'] + 1) * 24000))
    m1, m2 = .06, .16
    s, t = max(0, int((v['a'] - m1) * sr)), min(len(y), int((v['b'] + m2) * sr))
    z = y[s:t].copy(); n = int(.012 * sr); z[:n] *= np.linspace(0, 1, n); n2 = int(.06 * sr); z[-n2:] *= np.linspace(1, 0, n2)
    v['mulai_kata'] = v['a'] - s / sr; v['lama'] = len(z) / sr
    f0 = librosa.yin(z, fmin=60, fmax=350, sr=sr); r = librosa.feature.rms(y=z)[0]; q = min(len(f0), len(r)); f0 = f0[:q][r[:q] > .05]
    print(k, v['p'], 'lama', round(len(z) / sr, 2), 'LUFS', round(pyln.Meter(sr).integrated_loudness(z), 1), 'puncak', round(20 * np.log10(np.abs(z).max()), 1), 'F0 tengah', round(float(np.median(f0)), 1))
    sf.write(f'/tmp/musik/vo/{k}.wav', z, sr)
json.dump(V, open('/tmp/musik/vo2.json', 'w'))
