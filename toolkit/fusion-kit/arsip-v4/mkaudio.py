# mkaudio.py spec.json  (runs on the device VM with ffmpeg)
# spec: {"n":4,"start":13.99,"dur":4.13,"bgm":[[src,offset_s,gain_db,at_s,len_s,fadein,fadeout]],"sfx":[[src,at_frame,rel_db,maxdur_s,src_offset_s]]}
# sfx entries may carry a 5th value = seconds skipped at the start of the source (whoosh build-ups).
# Xiaomi 17T Pro: VO and BGM slices are cut sample-exact at scene boundaries (1600 samples/frame), so they get no fades
# unless asked (fade <= 0.01 s = none); sources may live in 03_Aset (src given relative to 04_Edit/audio).
import json, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(R, 'audio')
sp = json.load(open(sys.argv[1])); n = sp['n']; FPS = 30
O = os.path.join(A, sp.get('outdir', ''), 'adegan_%02d' % n); os.makedirs(O, exist_ok=True)   # outdir 'jeda' = pause revision
N = int(round(sp['dur'] * FPS))
def run(a):
    # 2026-12-04: Resolve keeps imported files open, so an existing output (same name = same content) is kept, never overwritten
    if os.path.exists(a[-1]) and not os.environ.get('FORCE'): return
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + a, check=True)
def peak(p):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.search(r'max_volume: ([-0-9.]+)', o).group(1))
def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
items = []
vo = 'vo_%02d.wav' % n
if 'vo_gaps' in sp:
    # pause revision (pauses_x.py): original VO stretch [start, start+vo_dur) with silence of E frames inserted at each
    # original local frame v (sample exact, 1600 samples per frame at 48 kHz)
    import wave
    import numpy as np
    w = wave.open(os.path.join(A, 'vo_full_norm.wav')); ch, sw, sr = w.getnchannels(), w.getsampwidth(), w.getframerate()
    assert sw == 2 and sr == 48000
    s0 = int(round(sp['start'] * sr)); ln = int(round(sp['vo_dur'] * sr)); w.setpos(s0)
    a = np.frombuffer(w.readframes(ln), np.int16).reshape(-1, ch); w.close()
    a = (a.astype(np.float32) * 10 ** (sp.get('vo_gain', 0) / 20.0))
    parts, prev = [], 0
    for v, E in sp['vo_gaps']:
        cut = int(round(v * sr / FPS)); seg = a[prev:cut].copy(); fd = min(240, len(seg))   # 5 ms fades at the cut (no click)
        if fd: seg[-fd:] *= np.linspace(1, 0, fd, dtype=np.float32)[:, None]
        if prev and len(seg) >= 240: seg[:240] *= np.linspace(0, 1, 240, dtype=np.float32)[:, None]
        parts += [seg, np.zeros((int(E) * sr // FPS, ch), np.float32)]; prev = cut
    if prev and len(a) - prev >= 240: a = a.copy(); a[prev:prev + 240] *= np.linspace(0, 1, 240, dtype=np.float32)[:, None]
    parts.append(a[prev:])
    a = np.concatenate(parts); want = N * sr // FPS                  # the VO file ends 0.4 frame before the last frame: pad
    a = np.concatenate([a, np.zeros((max(0, want - len(a)), ch), np.float32)])[:want]
    a = np.clip(a, -32768, 32767).astype(np.int16)
    o = os.path.join(O, vo)
    if not os.path.exists(o) or os.environ.get('FORCE'):
        w = wave.open(o, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes()); w.close()
    assert len(a) == N * sr // FPS, (len(a), N)
else:
    run(['-ss', str(sp['start']), '-t', str(sp['dur']), '-i', os.path.join(A, 'vo_full_norm.wav'), '-af', 'volume=%sdB,aresample=48000' % sp.get('vo_gain', 0), os.path.join(O, vo)])
items.append([vo, 0, 1, N])
for k, b in enumerate(sp.get('bgm', [])):
    src, off, g, at, ln, fi, fo = b
    fn = 'bgm_%02d_%d%s.wav' % (n, k, sp.get('bgm_tag', ''))   # new BGM -> new file name
    run(['-ss', str(off), '-t', str(ln), '-i', os.path.join(A, src), '-af', 'volume=%sdB' % g + (',afade=t=in:d=%s' % fi if fi > 0.01 else '') + (',afade=t=out:st=%.3f:d=%s' % (max(ln - fo, 0), fo) if fo > 0.01 else '') + ',aresample=48000', '-ac', '2', os.path.join(O, fn)])
    items.append([fn, int(round(at * FPS)), 2 + (k % 2 if len(sp['bgm']) > 1 and False else 0), int(round(ln * FPS))])
busy = {}
for k, s in enumerate(sp.get('sfx', [])):
    src, at, rel, md, so = (s + [0, None, 0])[:5]
    p = os.path.join(A, src); fn = 'sfx%02d_%s.wav' % (k, os.path.splitext(os.path.basename(src))[0])
    g = sp.get('sfx_base', -10) - peak(p) + rel
    a = ['-i', p]
    if md: a = ['-t', str(md)] + a
    if so: a = ['-ss', str(so)] + a
    af = 'volume=%.1fdB' % g + (',afade=t=out:st=%.3f:d=%.3f' % (md * 0.6, md * 0.4) if md else '') + ',aresample=48000'
    run(a + ['-af', af, '-ac', '2', os.path.join(O, fn)])
    fr = max(1, int(dur(os.path.join(O, fn)) * FPS))
    tr = 3
    while any(not (at + fr <= a0 or at >= a1) for a0, a1 in busy.get(tr, [])): tr += 1
    busy.setdefault(tr, []).append((at, at + fr)); items.append([fn, at, tr, fr])
json.dump({'n': n, 'N': N, 'items': items}, open(os.path.join(O, 'items.json'), 'w'))
print(json.dumps(items))
