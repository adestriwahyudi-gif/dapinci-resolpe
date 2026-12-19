# mixcheck.py N -> mixes audio/adegan_NN/items.json offline (same placement as the Resolve timeline) and prints loudness
import json, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n = int(sys.argv[1]); O = os.path.join(R, 'audio', 'adegan_%02d' % n)
sp = json.load(open(os.path.join(O, 'items.json'))); N = sp['N']
args, fl = [], []
for k, (fn, at, tr, fr) in enumerate(sp['items']):
    args += ['-i', os.path.join(O, fn)]
    fl.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:%.4f,adelay=%d|%d[a%d]' % (k, min(fr, N - at) / 30.0, at * 1000 // 30, at * 1000 // 30, k))
fc = ';'.join(fl) + ';' + ''.join('[a%d]' % k for k in range(len(sp['items']))) + 'amix=inputs=%d:normalize=0:duration=longest,atrim=0:%.4f[m]' % (len(sp['items']), N / 30.0)
out = os.path.join(O, 'mix_check.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args + ['-filter_complex', fc, '-map', '[m]', out], check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = re.search(r'I:\s+([-0-9.]+) LUFS', r.split('Summary')[-1]).group(1); P = re.search(r'Peak:\s+([-0-9.]+) dBFS', r.split('Summary')[-1]).group(1)
print('mix I %s LUFS, true peak %s dBFS' % (I, P))
