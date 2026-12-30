# bingkai.py N rec_awal kolom keluaran f1 f2 ... : frame penuh 960x540 dari cek_N
import sys, subprocess, numpy as np, cv2, glob
n, r0, kol = map(int, sys.argv[1:4]); out = sys.argv[4]; F = sorted(int(x) for x in sys.argv[5:])
f = f'/tmp/pc/Trailer Channel/9 Hasil Render/_cek/cek_{n}.mp4'
sel = '+'.join(f'eq(n\\,{i - r0})' for i in F)
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"select='{sel}',scale=960:540", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
g = np.frombuffer(p, np.uint8).reshape(-1, 540, 960, 3).copy(); L = list(g)
for i, im in zip(F, L): cv2.putText(im, str(i), (905, 530), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 255, 255), 1, cv2.LINE_AA)
while len(L) % kol: L.append(np.zeros_like(L[0]))
cv2.imwrite(out, np.vstack([np.hstack(L[i:i + kol]) for i in range(0, len(L), kol)]), [1, 92]); print(len(g))
