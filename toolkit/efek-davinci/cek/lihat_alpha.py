# lihat_alpha.py file.mov kolom lebar keluar f1 f2 ... : potongan tokoh di atas warna ungu
import sys, subprocess, numpy as np, cv2
f, kol, w, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; F = [int(x) for x in sys.argv[5:]]; h = w * 9 // 16
sel = '+'.join(f'eq(n\\,{i})' for i in F)
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"select='{sel}',scale={w}:{h}", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-'], capture_output=True).stdout
g = np.frombuffer(p, np.uint8).reshape(-1, h, w, 4); L = []
for i, z in zip(F, g):
    a = z[..., 3:] / 255.; im = (z[..., :3] * a + np.array([200, 60, 200]) * (1 - a)).astype(np.uint8).copy(); cv2.putText(im, str(i), (5, 20), 0, .6, (0, 255, 255), 1); L.append(im)
while len(L) % kol: L.append(np.zeros_like(L[0]))
cv2.imwrite(out, np.vstack([np.hstack(L[i:i + kol]) for i in range(0, len(L), kol)]), [1, 90])
