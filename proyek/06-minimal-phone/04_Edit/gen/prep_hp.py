# prep_hp.py - procedural Minimal Phone textures (body 144 x 79 x 8.6 mm, 4.3" E Ink 3:4 screen, 35-key QWERTY).
# Design read from the reference photos in 03_Aset/referensi (reference only, not in the video): black body, earpiece
# slot, screen on top, "dot - logo - dot" row, 4-row keyboard; back: camera + flash top-left, 5-dot logo in the middle.
# *_anon = no 5-dot logo anywhere (identity hidden until "Namanya Minimal Phone").
# Outputs (04_Edit/tex): mp_front[_anon].png 1000x1823, mp_back[_anon].png, mp_frame.png, mp_side_l/r.png 110x1620,
# mp_top.png / mp_bottom.png 780x110, screens scr_*.png 829x1106 (screen box x 86..915, y 118..1224 on the front).
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *

TW, TH = 1000, 1823
R = 101                                  # 8 mm corner
SCR = (86, 118, 915, 1224)               # e-ink panel box on the front texture
SW, SH = SCR[2] - SCR[0], SCR[3] - SCR[1]
BODY = (30, 30, 33); BODY_W = (226, 224, 218)
INK = (22, 22, 22); EPAPER = (214, 212, 204)
S2 = 2                                    # draw at 2x


def body_base(col, noise=6, seed=1):
    rng = np.random.default_rng(seed)
    a = lin(TW * S2, TH * S2, [(0, tuple(min(255, v + 10) for v in col)), (0.5, col), (1, tuple(max(0, v - 8) for v in col))], ang=70)
    a[..., :3] += rng.normal(0, noise, a.shape[:2])[..., None]
    im = arr2img(a)
    m = rrmask(TW * S2, TH * S2, R * S2)
    # bevel: light inner rim on the top-left, darker bottom-right
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(9)))
    hl = fill(im.size, (255, 255, 255)); hl.putalpha(edge.point(lambda v: int(v * 0.35)))
    im = Image.alpha_composite(im, hl)
    im.putalpha(m)
    return im


def five_dots(d, cx, cy, r, gap, col):
    for dx, dy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
        x, y = cx + dx * gap, cy + dy * gap
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def key(d, box, label, sub=None, col=(36, 36, 39), txt=(235, 235, 230), fsize=34, f='swiss_b'):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0 + 6, x1, y1 + 6], 18, fill=(8, 8, 9))              # shadow
    d.rounded_rectangle(box, 18, fill=col)
    d.rounded_rectangle([x0 + 4, y0 + 3, x1 - 4, y0 + (y1 - y0) * 0.45], 14, fill=tuple(min(255, v + 12) for v in col))
    fo = F(f, fsize)
    tw = d.textlength(label, font=fo)
    d.text(((x0 + x1) / 2 - tw / 2, (y0 + y1) / 2 - fsize * 0.55), label, font=fo, fill=txt)
    if sub:
        fs = F('swiss_b', int(fsize * 0.52))
        d.text((x0 + 12, y0 + 6), sub, font=fs, fill=(150, 150, 150))


def front(anon=False, white=False):
    im = body_base(BODY_W if white else BODY)
    d = ImageDraw.Draw(im)
    s = S2
    # glass + panel
    d.rounded_rectangle([(SCR[0] - 14) * s, (SCR[1] - 14) * s, (SCR[2] + 14) * s, (SCR[3] + 14) * s], 18 * s, fill=(12, 12, 13))
    d.rectangle([SCR[0] * s, SCR[1] * s, SCR[2] * s, SCR[3] * s], fill=EPAPER)
    # earpiece + front camera
    d.rounded_rectangle([420 * s, 52 * s, 580 * s, 62 * s], 5 * s, fill=(10, 10, 10))
    d.ellipse([(330 - 13) * s, (57 - 13) * s, (330 + 13) * s, (57 + 13) * s], fill=(8, 8, 12))
    d.ellipse([(330 - 6) * s, (57 - 6) * s, (330 + 6) * s, (57 + 6) * s], fill=(30, 34, 60))
    # nav row
    gc = (90, 90, 92) if not white else (120, 120, 118)
    for x in (300, 700):
        d.ellipse([(x - 9) * s, (1290 - 9) * s, (x + 9) * s, (1290 + 9) * s], fill=gc)
    if not anon: five_dots(d, 500 * s, 1290 * s, 7 * s, 15 * s, gc)
    else: d.ellipse([(500 - 9) * s, (1290 - 9) * s, (500 + 9) * s, (1290 + 9) * s], fill=gc)
    # keyboard 10+10+10+5 = 35 keys
    kc = (40, 40, 43) if not white else (240, 238, 232); tc = (236, 236, 232) if not white else (40, 40, 40)
    rows = [list('QWERTYUIOP'), list('ASDFGHJKL') + ['⌫'], ['ALT'] + list('ZXCVBNM') + ['$', '⏎']]
    subs = [list('1234567890'), ['@', '#', '&', '*', '-', '+', '=', '(', ')', ''], ['', '', '', '', '', '', '', '', '', '']]
    x0, kw, gap = 52, 89.6, 10
    for r, row in enumerate(rows):
        y = 1352 + r * 100
        for i, lab in enumerate(row):
            bx = x0 + i * kw
            key(d, [bx * s, y * s, (bx + kw - gap) * s, (y + 82) * s], lab, subs[r][i] if subs[r][i] else None, kc, tc,
                fsize=(26 if len(lab) > 1 else 36) * s if lab not in ('⌫', '⏎') else 30 * s, f='swiss_b' if lab not in ('⌫', '⏎') else 'segsym')
    y = 1652
    bottom = [('●', 1), ('⇧', 1), ('', 5.0), ('SYM', 1.5), ('⇧', 1.5)]
    bx = x0
    for lab, wk in bottom:
        w = kw * wk
        key(d, [bx * s, y * s, (bx + w - gap) * s, (y + 82) * s], lab, None, kc, tc, fsize=(26 if len(lab) > 1 else 34) * s,
            f='segsym' if lab in ('⇧', '●') else 'swiss_b')
        bx += w
    return im.resize((TW, TH), Image.LANCZOS)


def back(anon=False, white=False):
    im = body_base(BODY_W if white else BODY, noise=7, seed=3)
    d = ImageDraw.Draw(im); s = S2
    # camera: ring + lens + flash, top-left
    cx, cy = 190, 180
    d.ellipse([(cx - 82) * s, (cy - 82) * s, (cx + 82) * s, (cy + 82) * s], fill=(70, 70, 72))
    d.ellipse([(cx - 74) * s, (cy - 74) * s, (cx + 74) * s, (cy + 74) * s], fill=(14, 14, 16))
    lens = radial_arr(96 * s, 96 * s, [(0, (40, 46, 80)), (0.35, (18, 20, 34)), (0.8, (8, 8, 10)), (1, (30, 30, 34))])
    L = arr2img(lens); L.putalpha(ImageChops.multiply(L.getchannel('A'), Image.new('L', L.size, 255)))
    mk = Image.new('L', L.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, L.size[0] - 1, L.size[1] - 1], fill=255)
    im.paste(L, ((cx - 48) * s, (cy - 48) * s), mk)
    d.ellipse([(cx - 22) * s, (cy - 30) * s, (cx - 6) * s, (cy - 14) * s], fill=(200, 210, 255))       # glint
    fx, fy = 318, 150
    d.ellipse([(fx - 26) * s, (fy - 26) * s, (fx + 26) * s, (fy + 26) * s], fill=(60, 60, 62))
    d.ellipse([(fx - 19) * s, (fy - 19) * s, (fx + 19) * s, (fy + 19) * s], fill=(236, 226, 196))
    if not anon:
        five_dots(d, 500 * s, 900 * s, 16 * s, 34 * s, (96, 96, 98) if not white else (150, 148, 142))
    return im.resize((TW, TH), Image.LANCZOS)


def frame_tex(white=False):
    col = (44, 44, 47) if not white else (200, 198, 192)
    im = fill((TW, TH), col); im.putalpha(rrmask(TW, TH, R)); return im


def strip(w, h, col, items, horiz=False):
    """metal edge strip; items = [(kind, pos_frac, size_px)] kind: 'btn' raised pill, 'hole', 'usb', 'grill', 'jack'"""
    a = lin(w, h, [(0, tuple(max(0, v - 14) for v in col)), (0.45, tuple(min(255, v + 26) for v in col)), (1, tuple(max(0, v - 18) for v in col))],
            ang=0 if not horiz else 90)
    im = arr2img(a); d = ImageDraw.Draw(im)
    L = h if not horiz else w
    for kind, pf, sz in items:
        c = pf * L
        if not horiz:
            x0, x1, y0, y1 = w * 0.18, w * 0.82, c - sz / 2, c + sz / 2
        else:
            x0, x1, y0, y1 = c - sz / 2, c + sz / 2, h * 0.22, h * 0.78
        if kind == 'btn':
            d.rounded_rectangle([x0, y0, x1, y1], 18, fill=tuple(min(255, v + 30) for v in col))
            d.rounded_rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], 14, fill=tuple(min(255, v + 12) for v in col))
        elif kind == 'fp':      # power key with fingerprint ring
            d.rounded_rectangle([x0, y0, x1, y1], 22, fill=(60, 60, 64))
            d.rounded_rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], 18, outline=(150, 150, 155), width=4)
        elif kind == 'usb':
            d.rounded_rectangle([x0, y0 + 8, x1, y1 - 8], 20, fill=(10, 10, 10))
        elif kind == 'jack':
            r = sz / 2; cx_, cy_ = (c, h / 2) if horiz else (w / 2, c)
            d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=(8, 8, 8)); d.ellipse([cx_ - r + 6, cy_ - r + 6, cx_ + r - 6, cy_ + r - 6], outline=(70, 70, 70), width=3)
        elif kind == 'grill':
            for k in range(6):
                cx_ = c - sz / 2 + k * sz / 5.0
                d.ellipse([cx_ - 7, h / 2 - 7, cx_ + 7, h / 2 + 7], fill=(10, 10, 10))
        elif kind == 'hole':
            cx_ = c; d.ellipse([cx_ - 6, h / 2 - 6, cx_ + 6, h / 2 + 6], fill=(10, 10, 10))
    return im


def screens():
    """E Ink screen contents, 829 x 1106 (light grey paper, black ink)"""
    from scr_mp import make_all
    make_all(SW, SH)


if __name__ == '__main__':
    import sys
    save(front(), 'mp_front.png'); save(front(True), 'mp_front_anon.png')
    save(back(), 'mp_back.png'); save(back(True), 'mp_back_anon.png')
    save(front(white=True), 'mp_front_white.png'); save(back(white=True), 'mp_back_white.png')
    save(frame_tex(), 'mp_frame.png'); save(frame_tex(True), 'mp_frame_white.png')
    C = (46, 46, 50)
    save(strip(110, 1620, C, [('fp', 0.40, 150)]), 'mp_side_r.png')
    save(strip(110, 1620, C, [('btn', 0.30, 120)]), 'mp_side_l.png')
    save(strip(780, 110, C, [('jack', 0.30, 44), ('hole', 0.62, 0)], horiz=True), 'mp_top.png')
    save(strip(780, 110, C, [('grill', 0.25, 90), ('usb', 0.5, 110), ('grill', 0.75, 90)], horiz=True), 'mp_bottom.png')
    print('ok')
