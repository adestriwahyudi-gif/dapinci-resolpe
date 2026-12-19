# tex_phone.py - phone textures from the CC0 Wilfredor photo: back (anonymized: LEICA + HUAWEI text inpainted),
# back (original, for the reveal), front. Alpha cutouts from the white studio background.
import numpy as np, cv2
SRC = 'D:/Video Kerja/Huawai P30 Pro/aset/produk/p30pro_wilfredor_cc0.jpg'
O = 'D:/Video Kerja/Huawai P30 Pro/tes/tex/'
SP = 'C:/Users/NAMA/AppData/Local/Temp/scratchpad/'
im = cv2.imread(SRC)

def anon(img):
    out = img.copy()
    for (y0, y1, x0, x1, dil) in [(1650, 2400, 4020, 4260, 7), (3840, 4440, 4000, 4190, 13)]:
        reg = out[y0:y1, x0:x1]
        g = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY).astype(np.float32)
        bgm = cv2.medianBlur(g.astype(np.uint8), 41).astype(np.float32)
        m = ((g - bgm) > 14).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((dil, dil), np.uint8))
        filled = cv2.inpaint(reg, m, 21, cv2.INPAINT_TELEA)
        # re-grain the filled pixels like the surrounding glass
        noise_sd = float(np.std((g - bgm)[m == 0]))
        rng = np.random.default_rng(1)
        nz = rng.normal(0, noise_sd * 0.9, filled.shape[:2])[..., None]
        sm = cv2.GaussianBlur(filled.astype(np.float32), (0, 0), 3)
        filled = np.where(m[..., None] > 0, np.clip(sm + nz, 0, 255), filled).astype(np.uint8)
        out[y0:y1, x0:x1] = filled
    return out

def cutout(img, x0, x1, y0, y1, pad=60):
    crop = img[y0 - pad:y1 + pad, x0 - pad:x1 + pad]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    bgmask = ((hsv[..., 2] > 200) & (hsv[..., 1] < 40)).astype(np.uint8)
    h, w = bgmask.shape
    ff = np.zeros((h + 2, w + 2), np.uint8)
    reach = bgmask.copy() * 255
    for (sx, sy) in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1)]:
        if reach[sy, sx]:
            cv2.floodFill(reach, ff, (sx, sy), 128)
    bg = (reach == 128).astype(np.uint8)
    fg = 1 - bg
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    fg = (lab == k).astype(np.uint8)
    fg = cv2.erode(fg, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.2)
    ys, xs = np.where(fg > 0)
    bb = (xs.min(), xs.max() + 1, ys.min(), ys.max() + 1)
    rgba = np.dstack([crop, (a * 255).astype(np.uint8)])[bb[2]:bb[3], bb[0]:bb[1]]
    # de-fringe: pull edge colors toward the interior (white halo from the backdrop)
    alpha = rgba[..., 3:4].astype(np.float32) / 255
    inner = cv2.erode((alpha[..., 0] > 0.99).astype(np.uint8), np.ones((9, 9), np.uint8))
    blurred = cv2.blur(rgba[..., :3].astype(np.float32) * inner[..., None], (25, 25)) / np.maximum(cv2.blur(inner.astype(np.float32), (25, 25))[..., None], 1e-3)
    edge = (alpha[..., 0] < 0.99) & (alpha[..., 0] > 0)
    col = rgba[..., :3].astype(np.float32)
    col[edge] = blurred[edge]
    rgba[..., :3] = np.clip(col, 0, 255).astype(np.uint8)
    return rgba

an = anon(im)
back_anon = cutout(an, 3679, 5798, 300, 4809)
back_orig = cutout(im, 3679, 5798, 300, 4809)
front = cutout(im, 711, 2822, 300, 4809)
for nm, a in [('phone_back_anon', back_anon), ('phone_back_real', back_orig), ('phone_front', front)]:
    h, w = a.shape[:2]
    a2 = cv2.resize(a, (1000, int(round(1000 * h / w))), interpolation=cv2.INTER_AREA)
    cv2.imwrite(O + nm + '.png', a2)
    print(nm, a.shape, '->', a2.shape)
prev = cv2.resize(cv2.imread(O + 'phone_back_anon.png', cv2.IMREAD_UNCHANGED), (400, 846))
bgc = np.full((846, 400, 3), (40, 30, 20), np.uint8)
al = prev[..., 3:4] / 255.0
cv2.imwrite(SP + 'anon_prev.jpg', (prev[..., :3] * al + bgc * (1 - al)).astype(np.uint8))
