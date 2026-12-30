import sys, json, time; sys.path.insert(0, '/tmp/efek')
from efek import *
import concurrent.futures as cf
W_, H_ = 1920, 1080
def baca(k, a, b):
    S = Sumber(f'/tmp/klip/{k}.mp4', a, b); return [S.frame(i).copy() for i in range(int(round((b - a) * 30)))]
def bidang(nama, k, a, b, sudut, acuan=0):
    F = baca(k, a, b); H = lacak(F[acuan:], sudut); h0 = lacak(F[:acuan + 1], sudut, True) if acuan else [np.eye(3)]
    HH = h0[:-1] + H; Q = [cv2.perspectiveTransform(np.float32([sudut]), h)[0].tolist() if h is not None else None for h in HH]
    i = len(F) - 1; v = F[i].copy(); q = Q[i] or [q for q in Q if q][-1]; cv2.polylines(v, [np.int32(q)], True, (0, 255, 255), 4); u = F[acuan].copy(); cv2.polylines(u, [np.int32(sudut)], True, (0, 255, 0), 4)
    cv2.imwrite(f'/tmp/lembar/lc_{nama}.jpg', cv2.resize(np.hstack([u, v]), (1600, 450), interpolation=cv2.INTER_AREA)); return nama, Q
def titik(nama, k, a, b, kotak, cari=60):
    F = baca(k, a, b); x0, y0, x1, y1 = kotak; T = cv2.cvtColor(F[0], 6)[y0:y1, x0:x1]; px, py = x0, y0; R = []; h, w = T.shape
    for f in F:
        g = cv2.cvtColor(f, 6); sx, sy = max(0, px - cari), max(0, py - cari); A = g[sy:sy + h + 2 * cari, sx:sx + w + 2 * cari]; r = cv2.matchTemplate(A, T, cv2.TM_CCOEFF_NORMED); _, mx, _, (ax, ay) = cv2.minMaxLoc(r)
        px, py = sx + ax, sy + ay; R.append([px + w / 2, py + h / 2, float(mx)]); T = g[py:py + h, px:px + w].copy() if mx > .6 else T
    v = F[-1].copy(); cv2.circle(v, (int(R[-1][0]), int(R[-1][1])), 40, (0, 255, 255), 4); u = F[0].copy(); cv2.rectangle(u, (x0, y0), (x1, y1), (0, 255, 0), 4)
    cv2.imwrite(f'/tmp/lembar/lc_{nama}.jpg', cv2.resize(np.hstack([u, v]), (1600, 450), interpolation=cv2.INTER_AREA)); return nama, R
J = [(titik, ('kamu', 'er_berkuda_di_dunia_luas', 0., 2.2, (1270, 630, 1410, 800), 40)),
     (bidang, ('lantai', 're_requiem_trailer_3_2_04_2_09', 1.6, 3.8, [(800, 760), (1130, 760), (1330, 1070), (600, 1070)], 0)),
     (bidang, ('papan', 're_re2_2019_0_16_0_18', 1.2, 2.35, [(330, 130), (930, 130), (930, 600), (330, 600)], 0)),
     (titik, ('mata', 'st_mata', 3.4, 5.9, (690, 230, 880, 350), 30))]
T = time.time()
with cf.ProcessPoolExecutor(4) as ex: R = [x.result() for x in [ex.submit(f, *a) for f, a in J]]
D = dict(R); json.dump(D, open('/tmp/bahan2/lacak.json', 'w'))
for k, v in D.items(): print(k, len(v), 'lepas', sum(x is None for x in v), v[0], v[-1])
print(round(time.time() - T, 1))
