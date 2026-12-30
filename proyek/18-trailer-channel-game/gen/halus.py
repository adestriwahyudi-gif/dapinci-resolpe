# halus.py NAMA klip a b mulai n_src n_jadi [rapi]: rapikan topeng, lalu perlambat potongan tokoh dengan optical flow -> /tmp/bahan2/p/NAMA_h.mov (1 frame = 1 frame timeline)
# klip bisa berupa nama klip di /tmp/klip atau file .mov ber-alpha (ProRes 4444)
import sys, time; sys.path.insert(0, '/tmp/efek')
from efek import *
nama, klip, a, b, mu, ns, nj = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]); rapi = 'rapi' in sys.argv
if klip.endswith('.mov'):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', klip, '-f', 'rawvideo', '-pix_fmt', 'bgra', '-'], capture_output=True).stdout
    g = np.frombuffer(p, np.uint8).reshape(-1, 1080, 1920, 4); F = [x[..., :3].copy() for x in g]; M = [x[..., 3].copy() for x in g]
else:
    S = Sumber(f'/tmp/klip/{klip}.mp4', a, b); M = list(np.load(f'/tmp/bahan2/{nama}_topeng.npz')['m']); F = [S.frame(i).copy() for i in range(len(M))]
F, M = F[mu:mu + ns + 1], M[mu:mu + ns + 1]
if rapi:
    for i, m in enumerate(M):
        t = float(np.percentile(m[m > 40], 90)) if (m > 40).any() else 255.; x = np.clip(m / max(t, 90.), 0, 1).astype(np.float32)
        k = (x > .42).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
        if n > 1: k = (l == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
        inti = cv2.morphologyEx(k, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27))); inti = cv2.dilate(inti, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) & k
        inti = cv2.morphologyEx(inti, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
        d = cv2.GaussianBlur(cv2.dilate(inti, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 5); y = np.maximum(np.clip((x - .2) / .45, 0, 1) * np.clip(d * 1.3, 0, 1), cv2.GaussianBlur(cv2.erode(inti, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.2)); M[i] = (np.clip(y, 0, 1) * 255).astype(np.uint8)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); G = [cv2.cvtColor(cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for f in F]
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); AL = {}
def alir(i):
    if i not in AL:
        AL.clear(); AL[i] = [cv2.resize(cv2.GaussianBlur(dis.calc(G[p], G[q], None), (0, 0), 2), (1920, 1080)) * 2 for p, q in ((i, i + 1), (i + 1, i))]
    return AL[i]
geser = lambda im, fl, s: cv2.remap(im, xx + fl[..., 0] * s, yy + fl[..., 1] * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
os.makedirs('/tmp/bahan2/p', exist_ok=True); out = f'/tmp/bahan2/p/{nama}_h.mov'
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-qscale:v', '9', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
P = lambda i: np.dstack([F[i].astype(np.float32) * (M[i][..., None] / 255.), M[i].astype(np.float32)]); T = time.time(); L = []
for t in range(nj):
    s = t * ns / nj; i = int(s); f = s - i
    if i >= len(F) - 1 or f < .02: z = P(min(i, len(F) - 1))
    else:
        u, v = alir(i); z = geser(P(i), u, -f) * (1 - f) + geser(P(i + 1), v, -(1 - f)) * f
    al = np.clip(z[..., 3:4], 0, 255); rgb = np.where(al > 1, z[..., :3] / np.maximum(al, 1) * 255, 0); q = np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8); p.stdin.write(q.tobytes())
    if t % max(1, nj // 6) == 0 and len(L) < 8: L.append(cv2.resize((q[..., :3] * (al / 255.) + np.array([200, 60, 200]) * (1 - al / 255.)).astype(np.uint8), (480, 270)))
p.stdin.close(); p.wait(); cv2.imwrite(f'/tmp/lembar/h_{nama}.jpg', np.vstack([np.hstack(L[:4]), np.hstack((L[4:] + [np.zeros_like(L[0])] * 8)[:4])]), [1, 88]); print(nama, nj, os.path.getsize(out) // 1024, 'KB', round(time.time() - T, 1), 'dtk')
