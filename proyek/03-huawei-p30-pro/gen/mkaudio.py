# mkaudio.py spec.json  (runs on the device VM with ffmpeg)
# spec: {"n":4,"start":13.99,"dur":4.13,"bgm":[[src,offset_s,gain_db,at_s,len_s,fadein,fadeout]],"sfx":[[src,at_frame,rel_db,maxdur_s,src_offset_s]]}
# Huawei P30 Pro: sfx entries may carry a 5th value = seconds skipped at the start of the source (whoosh build-ups).
import json, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(R, 'audio')
sp = json.load(open(sys.argv[1])); n = sp['n']; FPS = 30
O = os.path.join(A, 'adegan_%02d' % n); os.makedirs(O, exist_ok=True)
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
run(['-ss', str(sp['start']), '-t', str(sp['dur']), '-i', os.path.join(A, 'vo_full_norm.wav'), '-af', 'volume=%sdB,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.1' % (sp.get('vo_gain', 0), sp['dur'] - 0.1), os.path.join(O, vo)])
items.append([vo, 0, 1, N])
for k, b in enumerate(sp.get('bgm', [])):
    src, off, g, at, ln, fi, fo = b
    fn = 'bgm_%02d_%d%s.wav' % (n, k, sp.get('bgm_tag', ''))   # new BGM -> new file name
    run(['-ss', str(off), '-t', str(ln), '-i', os.path.join(A, src), '-af', 'volume=%sdB,afade=t=in:d=%s,afade=t=out:st=%.3f:d=%s,aresample=48000' % (g, max(fi, 0.01), max(ln - fo, 0), max(fo, 0.01)), '-ac', '2', os.path.join(O, fn)])
    items.append([fn, int(round(at * FPS)), 2 + (k % 2 if len(sp['bgm']) > 1 and False else 0), int(round(ln * FPS))])
busy = {}
for k, s in enumerate(sp.get('sfx', [])):
    src, at, rel, md, so = (s + [0, None, 0])[:5]
    p = os.path.join(A, src); fn = 'sfx%02d_%s.wav' % (k, os.path.splitext(os.path.basename(src))[0])
    g = -10 - peak(p) + rel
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
