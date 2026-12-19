# qa_xl.py - Claude-only layout check of shot_px11xl.py without Resolve: re-projects the phones' faces with the kit's own
# pose + camera maths (Px.wpt / Px.atpx, same as the tracked overlays) and warps the real textures, at chosen frames.
#   python3 qa_xl.py out.jpg 0 60 100 130 179
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
import shot_px11xl as S
from gaya_pixel import TEX, BAR_W, BAR_H, BAR_TEX, loc_back, mkhp, W, H

p = S.build()
NAMES = {'HP_Canyon': 'canyon', 'HP_Fog': 'fog', 'HP_Olive': 'olive', 'HP_Obsidian': 'obsidian'}
hp = mkhp('canyon', True); PW, PHh, TT = hp.PW, hp.PH, hp.TT


def coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


_c = {}
def tex(n):
    if n not in _c: _c[n] = Image.open(TEX + n).convert('RGBA')
    return _c[n]


def faces(w_, t):
    x2, y2, z2 = PW / 2, PHh / 2, TT / 2
    fr = tex('pv_front_%s.png' % w_).copy()
    if w_ == 'canyon':
        sc = tex('scr_kunci_xl.png' if t >= 94 else 'scr_black.png'); bz = (1000 - sc.width) // 2
        fr.alpha_composite(sc, (bz, bz))
    bx, by, bzz = loc_back(*BAR_TEX, hp=hp, bar=True)
    return [(fr, [(-x2, y2, z2), (x2, y2, z2), (x2, -y2, z2), (-x2, -y2, z2)], (0, 0, 1)),
            (tex('pv_back_%s.png' % w_), [(x2, y2, -z2), (-x2, y2, -z2), (-x2, -y2, -z2), (x2, -y2, -z2)], (0, 0, -1)),
            (tex('pv_bar_%s.png' % w_), [(bx + BAR_W / 2, by + BAR_H / 2, bzz), (bx - BAR_W / 2, by + BAR_H / 2, bzz),
                                         (bx - BAR_W / 2, by - BAR_H / 2, bzz), (bx + BAR_W / 2, by - BAR_H / 2, bzz)], (0, 0, -1)),
            (tex('pv_side_r_%s.png' % w_), [(x2, y2 * .9, z2), (x2, y2 * .9, -z2), (x2, -y2 * .9, -z2), (x2, -y2 * .9, z2)], (1, 0, 0)),
            (tex('pv_side_l_%s.png' % w_), [(-x2, y2 * .9, -z2), (-x2, y2 * .9, z2), (-x2, -y2 * .9, z2), (-x2, -y2 * .9, -z2)], (-1, 0, 0))]


def frame(t):
    im = Image.new('RGBA', (W, H), (40, 24, 22, 255))
    d = ImageDraw.Draw(im)
    for yy in range(0, H, 8):
        v = yy / H; d.rectangle([0, yy, W, yy + 8], fill=(int(40 + 70 * math.exp(-((v - .48) / .3) ** 2)), int(24 + 36 * math.exp(-((v - .48) / .3) ** 2)), 22, 255))
    cam = np.array(S.keyat(p.cams['Kamera_3D'][0], t), float)
    items = []
    for nm, w_ in NAMES.items():
        sc = p.poses[nm][0][2]; sc = 1.0 if sc is None else S.keyat(sc, t)
        if sc < 0.01: continue
        o = np.array(p.wpt(nm, (0, 0, 0), t))
        for img, cs, n in faces(w_, t):
            wc = [np.array(p.wpt(nm, c_, t)) for c_ in cs]; ctr = np.mean(wc, axis=0)
            nn = np.array(p.wpt(nm, n, t)) - o
            if nn @ (cam - ctr) <= 0: continue
            pts = [p.atpx(tuple(c_), t) for c_ in wc]
            items.append((p.depth(tuple(ctr), t)[0] - (0.05 if img.width < 900 and img.height < 400 else 0), img, pts))
    items.sort(key=lambda a: -a[0])
    for dep, img, pts in items:
        xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
        x0, y0 = int(max(0, min(xs) - 2)), int(max(0, min(ys) - 2)); x1, y1 = int(min(W, max(xs) + 2)), int(min(H, max(ys) + 2))
        if x1 <= x0 or y1 <= y0: continue
        w, h = img.size
        co = coeffs([(a - x0, b - y0) for a, b in pts], [(0, 0), (w, 0), (w, h), (0, h)])
        im.alpha_composite(img.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, co, Image.BICUBIC), (x0, y0))
    d = ImageDraw.Draw(im)
    if t >= 131: d.rectangle([133, 352 - 50, 947, 352 + 50], outline=(255, 255, 255, 255), width=3)    # title box
    if t >= 126: d.rectangle([402, 268 - 22, 678, 268 + 22], outline=(255, 255, 255, 255), width=2)
    if t >= 142: d.rectangle([180, 448 - 20, 900, 448 + 20], outline=(255, 255, 255, 255), width=2)
    d.rectangle([0, int(H * .8), W, H], outline=(255, 60, 60, 255), width=4)
    d.text((20, 20), 'f%d' % t, fill=(255, 255, 255, 255))
    return im.convert('RGB')


out = ARGS[0]; fs = [int(a) for a in ARGS[1:]]
ims = [frame(t).resize((360, 640)) for t in fs]
sheet = Image.new('RGB', (370 * len(ims), 640), (0, 0, 0))
for i, a in enumerate(ims): sheet.paste(a, (i * 370, 0))
sheet.save(out, quality=88); print('ok', out)
