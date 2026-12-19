# mixcheck_x.py - sums every scene's audio items at their timeline positions (same placement as review_audio) into
# 04_Edit/cek/mix_full_check.wav and prints loudness overall + per scene, and the music/SFX level under the voice.
import json, os, re, subprocess, sys
import numpy as np
G = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(G); A = os.path.join(E, 'audio')
SC = json.load(open(os.path.join(G, 'scenes_x.json'))); SR = 48000; SPF = SR // 30
END = SC[-1][2] + SC[-1][1]
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)
mix = np.zeros((END * SPF, 2), np.float32); stems = {k: np.zeros_like(mix) for k in ('vo', 'bgm', 'sfx')}
for n, N, st in SC:
    O = os.path.join(A, os.environ.get('AUD_SUB', ''), 'adegan_%02d' % n)
    for fn, at, tr, fr in json.load(open(os.path.join(O, 'items.json')))['items']:
        a = load(os.path.join(O, fn))[:min(fr, N - at) * SPF]
        s0 = (st + at) * SPF; a = a[:len(mix) - s0]
        k = 'vo' if tr == 1 else 'bgm' if tr == 2 else 'sfx'
        stems[k][s0:s0 + len(a)] += a
for k in stems: mix += stems[k]
out = os.path.join(E, 'cek', 'mix_full_check.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', out], input=mix.tobytes(), check=True)
def lufs(x):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode('utf-8', 'replace').split('Summary')[-1]
    return float(re.search(r'I:\s+([-0-9.]+) LUFS', p).group(1)), float(re.search(r'Peak:\s+([-0-9.inf]+) dBFS', p).group(1))
print('FULL  mix I/TP', lufs(mix), ' vo', lufs(stems['vo'])[0], ' bgm', lufs(stems['bgm'])[0], ' sfx', lufs(stems['sfx'])[0])
print('sample peak %.2f dBFS' % (20 * np.log10(np.abs(mix).max() + 1e-9)))
for n, N, st in SC:
    sl = slice(st * SPF, (st + N) * SPF)
    r = [lufs(stems[k][sl])[0] if np.abs(stems[k][sl]).max() > 1e-4 else None for k in ('vo', 'bgm', 'sfx')]
    print('adegan %02d  mix %.1f  vo %s  bgm %s  sfx %s' % (n, lufs(mix[sl])[0], *r))
