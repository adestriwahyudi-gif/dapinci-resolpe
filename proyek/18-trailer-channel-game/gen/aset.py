# aset kecil: langit badai + kilat, logo (latar + depan), tiga panel vertikal? (tidak, dari Resolve), LUT, SRT
import sys, json; sys.path.insert(0, '/tmp/efek')
from efek import *
import subprocess, numpy as np, cv2, os
os.makedirs('/tmp/bahan2/lut', exist_ok=True); jenis = sys.argv[1]
def prores(file, n, f, alfa=False, q=9):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra' if alfa else 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-c:v', 'prores_ks', '-profile:v', '4444' if alfa else '3', '-pix_fmt', 'yuva444p10le' if alfa else 'yuv422p10le', '-qscale:v', str(q), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-threads', '2', file], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(f(i).tobytes())
    p.stdin.close(); p.wait(); print(os.path.basename(file), n, os.path.getsize(file) // 1024, 'KB')
if jenis == 'langit':
    A = Sumber('/tmp/klip/st_awan.mp4', 1., 4.2, saring='crop=1080:608:0:560', simpan=100)
    def garis(p, q, geser, r):                                               # petir: titik tengah digeser acak berulang
        L = [np.array(p, float), np.array(q, float)]
        while np.hypot(*(L[1] - L[0])) > 9:
            N = [L[0]]
            for u, v in zip(L, L[1:]): d = v - u; m = (u + v) / 2 + np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d)) * r.uniform(-1, 1) * geser; N += [m, v]
            L = N; geser *= .54
        return L
    def petir(biji, p, q):
        r = np.random.RandomState(biji); z = np.zeros((1080, 1920), np.float32); L = garis(p, q, 95, r); cv2.polylines(z, [np.int32(L)], False, 1., 6, cv2.LINE_AA)
        for _ in range(7):
            i = r.randint(len(L) // 7, len(L) - 5); d = np.array([r.choice([-1, 1]) * r.uniform(90, 270), r.uniform(60, 230)]); c = garis(L[i], L[i] + d, 38, r); n = len(c)
            for j in range(n - 1): cv2.line(z, tuple(np.int32(c[j])), tuple(np.int32(c[j + 1])), float(.75 * (1 - j / n)), 3 if j < n / 2 else 2, cv2.LINE_AA)
        g = cv2.GaussianBlur(z, (0, 0), 7) * 2.2 + cv2.GaussianBlur(z, (0, 0), 28) * 3.2 + cv2.GaussianBlur(cv2.resize(z, (480, 270), interpolation=cv2.INTER_AREA), (0, 0), 42).repeat(4, 0).repeat(4, 1) * 5.5
        return np.clip(z, 0, 1), g
    P = [petir(11, (560, -20), (330, 640)), petir(5, (1560, -20), (1700, 600))]; E1 = {33: 1., 34: .45, 35: .95, 36: .6, 37: .35, 38: .2, 39: .1, 40: .05}; E2 = {47: .8, 48: .3, 49: .65, 50: .4, 51: .22, 52: .1, 53: .05}
    def f(i):
        z = A.frame(i).astype(np.float32); g = z.mean(2, keepdims=True); z = (g * .75 + z * .25) * np.array([1.12, 1., .90]); z = np.clip((z - 60) * 1.15 + 22, 0, 255) * .72
        for (inti, sinar), E in zip(P, (E1, E2)):
            w = E.get(i, 0.)
            if w: z = z * (1 + w * (.7 + 2.6 * np.minimum(sinar, 1.6)))[..., None] ** 1. + sinar[..., None] * w * np.array([150., 112., 96.]); z = z * (1 - inti[..., None] * w) + inti[..., None] * w * np.array([255., 246., 238.])
        return np.clip(z, 0, 255).astype(np.uint8)
    prores('/tmp/bahan2/langit_badai.mov', 80, f); cv2.imwrite('/tmp/lembar/langit.jpg', np.hstack([cv2.resize(f(i), (480, 270), interpolation=cv2.INTER_AREA) for i in (30, 33, 36, 49)]))
if jenis == 'logo':
    L = cv2.imread('/tmp/pc/Logo Channel.png'); b = cv2.resize(L, (1920, 1920), interpolation=cv2.INTER_CUBIC)[420:1500]; b = cv2.GaussianBlur(cv2.resize(b, (480, 270), interpolation=cv2.INTER_AREA), (0, 0), 34); b = cv2.resize(b, (1920, 1080), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    Y, X = np.mgrid[0:1080, 0:1920]; v = np.clip(1 - ((X - 960) / 1250.) ** 2 - ((Y - 430) / 900.) ** 2, .12, 1)[..., None]; b = b * .55 * v; r = np.random.RandomState(1).uniform(-.6, .6, b.shape); b = np.clip(b + r, 0, 255).astype(np.uint8)
    s = 640; l = cv2.resize(L, (s, s), interpolation=cv2.INTER_AREA); m = np.zeros((s * 4, s * 4), np.uint8); R = 76 * 4; q = s * 4; cv2.rectangle(m, (R, 0), (q - R, q), 255, -1); cv2.rectangle(m, (0, R), (q, q - R), 255, -1); [cv2.circle(m, c, R, 255, -1) for c in ((R, R), (q - R, R), (R, q - R), (q - R, q - R))]; m = cv2.resize(m, (s, s), interpolation=cv2.INTER_AREA)
    d = np.zeros((1080, 1920, 4), np.uint8); y, x = 432 - s // 2, 960 - s // 2; bay = np.zeros((1080, 1920), np.float32); bay[y + 22:y + 22 + s, x:x + s] = m; bay = cv2.GaussianBlur(bay, (0, 0), 26) * .55
    a = np.zeros((1080, 1920), np.float32); a[y:y + s, x:x + s] = m / 255.; rgb = np.zeros((1080, 1920, 3), np.float32); rgb[y:y + s, x:x + s] = l; al = a + bay / 255 * (1 - a); d[..., :3] = np.clip(rgb * (a / np.maximum(al, 1e-4))[..., None], 0, 255); d[..., 3] = al * 255
    prores('/tmp/bahan2/logo_latar.mov', 121, lambda i: b, q=5); prores('/tmp/bahan2/logo_depan.mov', 121, lambda i: d, True, q=5); cv2.imwrite('/tmp/lembar/logo.jpg', cv2.resize((b * (1 - al[..., None]) + d[..., :3] * al[..., None]).astype(np.uint8), (960, 540)))
if jenis == 'lut':
    n = 33; g = np.linspace(0, 1, n); B, G, R = np.meshgrid(g, g, g, indexing='ij'); C = np.stack([R, G, B], -1).reshape(-1, 3)
    lum = lambda c: (c * [.2126, .7152, .0722]).sum(1, keepdims=True); S = lambda x, k: x + k * (x - .5) * (1 - np.abs(2 * x - 1)) * 1.0 if False else np.clip(x + k * np.sin(2 * np.pi * (x - .5)) / (2 * np.pi) * 1., 0, 1)
    def nada(c, gelap, terang, kont, jenuh):
        l = lum(c); w = np.clip(1 - l / .55, 0, 1) ** 1.3; h = np.clip((l - .42) / .58, 0, 1) ** 1.2; z = c + w * np.array(gelap) * (c + .06) + h * np.array(terang) * c; z = S(np.clip(z, 0, 1), kont); l2 = lum(z); return np.clip(l2 + (z - l2) * jenuh, 0, 1)
    def tulis_(f, z, judul):
        open(f'/tmp/bahan2/lut/{f}.cube', 'w').write(f'# {judul}, dibuat sendiri\nTITLE "{judul}"\nLUT_3D_SIZE {n}\n' + '\n'.join('%.6f %.6f %.6f' % tuple(v) for v in z) + '\n')
    tulis_('SE_Emas', nada(C, (-.10, .02, .12), (.09, .02, -.13), .22, 1.06), 'Channel Emas')
    tulis_('SE_Es', nada(C, (-.12, 0., .16), (-.02, .01, .04), .26, .94), 'Channel Es')
    tulis_('SE_Hijau', nada(C, (-.16, .06, .02), (-.01, .03, -.05), .20, .90), 'Channel Hijau')
    tulis_('SE_Stok', nada(C, (-.06, 0., .10), (.03, .01, -.05), .16, .92), 'Channel Stok')
    import colorsys
    def putar(c):
        h, s, v = colorsys.rgb_to_hsv(*c); k = max(0., 1 - abs(((h + .5) % 1) - .5 - .03) / .14); k = min(1., k * 1.8) * min(1, s * 1.6); return colorsys.hsv_to_rgb((h + .52 * k) % 1, s * (1 - .12 * k), v)
    tulis_('SE_Bunga_Biru', np.array([putar(c) for c in C]), 'Channel Bunga Merah jadi Biru')
    l = lum(C); tulis_('SE_Hitam_Putih', np.repeat(S(np.clip(l * 1.02 - .01, 0, 1), .34), 3, 1), 'Channel Hitam Putih'); print(os.listdir('/tmp/bahan2/lut'))
if jenis == 'srt':
    V = json.load(open('/tmp/musik/vo2.json')); M = dict(V1a=0., V1b=3.6, V2=9.7, V3=15.3, V4=19.95, V5=32.1, V6=41., V7=51.1, V8=56.1)
    W = [(w[0], M[k] + V[k]['mulai_kata'] + w[1] - V[k]['a'], M[k] + V[k]['mulai_kata'] + w[2] - V[k]['a'], k) for k in M for w in V[k]['w']]
    G = json.load(open('/tmp/eng/x/gen/waktu.json'))['9.9'][:9]; W += [(w[0], 68.06 + w[1] - G[0][1], 68.06 + w[2] - G[0][1], 'V9') for w in G]
    B, c = [], []
    for i, w in enumerate(W):
        c.append(w); t = ' '.join(x[0] for x in c); nx = W[i + 1] if i + 1 < len(W) else None
        if nx is None or nx[3] != w[3] or len(t) + len(nx[0]) + 1 > 40 or w[0][-1] in '.?!' or (w[0][-1] in ',' and len(t) > 18): B.append((c[0][1], w[2], t)); c = []
    f = lambda s: '%02d:%02d:%02d,%03d' % (s // 3600, s % 3600 // 60, s % 60, round((s % 1) * 1000) % 1000); T = []
    for i, (a, b, t) in enumerate(B): b = min(b + .25, B[i + 1][0] - .04) if i + 1 < len(B) else b + .25; T.append(f'{i + 1}\n{f(a)} --> {f(b)}\n{t}\n')
    open('/tmp/bahan2/subtitle_trailer.srt', 'w', encoding='utf-8').write('\n'.join(T)); print(len(T), 'baris,', T[0].split('\n')[1:3], T[-1].split('\n')[1:3])
