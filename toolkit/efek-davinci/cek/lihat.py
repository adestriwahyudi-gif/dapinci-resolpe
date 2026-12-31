# lihat.py: python3 lihat.py N rec_awal frame_mulai frame_akhir langkah kolom lebar keluaran  -> lembar dari cek_N.mp4 (nomor = frame timeline)
import sys, subprocess, numpy as np, cv2
n, r0, a, b, s, kol, w = map(int, sys.argv[1:8]); out = sys.argv[8]
f = f'/tmp/pc/Trailer Channel/9 Hasil Render/_cek/cek_{n}.mp4'
import os, glob
if not os.path.exists(f): f = glob.glob(f'/tmp/pc/**/cek_{n}.mp4', recursive=True)[0]
h = w * 9 // 16
sel = '+'.join(f'eq(n\\,{i - r0})' for i in range(a, b, s))
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"select='{sel}',scale={w}:{h}", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
g = np.frombuffer(p, np.uint8).reshape(-1, h, w, 3).copy(); L = []
for i, im in enumerate(g):
    cv2.rectangle(im, (0, 0), (52, 18), (0, 0, 0), -1); cv2.putText(im, str(a + i * s), (3, 14), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 255), 1, cv2.LINE_AA); L.append(im)
while len(L) % kol: L.append(np.zeros_like(L[0]))
cv2.imwrite(out, np.vstack([np.hstack(L[i:i + kol]) for i in range(0, len(L), kol)]), [1, 90]); print(len(g))
