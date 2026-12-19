# mklatar_pixel.py - cuts the background footage of latar_pixel.PLAN into 540x960 JPG sequences (30 fps, slowed by `speed`
# with frame blending) in 04_Edit/latar/aNN_<layer>/f_0000.jpg ... Runs on adez's PC (device VM: ffmpeg) or in the cloud.
#   python3 mklatar_pixel.py [--lib "<Pustaka Footage dir>"] [scene ...]
import os, sys, json, subprocess, glob
G = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(G)
sys.path.insert(0, G)
import latar_pixel as LP
args = sys.argv[1:]; lib = os.path.expanduser('~/mnt/Video Kerja/Pustaka Footage')
if args and args[0] == '--lib': lib = args[1]; args = args[2:]
ks = [int(a) for a in args] or sorted(LP.PLAN)
N = {n: L for n, L, st in json.load(open(os.path.join(G, 'scenes.json')))}
out = {}
for k in ks:
    for layer, (clip, start, speed, nfr) in sorted(LP.PLAN[k].items()):
        rel, ori = LP.CLIPS[clip]; src = os.path.join(lib, rel)
        n = LP.frames(k, layer, N[k]); d = os.path.join(B, 'latar', LP.folder(k, layer)); os.makedirs(d, exist_ok=True)
        have = len(glob.glob(os.path.join(d, 'f_*.jpg')))
        if have >= n: out[LP.folder(k, layer)] = have; continue
        crop = 'crop=ih*9/16:ih,' if ori == 'H' else ''
        vf = '%sscale=540:960:flags=lanczos,setpts=PTS/%s,framerate=fps=30' % (crop, speed)
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % start, '-i', src, '-an', '-vf', vf, '-frames:v', str(n), '-q:v', '4',
               '-start_number', '0', os.path.join(d, 'f_%04d.jpg')]
        subprocess.run(cmd, check=True)
        out[LP.folder(k, layer)] = len(glob.glob(os.path.join(d, 'f_*.jpg')))
        if out[LP.folder(k, layer)] < n: print('KURANG', LP.folder(k, layer), out[LP.folder(k, layer)], 'of', n)
print(json.dumps(out))
