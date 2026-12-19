# mkpromo_oppo.py - OPPO's official A57 promo videos (02_Footage_Promo, adez 2026-12-07: short cuts are fine) cut into
# band-sized JPG sequences (1210x963 = band + 12 % push-in room) in 04_Edit/promo/aNN/f_0000.jpg, + gen/promo_oppo.json
# for adegan_oppo.band_or_promo(). Runs on adez's PC (device VM ffmpeg).
#   python3 mkpromo_oppo.py lembar            -> 04_Edit/promo/_lembar_<n>.jpg contact sheets (1 frame / 0.5 s)
#   python3 mkpromo_oppo.py [scene ...]       -> cut the PLAN shots
import os, sys, json, glob, subprocess
G = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(G); P = os.path.dirname(B)
SRC = os.path.join(P, '02_Footage_Promo'); OUT = os.path.join(B, 'promo')
TW, TH = 1210, 963
# scene: (file match, start second, crop centre x, y as fractions of the source frame, zoom (1 = largest band-ratio box), speed)
PLAN = {}


def vids():
    return sorted(f for f in glob.glob(os.path.join(SRC, '*.mp4')))


def probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                        '-of', 'json', f], capture_output=True, text=True)
    j = json.loads(r.stdout); s = j['streams'][0]
    return s['width'], s['height'], float(j['format']['duration'])


def lembar():
    os.makedirs(OUT, exist_ok=True); info = {}
    for i, f in enumerate(vids()):
        w, h, d = probe(f); info[os.path.basename(f)] = (w, h, d)
        cols = 8; n = int(d * 2)
        rows = (n + cols - 1) // cols
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf',
                        'fps=2,scale=180:-2,tile=%dx%d' % (cols, rows), '-frames:v', '1', '-q:v', '4', os.path.join(OUT, '_lembar_%d.jpg' % i)], check=True)
    print(json.dumps(info))


def cut(ks):
    sc = {n: N for n, N, st in json.load(open(os.path.join(G, 'scenes.json')))}
    jf = os.path.join(G, 'promo_oppo.json'); out = json.load(open(jf)) if os.path.exists(jf) else {}
    for k in ks:
        m, t0, cx, cy, zoom, speed = PLAN[k]
        f = [v for v in vids() if m in os.path.basename(v)][0]; w, h, d = probe(f)
        bw = min(w, h * TW / float(TH)) / zoom; bh = bw * TH / float(TW)
        x0 = min(max(cx * w - bw / 2, 0), w - bw); y0 = min(max(cy * h - bh / 2, 0), h - bh)
        dst = os.path.join(OUT, 'a%02d' % k); os.makedirs(dst, exist_ok=True)
        for old in glob.glob(os.path.join(dst, 'f_*.jpg')): os.replace(old, old + '.lama') if False else None
        vf = 'crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos,setpts=PTS/%s,fps=30' % (bw, bh, x0, y0, TW, TH, speed)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % t0, '-i', f, '-an', '-vf', vf, '-frames:v', str(sc[k]), '-q:v', '3',
                        '-start_number', '0', os.path.join(dst, 'f_%04d.jpg')], check=True)
        n = len(glob.glob(os.path.join(dst, 'f_*.jpg')))
        out[str(k)] = {'folder': 'a%02d' % k, 'frames': min(n, sc[k]), 'w': TW, 'src': os.path.basename(f), 't0': t0}
        print(k, n, 'of', sc[k])
    json.dump(out, open(jf, 'w'), indent=1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'lembar': lembar()
    else: cut([int(x) for x in a] or sorted(PLAN))
