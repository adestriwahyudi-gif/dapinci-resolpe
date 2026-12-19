# prep_hp.py - procedural Samsung Galaxy Z TriFold textures (unfolded 214.1 x 159.2 x 3.9 mm, folded 159.2 x 75 x 12.9 mm,
# 309 g; GSMArena / Samsung spec pages). Design read from the reference photos in 03_Aset/referensi (reference only):
# three panels joined by two hinges, 10" inner screen across all three, 6.5" cover screen on the BACK of the middle panel
# (punch hole top centre), carbon-weave "Crafted Black" backs, vertical pill camera island with 3 lenses + flash on the
# outer back corner of the camera panel. Fold order: left panel (A) first, camera panel (C) last (wrong order = warning).
# Panels as seen from the FRONT (inner screen towards the viewer): A left | M middle | C right (camera on C's back).
# Outputs (04_Edit/tex): tf_front_{A,M,C}.png (bezel/screen box), tf_glass_{A,M,C}.png (crease sheen overlay),
# tf_back_A.png, tf_back_M.png (cover screen frame), tf_cover_glass.png, tf_back_C[_logo].png, tf_frame_{A,M,C}.png,
# tf_cam_rim.png / tf_cam_cap.png (raised camera pill), side strips, inner screens scr_in_<name>_{A,M,C}.png,
# cover screens scr_cv_<name>.png.  python prep_hp.py [body scr]
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *

PW_MM, PH_MM = 214.1 / 3.0, 159.2
TW = 1000; TH = int(round(TW * PH_MM / PW_MM))          # 2231
K = TW / PW_MM                                           # px per mm (14.01)
R = int(9 * K)                                           # outer corner radius
RM = int(2.2 * K)                                        # middle panel corners (hinge housings)
BZ = int(2.4 * K)                                        # inner screen bezel on outer edges
TIT = (54, 56, 61); TIT_L = (92, 95, 102)                 # dark titanium frame
NAVY = (11, 20, 36); SILVER = (200, 208, 218); WHITE = (238, 241, 245); GOLD = (214, 183, 126); CORAL = (226, 102, 90)
S2 = 2
CORNERS = {'A': (True, False, False, True), 'M': (False, False, False, False), 'C': (False, True, True, False)}   # TL TR BR BL (front view)


def cmask(w, h, r, corners, rsmall=0):
    """L mask with rounded corners only where corners[i] (TL, TR, BR, BL)"""
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    d.rectangle([0, 0, w - 1, h - 1], fill=255)
    for i, (cx, cy) in enumerate(((0, 0), (w, 0), (w, h), (0, h))):
        rr = r if corners[i] else rsmall
        if rr <= 0: continue
        sx = 1 if cx == 0 else -1; sy = 1 if cy == 0 else -1
        x0, y0 = (cx, cy) if cx == 0 else (cx - rr, cy); y0 = cy if cy == 0 else cy - rr
        d.rectangle([x0, y0, x0 + rr, y0 + rr], fill=0)
        ex = cx if cx == 0 else cx - 2 * rr; ey = cy if cy == 0 else cy - 2 * rr
        d.ellipse([ex, ey, ex + 2 * rr, ey + 2 * rr], fill=255)
    return m


def flip_corners(c):
    """front-view corners -> as seen from behind (mirror left/right)"""
    tl, tr, br, bl = c
    return (tr, tl, bl, br)


def pmask(p, s=1, back=False):
    c = CORNERS[p]; c = flip_corners(c) if back else c
    return cmask(TW * s, TH * s, R * s, c, rsmall=RM * s)


def carbon(w, h, seed=0, base=(26, 27, 30)):
    """carbon-weave twill: diagonal strands, alternating sheen"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    p = 22.0
    u = (xx + yy) / p; v = (xx - yy) / p
    cell = (np.floor(u) + np.floor(v)) % 2
    strand = np.where(cell > 0, np.abs(np.sin(u * math.pi)), np.abs(np.sin(v * math.pi)))
    sheen = 0.5 + 0.5 * np.sin((xx * 0.6 + yy) / (w * 0.9) * math.pi * 2 + seed)
    val = 0.55 + 0.25 * strand * (0.6 + 0.4 * cell) + 0.25 * sheen
    a = np.zeros((h, w, 4), np.float32); a[..., 3] = 255
    for ch in range(3): a[..., ch] = base[ch] * val
    return arr2img(a)


def edge_hl(im, m, s=1, strength=0.55):
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(7 * s + (1 - (7 * s) % 2))))
    hl = fill(im.size, (190, 196, 206)); hl.putalpha(edge.point(lambda v: int(v * strength)))
    return Image.alpha_composite(im, hl)


# ------------------------------------------------------------------ inner (front) faces
def screen_box(p):
    """inner screen rectangle on the panel's front texture (bezel only on outer edges)"""
    x0 = BZ if p == 'A' else 0; x1 = TW - BZ if p == 'C' else TW
    return (x0, BZ, x1, TH - BZ)


INNER_W = 3 * TW - 2 * BZ; INNER_H = TH - 2 * BZ          # whole 10" screen (2933 x 2165)


def front(p):
    s = S2; m = pmask(p, s)
    im = fill((TW * s, TH * s), TIT); d = ImageDraw.Draw(im)
    inset = int(0.5 * K * s)
    bz = Image.new('L', im.size, 0); bd = ImageDraw.Draw(bz)
    c = CORNERS[p]
    bm = cmask(TW * s - 2 * inset, TH * s - 2 * inset, (R - 7) * s, c, rsmall=0)
    bz.paste(bm, (inset, inset))
    im.paste(fill(im.size, (5, 6, 8)), (0, 0), bz)
    x0, y0, x1, y1 = [v * s for v in screen_box(p)]
    sm = Image.new('L', im.size, 0); sm.paste(cmask(x1 - x0, y1 - y0, int((R - BZ) * s), c, rsmall=0), (x0, y0))
    im.paste(fill(im.size, (1, 1, 2)), (0, 0), sm)
    im = edge_hl(im, m, s, 0.4); im.putalpha(m)
    return im.resize((TW, TH), Image.LANCZOS)


def glass(p):
    """overlay on the inner screen: crease shading at the hinge edges + faint sheen"""
    s = 1; im = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    a = np.zeros((TH, TW, 4), np.float32)
    xx = np.arange(TW, dtype=np.float32)
    al = np.zeros(TW, np.float32)
    if p in ('M', 'C'): al += np.exp(-(xx / 26.0) ** 2) * 60          # left hinge crease
    if p in ('A', 'M'): al += np.exp(-((TW - xx) / 26.0) ** 2) * 60   # right hinge crease
    a[..., :3] = 255; a[..., 3] = al[None, :]
    g = arr2img(a)
    sh = Image.new('L', (TW, TH), 0); off = {'A': 0, 'M': -TW, 'C': -2 * TW}[p]
    ImageDraw.Draw(sh).polygon([(off + 1.1 * TW, 0), (off + 1.5 * TW, 0), (off + 0.6 * TW, TH), (off + 0.2 * TW, TH)], fill=14)
    w = fill((TW, TH), (255, 255, 255)); w.putalpha(sh)
    im = Image.alpha_composite(g, w)
    x0, y0, x1, y1 = screen_box(p)
    m = Image.new('L', (TW, TH), 0); m.paste(cmask(x1 - x0, y1 - y0, R - BZ, CORNERS[p]), (x0, y0))
    im.putalpha(ImageChops.multiply(im.getchannel('A'), m))
    return im


# ------------------------------------------------------------------ backs (as seen from behind)
CAM = dict(cx=50 + 108, cy=50 + 308, w=217, h=616)        # pill centre/size on tf_back_C (seen from behind)
LENS = [(CAM['cx'], CAM['cy'] - 205), (CAM['cx'], CAM['cy']), (CAM['cx'], CAM['cy'] + 205)]
FLASH = (CAM['cx'] + 175, CAM['cy'] - 205)


def back_plain(p, seed=0, logo=False):
    s = S2; m = pmask(p, s, back=True)
    im = carbon(TW * s, TH * s, seed=seed)
    im = edge_hl(im, m, s, 0.5)
    if logo:
        f = F('segoe_b', 50 * s); d = ImageDraw.Draw(im)
        draw_text(d, (TW * s / 2 - text_size('SAMSUNG', f, 10 * s) / 2, 1960 * s), 'SAMSUNG', f, (128, 132, 140), 10 * s)
    im.putalpha(m)
    return im


def lens_img(rad, s=2):
    S = rad * 2 * s; im = Image.new('RGBA', (S + 8, S + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2 + 4
    d.ellipse([4, 4, S + 4, S + 4], fill=(70, 72, 78)); d.ellipse([4 + 5 * s, 4 + 5 * s, S + 4 - 5 * s, S + 4 - 5 * s], fill=(14, 15, 18))
    for k, (rr, col) in enumerate(((0.72, (22, 24, 30)), (0.52, (10, 12, 22)), (0.3, (30, 36, 70)), (0.14, (6, 6, 10)))):
        r_ = rad * s * rr; d.ellipse([c - r_, c - r_, c + r_, c + r_], fill=col)
    d.ellipse([c - rad * s * 0.38, c - rad * s * 0.46, c - rad * s * 0.18, c - rad * s * 0.26], fill=(150, 160, 210, 200))
    d.ellipse([c + rad * s * 0.12, c + rad * s * 0.16, c + rad * s * 0.22, c + rad * s * 0.26], fill=(120, 90, 160, 160))
    return im.resize((S // s + 4, S // s + 4), Image.LANCZOS)


def cam_cap():
    """raised pill (square texture h x h, pill centred), seen from behind"""
    h = CAM['h']; w = CAM['w']; im = Image.new('RGBA', (h, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0 = (h - w) // 2
    d.rounded_rectangle([x0, 0, x0 + w - 1, h - 1], w // 2, fill=(30, 31, 35), outline=(110, 114, 122), width=5)
    for (lx, ly) in LENS:
        L = lens_img(88); im.alpha_composite(L, (int(h / 2 + (lx - CAM['cx']) - L.size[0] / 2), int(h / 2 + (ly - CAM['cy']) - L.size[1] / 2)))
    return im


def cam_rim():
    h = CAM['h']; w = CAM['w']; im = Image.new('RGBA', (h, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([(h - w) // 2, 0, (h - w) // 2 + w - 1, h - 1], w // 2, fill=(78, 81, 88))
    return im


def back_C(logo=False):
    im = back_plain('C', seed=2, logo=logo)
    s = S2; d = ImageDraw.Draw(im)
    # flat print of the pill (seen when the raised planes are edge-on) + flash
    h = CAM['h']; w = CAM['w']
    sh = Image.new('L', im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([(CAM['cx'] - w / 2) * s, (CAM['cy'] - h / 2) * s, (CAM['cx'] + w / 2) * s, (CAM['cy'] + h / 2) * s], w * s // 2, fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(10 * s)); dk = fill(im.size, (0, 0, 0)); dk.putalpha(sh); im = Image.alpha_composite(im, dk)
    d = ImageDraw.Draw(im); fx, fy = FLASH
    d.ellipse([(fx - 24) * s, (fy - 24) * s, (fx + 24) * s, (fy + 24) * s], fill=(70, 72, 78)); d.ellipse([(fx - 17) * s, (fy - 17) * s, (fx + 17) * s, (fy + 17) * s], fill=(236, 226, 196))
    im.putalpha(pmask('C', s, back=True))
    return im.resize((TW, TH), Image.LANCZOS)


CV_BOX = (int(1.6 * K), int(1.6 * K), TW - int(1.6 * K), TH - int(1.6 * K))   # cover screen box on tf_back_M
CV_W, CV_H = CV_BOX[2] - CV_BOX[0], CV_BOX[3] - CV_BOX[1]
CV_R = int(6.5 * K)


def back_M():
    s = S2; m = pmask('M', s, back=True)
    im = fill((TW * s, TH * s), TIT); d = ImageDraw.Draw(im)
    i = int(0.5 * K * s); d.rounded_rectangle([i, i, TW * s - i, TH * s - i], RM * s, fill=(5, 6, 8))
    x0, y0, x1, y1 = [v * s for v in CV_BOX]; d.rounded_rectangle([x0, y0, x1, y1], CV_R * s, fill=(1, 1, 2))
    im = edge_hl(im, m, s, 0.45); im.putalpha(m)
    return im.resize((TW, TH), Image.LANCZOS)


def cover_glass():
    s = S2; im = Image.new('RGBA', (TW * s, TH * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = TW / 2, CV_BOX[1] + 70
    d.ellipse([(cx - 20) * s, (cy - 20) * s, (cx + 20) * s, (cy + 20) * s], fill=(0, 0, 0, 255))
    d.ellipse([(cx - 8) * s, (cy - 8) * s, (cx + 8) * s, (cy + 8) * s], fill=(26, 30, 52, 255))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).polygon([(0.5 * TW * s, 0), (0.8 * TW * s, 0), (0.2 * TW * s, TH * s), (-0.1 * TW * s, TH * s)], fill=16)
    sh = ImageChops.multiply(sh, rrmask(TW * s, TH * s, CV_R * s, box=[v * s for v in CV_BOX]))
    g = fill(im.size, (255, 255, 255)); g.putalpha(sh)
    return Image.alpha_composite(im, g).resize((TW, TH), Image.LANCZOS)


def frame_tex(p):
    im = fill((TW, TH), TIT); im.putalpha(pmask(p)); return im


def strip(w, h, col, items, horiz=False):
    a = lin(w, h, [(0, tuple(max(0, v - 20) for v in col)), (0.5, tuple(min(255, v + 30) for v in col)), (1, tuple(max(0, v - 24) for v in col))],
            ang=0 if not horiz else 90)
    im = arr2img(a); d = ImageDraw.Draw(im); L = h if not horiz else w
    for kind, pf, sz in items:
        c = pf * L
        if kind == 'btn':
            d.rounded_rectangle([w * 0.15, c - sz / 2, w * 0.85, c + sz / 2], 12, fill=tuple(min(255, v + 26) for v in col))
        elif kind == 'usb':
            d.rounded_rectangle([c - sz / 2, h * 0.22, c + sz / 2, h * 0.78], 14, fill=(8, 8, 10))
        elif kind == 'hinge':      # segmented hinge spine
            for k in range(1, 12):
                y = k * h / 12.0; d.line([(0, y), (w, y)], fill=tuple(max(0, v - 30) for v in col), width=3)
    return im


# ------------------------------------------------------------------ screens (own One-UI-like design, no real logos)
ICONS = [((52, 120, 246), 'phone'), ((46, 184, 92), 'msg'), ((240, 72, 92), 'cam'), ((255, 170, 40), 'gal'), ((120, 128, 140), 'set'),
         ((235, 60, 60), 'play'), ((60, 170, 120), 'map'), ((250, 110, 40), 'music'), ((70, 140, 255), 'mail'), ((130, 90, 230), 'cal'),
         ((40, 40, 46), 'clock'), ((250, 200, 60), 'note'), ((30, 150, 230), 'cloud'), ((220, 70, 160), 'shop'), ((90, 200, 210), 'fit')]


def glyph(d, kind, cx, cy, s, col=(255, 255, 255)):
    w = max(3, int(s * 0.09))
    if kind == 'phone': d.arc([cx - s * .3, cy - s * .3, cx + s * .3, cy + s * .3], 100, 260, fill=col, width=w * 2)
    elif kind == 'msg': d.rounded_rectangle([cx - s * .3, cy - s * .24, cx + s * .3, cy + s * .18], s * .1, outline=col, width=w); d.polygon([(cx - s * .12, cy + s * .16), (cx - s * .2, cy + s * .32), (cx + s * .02, cy + s * .18)], fill=col)
    elif kind == 'cam': d.rounded_rectangle([cx - s * .3, cy - s * .18, cx + s * .3, cy + s * .24], s * .06, outline=col, width=w); d.ellipse([cx - s * .12, cy - s * .08, cx + s * .12, cy + s * .16], outline=col, width=w)
    elif kind == 'gal': d.polygon([(cx - s * .3, cy + s * .22), (cx - s * .06, cy - s * .12), (cx + s * .1, cy + s * .08), (cx + s * .18, cy), (cx + s * .3, cy + s * .22)], fill=col)
    elif kind == 'set': d.ellipse([cx - s * .26, cy - s * .26, cx + s * .26, cy + s * .26], outline=col, width=w * 2); d.ellipse([cx - s * .08, cy - s * .08, cx + s * .08, cy + s * .08], fill=col)
    elif kind == 'play': d.polygon([(cx - s * .14, cy - s * .22), (cx + s * .24, cy), (cx - s * .14, cy + s * .22)], fill=col)
    elif kind == 'map': d.polygon([(cx, cy + s * .3), (cx - s * .2, cy - s * .02), (cx + s * .2, cy - s * .02)], fill=col); d.ellipse([cx - s * .2, cy - s * .3, cx + s * .2, cy + s * .1], fill=col)
    elif kind == 'music': d.line([(cx + s * .12, cy - s * .28), (cx + s * .12, cy + s * .14)], fill=col, width=w); d.ellipse([cx - s * .16, cy + s * .04, cx + s * .14, cy + s * .26], fill=col)
    elif kind == 'mail': d.rectangle([cx - s * .3, cy - s * .2, cx + s * .3, cy + s * .2], outline=col, width=w); d.line([(cx - s * .3, cy - s * .2), (cx, cy + s * .04), (cx + s * .3, cy - s * .2)], fill=col, width=w)
    elif kind == 'cal': d.rectangle([cx - s * .26, cy - s * .22, cx + s * .26, cy + s * .26], outline=col, width=w); d.line([(cx - s * .26, cy - s * .08), (cx + s * .26, cy - s * .08)], fill=col, width=w)
    elif kind == 'clock': d.ellipse([cx - s * .28, cy - s * .28, cx + s * .28, cy + s * .28], outline=col, width=w); d.line([(cx, cy), (cx, cy - s * .18), (cx, cy), (cx + s * .14, cy)], fill=col, width=w)
    elif kind == 'note': d.rectangle([cx - s * .22, cy - s * .28, cx + s * .22, cy + s * .28], outline=col, width=w); [d.line([(cx - s * .12, cy + k * s * .12), (cx + s * .12, cy + k * s * .12)], fill=col, width=max(2, w // 2)) for k in (-1, 0, 1)]
    elif kind == 'cloud': d.ellipse([cx - s * .3, cy - s * .06, cx, cy + s * .2], fill=col); d.ellipse([cx - s * .14, cy - s * .2, cx + s * .18, cy + s * .14], fill=col); d.ellipse([cx, cy - s * .06, cx + s * .3, cy + s * .2], fill=col)
    elif kind == 'shop': d.rectangle([cx - s * .24, cy - s * .1, cx + s * .24, cy + s * .26], fill=col); d.arc([cx - s * .14, cy - s * .3, cx + s * .14, cy], 180, 360, fill=col, width=w)
    elif kind == 'fit': d.line([(cx - s * .3, cy), (cx - s * .12, cy), (cx - s * .04, cy - s * .2), (cx + s * .06, cy + s * .2), (cx + s * .14, cy), (cx + s * .3, cy)], fill=col, width=w)


def app_icon(col, kind, s=150):
    S = s * 2; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = lin(S, S, [(0, tuple(min(255, v + 30) for v in col)), (1, tuple(max(0, v - 20) for v in col))], ang=70)
    g = arr2img(a); g.putalpha(rrmask(S, S, int(S * 0.3))); im.alpha_composite(g)
    glyph(d, kind, S / 2, S / 2, S)
    return im.resize((s, s), Image.LANCZOS)


def wallpaper(w, h, seed=0):
    a = lin(w, h, [(0, (14, 24, 46)), (0.55, (8, 14, 28)), (1, (4, 6, 12))], ang=100)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for k, (amp, ph, br) in enumerate(((0.16, 0.0, 70), (0.12, 1.7, 45), (0.09, 3.1, 30))):
        yc = h * (0.42 + 0.1 * k) + np.sin(xx / w * math.pi * 1.6 + ph + seed) * h * amp
        band = np.exp(-((yy - yc) / (h * 0.035)) ** 2)
        a[..., 0] += band * br * 0.78; a[..., 1] += band * br * 0.84; a[..., 2] += band * br
    return arr2img(a)


def status(d, x0, x1, y=58, col=(235, 238, 242)):
    d.text((x0 + 60, y), '10:39', font=F('segoe_sb', 44), fill=col)
    for k in range(4): d.rectangle([x1 - 230 + k * 15, y + 30 - k * 7, x1 - 222 + k * 15, y + 38], fill=col)
    d.rounded_rectangle([x1 - 150, y + 8, x1 - 92, y + 38], 7, outline=col, width=3); d.rectangle([x1 - 145, y + 13, x1 - 110, y + 33], fill=col)


def inner_home():
    W_, H_ = INNER_W, INNER_H; im = wallpaper(W_, H_); d = ImageDraw.Draw(im); status(d, 0, W_)
    # clock + date (left third)
    d.text((140, 250), '10:39', font=F('segoe_l', 300), fill=WHITE)
    d.text((150, 590), 'Kamis, 4 Desember', font=F('segoe_sl', 72), fill=(200, 208, 220))
    # widgets (middle): weather + calendar glass cards
    def card(x, y, w, h):
        c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
        cd.rounded_rectangle([0, 0, w - 1, h - 1], 60, fill=(255, 255, 255, 30), outline=(255, 255, 255, 50), width=2); im.alpha_composite(c, (x, y))
    card(1080, 230, 780, 420); d.text((1140, 270), 'Seoul', font=F('segoe_sl', 56), fill=WHITE); d.text((1140, 340), '4°', font=F('segoe_l', 210), fill=WHITE)
    d.text((1480, 420), 'Cerah berawan', font=F('segoe_sl', 52), fill=(200, 208, 220))
    card(2040, 230, 760, 420); d.text((2100, 270), 'DESEMBER', font=F('segoe_sb', 46), fill=(240, 110, 100))
    for i in range(5):
        for j in range(7):
            n = i * 7 + j + 1
            if n <= 31: d.text((2110 + j * 96, 350 + i * 56), str(n), font=F('segoe', 40), fill=WHITE if n != 4 else (240, 110, 100))
    # app grid across all three panels
    cols = 12; gx0 = 150; gw = (W_ - 300) / (cols - 1)
    k = 0
    for row in range(2):
        for cc in range(cols):
            col, kind = ICONS[k % len(ICONS)]; k += 1
            ic = app_icon(col, kind, 170); im.alpha_composite(ic, (int(gx0 + cc * gw - 85), 1050 + row * 330))
    # dock
    d.rounded_rectangle([W_ / 2 - 900, H_ - 330, W_ / 2 + 900, H_ - 110], 110, fill=(255, 255, 255, 36))
    for i in range(7):
        col, kind = ICONS[i]; ic = app_icon(col, kind, 150); im.alpha_composite(ic, (int(W_ / 2 - 750 + i * 250 - 75), H_ - 295))
    return im


def inner_apps():
    """three apps side by side: maps | video | chat"""
    W_, H_ = INNER_W, INNER_H; im = fill((W_, H_), (8, 10, 14)); d = ImageDraw.Draw(im); status(d, 0, W_)
    pw = [TW - BZ, TW, TW - BZ]; xs = [0, pw[0], pw[0] + pw[1]]
    # maps (A)
    x0 = xs[0]; mp = Image.new('RGBA', (pw[0] - 40, H_ - 200), (232, 234, 228, 255)); md = ImageDraw.Draw(mp)
    rng = np.random.default_rng(3)
    for k in range(14):
        y = rng.integers(0, mp.size[1]); md.line([(0, y), (mp.size[0], y + rng.integers(-300, 300))], fill=(255, 255, 255), width=int(rng.integers(14, 34)))
    for k in range(10):
        x = rng.integers(0, mp.size[0]); md.line([(x, 0), (x + rng.integers(-200, 200), mp.size[1])], fill=(255, 255, 255), width=int(rng.integers(12, 28)))
    md.ellipse([200, 900, 700, 1300], fill=(170, 214, 160)); md.polygon([(0, 1500), (400, 1650), (900, 1600), (960, 2000), (0, 2000)], fill=(160, 200, 236))
    md.line([(120, 1700), (300, 1300), (520, 1180), (700, 700), (760, 380)], fill=(66, 133, 244), width=26, joint='curve')
    md.ellipse([720, 330, 800, 410], fill=(234, 67, 53)); md.ellipse([745, 355, 775, 385], fill=(255, 255, 255))
    mp.putalpha(rrmask(mp.size[0], mp.size[1], 50)); im.alpha_composite(mp, (x0 + 20, 170))
    d.rounded_rectangle([x0 + 60, 210, x0 + pw[0] - 60, 330], 60, fill=(255, 255, 255)); d.text((x0 + 120, 238), 'Cari tempat', font=F('segoe', 52), fill=(110, 116, 126))
    # video (M)
    x0 = xs[1]; v = Image.open(P_ROOT + '03_Aset/foto/frame_footage_mixkit/ombak.png').convert('RGBA')
    vw = pw[1] - 60; v = v.resize((vw, int(vw * 9 / 16)), Image.LANCZOS); v.putalpha(rrmask(v.size[0], v.size[1], 36)); im.alpha_composite(v, (x0 + 30, 260))
    d.ellipse([x0 + pw[1] / 2 - 70, 260 + v.size[1] / 2 - 70, x0 + pw[1] / 2 + 70, 260 + v.size[1] / 2 + 70], fill=(0, 0, 0, 120))
    d.polygon([(x0 + pw[1] / 2 - 22, 260 + v.size[1] / 2 - 36), (x0 + pw[1] / 2 + 34, 260 + v.size[1] / 2), (x0 + pw[1] / 2 - 22, 260 + v.size[1] / 2 + 36)], fill=(255, 255, 255))
    yb = 260 + v.size[1] + 40; d.rounded_rectangle([x0 + 30, yb, x0 + pw[1] - 30, yb + 10], 5, fill=(80, 80, 86)); d.rounded_rectangle([x0 + 30, yb, x0 + 30 + vw * 0.38, yb + 10], 5, fill=(235, 60, 60))
    d.text((x0 + 40, yb + 50), 'Ombak di pantai saat senja', font=F('segoe_sb', 60), fill=WHITE)
    d.text((x0 + 40, yb + 140), '1,2 jt x ditonton', font=F('segoe', 44), fill=(150, 156, 166))
    for k in range(3):
        y = yb + 280 + k * 380; t = Image.open(P_ROOT + '03_Aset/foto/frame_footage_mixkit/kota04.png').convert('RGBA').crop((0, 300 + k * 420, 1080, 300 + k * 420 + 610)).resize((440, 250))
        t.putalpha(rrmask(440, 250, 24)); im.alpha_composite(t, (x0 + 40, y))
        d.rounded_rectangle([x0 + 520, y + 20, x0 + pw[1] - 60, y + 70], 14, fill=(60, 62, 68)); d.rounded_rectangle([x0 + 520, y + 100, x0 + pw[1] - 200, y + 140], 12, fill=(40, 42, 48))
    # chat (C)
    x0 = xs[2]; d.rectangle([x0 + 10, 160, x0 + pw[2], 330], fill=(18, 22, 30)); d.ellipse([x0 + 50, 190, x0 + 160, 300], fill=(90, 150, 240))
    d.text((x0 + 190, 205), 'Grup Kantor', font=F('segoe_sb', 54), fill=WHITE)
    msgs = [(0, 'Rapat jam 2 ya', 560), (1, 'Siap, slide sudah', 600), (0, 'Kirim filenya di sini', 700), (1, 'Oke, lagi upload', 620), (0, 'Mantap', 330), (1, 'Sudah masuk?', 520)]
    y = 400
    for side, txt, w in msgs:
        if side == 0: d.rounded_rectangle([x0 + 50, y, x0 + 50 + w, y + 130], 50, fill=(40, 44, 54)); d.text((x0 + 95, y + 34), txt, font=F('segoe', 50), fill=WHITE)
        else: d.rounded_rectangle([x0 + pw[2] - 50 - w, y, x0 + pw[2] - 50, y + 130], 50, fill=(52, 120, 246)); d.text((x0 + pw[2] - 50 - w + 45, y + 34), txt, font=F('segoe', 50), fill=WHITE)
        y += 200
    d.rounded_rectangle([x0 + 40, H_ - 190, x0 + pw[2] - 40, H_ - 70], 60, fill=(30, 34, 42)); d.text((x0 + 100, H_ - 160), 'Ketik pesan', font=F('segoe', 48), fill=(120, 126, 136))
    # divider sheen at the hinges (apps meet at the creases)
    return im


def inner_warn():
    im = inner_home(); W_, H_ = im.size
    dk = fill((W_, H_), (0, 0, 0)); dk.putalpha(140); im = Image.alpha_composite(im, dk)
    w, h = 1500, 520; x0 = (W_ - w) // 2 + 260; y0 = 760     # centred over the middle panel area (A part is shifted)
    x0 = int(TW - BZ + (TW - w) / 2); c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
    cd.rounded_rectangle([0, 0, w - 1, h - 1], 70, fill=(28, 30, 36, 245), outline=CORAL + (255,), width=5)
    cd.ellipse([70, 80, 210, 220], outline=CORAL, width=10); cd.line([(140, 110), (140, 165)], fill=CORAL, width=12); cd.ellipse([132, 183, 148, 199], fill=CORAL)
    cd.text((250, 80), 'Urutan lipat salah', font=F('segoe_sb', 70), fill=WHITE)
    cd.text((250, 180), 'Lipat panel kiri dulu,', font=F('segoe', 56), fill=(200, 206, 216))
    cd.text((250, 255), 'baru panel kamera.', font=F('segoe', 56), fill=(200, 206, 216))
    cd.rounded_rectangle([w - 420, h - 150, w - 70, h - 60], 45, fill=CORAL); cd.text((w - 245, h - 105), 'OK', font=F('segoe_sb', 54), fill=WHITE, anchor='mm')
    im.alpha_composite(c, (x0, y0))
    return im


def inner_xray(k):
    """blueprint look: panel outlines + one battery cell per panel, filled k/4"""
    W_, H_ = INNER_W, INNER_H; im = fill((W_, H_), (6, 12, 24)); d = ImageDraw.Draw(im)
    for x in range(0, W_, 60): d.line([(x, 0), (x, H_)], fill=(16, 30, 54), width=1)
    for y in range(0, H_, 60): d.line([(0, y), (W_, y)], fill=(16, 30, 54), width=1)
    pw = [TW - BZ, TW, TW - BZ]; xs = [0, pw[0], pw[0] + pw[1]]
    for i in range(3):
        cx = xs[i] + pw[i] / 2; w, h = 560, 1300; y0 = 420
        d.rounded_rectangle([cx - w / 2, y0, cx + w / 2, y0 + h], 60, outline=GOLD, width=8)
        d.rounded_rectangle([cx - 90, y0 - 50, cx + 90, y0], 16, fill=GOLD)
        fh = (h - 60) * k / 4.0
        if fh > 0: d.rounded_rectangle([cx - w / 2 + 30, y0 + h - 30 - fh, cx + w / 2 - 30, y0 + h - 30], 36, fill=GOLD + (200,))
        d.text((cx, y0 + h + 110), 'SEL %d' % (i + 1), font=F('segoe_sl', 70), fill=(190, 198, 210), anchor='mm')
    return im


def inner_crack():
    """crack lines from the left hinge spreading over the screen (transparent PNG, inner screen size)"""
    W_, H_ = INNER_W, INNER_H; im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7); x0 = TW - BZ
    for k in range(9):
        x, y = x0 + rng.normal(0, 10), H_ * (0.2 + 0.07 * k); pts = [(x, y)]
        ang = rng.uniform(-0.9, 0.9) + (0 if k % 2 else math.pi)
        for j in range(14):
            ang += rng.normal(0, 0.35); L = rng.uniform(40, 110); x += math.cos(ang) * L; y += math.sin(ang) * L; pts.append((x, y))
        d.line(pts, fill=(255, 255, 255, 220), width=5, joint='curve'); d.line(pts, fill=(255, 255, 255, 60), width=14, joint='curve')
    d.line([(x0, 0), (x0, H_)], fill=(255, 255, 255, 120), width=6)
    return glow(im, 6, 1.2)


def split_inner(im, name):
    pw = [TW - BZ, TW, TW - BZ]; xs = [0, pw[0], pw[0] + pw[1]]
    for p, x, w in zip('AMC', xs, pw):
        part = im.crop((x, 0, x + w, INNER_H)).convert('RGBA')
        m = cmask(w, INNER_H, R - BZ, CORNERS[p]); part.putalpha(ImageChops.multiply(part.getchannel('A'), m))
        save(part, 'scr_in_%s_%s.png' % (name, p))


def cover(kind='home'):
    W_, H_ = CV_W, CV_H; im = wallpaper(W_, H_, seed=1.3); d = ImageDraw.Draw(im); status(d, 0, W_, y=60)
    if kind == 'home':
        d.text((W_ / 2, 470), '10:39', font=F('segoe_l', 300), fill=WHITE, anchor='mm')
        d.text((W_ / 2, 680), 'Kamis, 4 Desember', font=F('segoe_sl', 62), fill=(200, 208, 220), anchor='mm')
        for row in range(2):
            for cc in range(4):
                col, kind_ = ICONS[(row * 4 + cc) % len(ICONS)]; ic = app_icon(col, kind_, 150); im.alpha_composite(ic, (int(110 + cc * 200), 1380 + row * 260))
    im.putalpha(rrmask(W_, H_, CV_R))
    return im


if __name__ == '__main__':
    a = sys.argv[1:] or ['body', 'scr']
    if 'body' in a:
        for p in 'AMC':
            save(front(p), 'tf_front_%s.png' % p); save(glass(p), 'tf_glass_%s.png' % p); save(frame_tex(p), 'tf_frame_%s.png' % p)
        save(back_plain('A', seed=0).resize((TW, TH), Image.LANCZOS), 'tf_back_A.png')
        save(back_M(), 'tf_back_M.png'); save(cover_glass(), 'tf_cover_glass.png')
        save(back_C(False), 'tf_back_C.png'); save(back_C(True), 'tf_back_C_logo.png')
        save(cam_cap(), 'tf_cam_cap.png'); save(cam_rim(), 'tf_cam_rim.png')
        save(strip(60, 1900, TIT_L, [('btn', 0.32, 200), ('btn', 0.47, 130)]), 'tf_side_btn.png')
        save(strip(60, 1900, TIT_L, []), 'tf_side.png'); save(strip(60, 1900, (70, 72, 78), [('hinge', 0, 0)]), 'tf_side_hinge.png')
        save(strip(860, 60, TIT_L, [], horiz=True), 'tf_top.png'); save(strip(860, 60, TIT_L, [('usb', 0.5, 110)], horiz=True), 'tf_bottom_usb.png')
    if 'scr' in a:
        split_inner(inner_home(), 'home'); split_inner(inner_apps(), 'apps'); split_inner(inner_warn(), 'warn')
        for k in range(5): split_inner(inner_xray(k), 'xray%d' % k)
        split_inner(inner_crack(), 'crack')
        save(cover('home'), 'scr_cv_home.png')
        bl = fill((CV_W, CV_H), (0, 0, 0)); bl.putalpha(rrmask(CV_W, CV_H, CV_R)); save(bl, 'scr_cv_black.png')
    print('ok')
