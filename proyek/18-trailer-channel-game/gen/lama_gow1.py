# lama_gow1.py: potongan God of War 2005 (480x360) jadi 1080p APA ADANYA (tanpa dibersihkan) supaya "sebelum" jujur; diperlambat optical flow. 0-34 tebing, 35-59 kaki Ares
import subprocess, numpy as np, cv2
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/tmp/klip/gw_gow1_0_22_7_0_28_1.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
g = np.frombuffer(p, np.uint8).reshape(-1, 360, 480, 3); print(g.shape)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:360, 0:480].astype(np.float32)
def lambat(a, n_src, n):
    O = []
    for t in range(n):
        s = a + t * n_src / n; i = int(s); f = s - i; A, B = g[i], g[i + 1]
        if f < .03: O.append(A); continue
        ga, gb = cv2.cvtColor(A, 6), cv2.cvtColor(B, 6); u, v = [cv2.GaussianBlur(dis.calc(x, y, None), (0, 0), 3) for x, y in ((ga, gb), (gb, ga))]
        w = lambda im, fl, k: cv2.remap(im, xx + fl[..., 0] * k, yy + fl[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        O.append(np.clip(w(A, u, -f) * (1 - f) + w(B, v, -(1 - f)) * f, 0, 255).astype(np.uint8))
    return O
F = lambat(29, 20, 35) + lambat(0, 17, 25)
q = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '9', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '/tmp/bahan2/gow1_lama_1080.mp4'], stdin=subprocess.PIPE)
L = []
for i, f in enumerate(F):
    y0 = 52 if i < 35 else 58; c = f[y0:y0 + 266, 3:476]; z = cv2.resize(c, (1920, 1080), interpolation=cv2.INTER_CUBIC); q.stdin.write(z.tobytes())
    if i % 7 == 0: L.append(cv2.resize(z, (640, 360)))
q.stdin.close(); q.wait(); L += [L[0] * 0] * (-len(L) % 3); cv2.imwrite('/tmp/lembar/j9.jpg', np.vstack([np.hstack(L[i:i + 3]) for i in range(0, len(L), 3)]))
