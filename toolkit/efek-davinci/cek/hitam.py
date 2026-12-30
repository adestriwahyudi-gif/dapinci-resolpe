# hitam.py N rec_awal : cari frame hitam, frame kembar, dan lompatan di cek_N
import sys, subprocess, numpy as np
n, r0 = sys.argv[1], int(sys.argv[2]); f = f'/tmp/pc/Trailer Channel/9 Hasil Render/_cek/cek_{n}.mp4' if '/' not in n else n
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'scale=192:108', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
g = np.frombuffer(p, np.uint8).reshape(-1, 108, 192).astype(np.float32); m = g.mean((1, 2)); d = np.abs(np.diff(g, axis=0)).mean((1, 2))
print(n.split('/')[-1], 'frame', len(g), 'hitam', [r0 + i for i in range(len(g)) if m[i] < 6], 'loncat', [(r0 + i + 1, round(float(d[i]))) for i in range(len(d)) if d[i] > 25], 'diam', [r0 + i + 1 for i in range(len(d)) if d[i] < .05][:40])
