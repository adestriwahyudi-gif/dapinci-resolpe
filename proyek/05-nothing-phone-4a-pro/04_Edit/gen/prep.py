# prep.py - every 2D texture for Video 2 "Nothing Phone (4a) Pro" in the "Glyph Dot Matrix" style (black, dot grid,
# dot-matrix type, white + one red accent). python prep.py [section ...]  sections: base caps s01 ... s17 (none = all).
# Phone/matrix/screen textures come from prep_hp.py. Photos: frames of Mixkit footage in 03_Aset/foto/frame_footage_mixkit.
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
from tx import *
import tx

BLK = (10, 10, 11); WHITE = (242, 242, 238); GREY = (140, 140, 140); DGREY = (52, 52, 56); RED = (215, 25, 33)
FOTO = P_ROOT + '03_Aset/foto/frame_footage_mixkit/'
tx.DOT5x7.update({'±': ['00100', '00100', '11111', '00100', '00100', '00000', '11111'],
                  '✓': ['00000', '00001', '00010', '10100', '01000', '00000', '00000'],
                  '#': ['01010', '11111', '01010', '01010', '11111', '01010', '00000'],
                  'Α': ['00000', '00000', '01110', '00001', '01111', '10001', '01111']})   # write 'α' for a lower-case a


def A(c, a=255): return tuple(c) + (a,)


def lab(s, size=40, color=GREY, var='SemiLight', tracking=4, upper=True):
    """small Bahnschrift label (DIN-like), tight image"""
    s = s.upper() if upper else s
    f = F('bahn', size, var); w = int(text_size(s, f, tracking)) + 8; asc, desc = f.getmetrics()
    im = Image.new('RGBA', (w, asc + desc + 8), (0, 0, 0, 0)); draw_text(ImageDraw.Draw(im), (4, 4), s, f, A(color), tracking)
    return im


def dline(s, dot, color=WHITE, hi=RED):
    """one line of dot text with *highlight* words"""
    gap = max(2, int(round(dot * 0.38))); cell = dot + gap
    parts = []
    hl = False
    for w in s.split():
        st = w.startswith('*'); en = w.endswith('*'); word = w.strip('*')
        on_ = hl or st
        parts.append(dot_text(word, dot=dot, gap=gap, color=hi if on_ else color))
        if st and not en: hl = True
        if en: hl = False
    sp = 3 * cell
    W_ = sum(p.size[0] for p in parts) + sp * (len(parts) - 1); H_ = max(p.size[1] for p in parts)
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); x = 0
    for p in parts: im.alpha_composite(p, (x, 0)); x += p.size[0] + sp
    return im


def dtext(s, dot=14, color=WHITE, hi=RED, align='left', lh=1.25):
    lines = [dline(x, dot, color, hi) for x in s.split('|')]
    W_ = max(l.size[0] for l in lines); Lh = int(lines[0].size[1] * lh)
    im = Image.new('RGBA', (W_, Lh * (len(lines) - 1) + lines[-1].size[1]), (0, 0, 0, 0))
    for i, l in enumerate(lines):
        x = {'left': 0, 'center': (W_ - l.size[0]) // 2, 'right': W_ - l.size[0]}[align]; im.alpha_composite(l, (x, i * Lh))
    return im


def dfit(s, maxw=960, dmax=16, dmin=6, **kw):
    for dot in range(dmax, dmin - 1, -1):
        im = dtext(s, dot, **kw)
        if im.size[0] <= maxw: return im
    return im


def chip(text, color=WHITE, bgc=None, border=None, size=40, var='Bold', padx=30, pady=16, r=None, dot=None, icon=None):
    """rounded chip: Bahnschrift (or dot text when dot=n) on a fill and/or outline"""
    t = dtext(text, dot, color=color) if dot else lab(text, size, color, var, tracking=3)
    iw = icon.size[0] + 18 if icon else 0
    w, h = t.size[0] + 2 * padx + iw, t.size[1] + 2 * pady
    im = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr = r if r is not None else h // 2
    if border and not bgc: bgc = (22, 22, 24)
    if bgc or border:
        d.rounded_rectangle([4, 4, w + 3, h + 3], rr, fill=A(bgc) if bgc else None, outline=A(border) if border else None, width=4 if border else 0)
    if icon: im.alpha_composite(icon, (4 + padx, 4 + (h - icon.size[1]) // 2))
    im.alpha_composite(t, (4 + padx + iw, 4 + pady))
    return im


def canvas(w, h): return Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))


def dot_grid(w, h, pitch, r, color=WHITE, bg=None, alpha=255):
    im = Image.new('RGBA', (w, h), A(bg) if bg else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(pitch // 2, h, pitch):
        for x in range(pitch // 2, w, pitch):
            d.ellipse([x - r, y - r, x + r, y + r], fill=A(color, alpha))
    return im


def icon(kind, sz=120, col=WHITE, w=None):
    """simple line icons on a square canvas"""
    S = 4; im = canvas(sz * S, sz * S); d = ImageDraw.Draw(im); w = (w or max(6, sz // 14)) * S; c = A(col); s = sz * S
    if kind == 'clock':
        d.ellipse([w, w, s - w, s - w], outline=c, width=w); d.line([s / 2, s / 2, s / 2, s * 0.22], fill=c, width=w); d.line([s / 2, s / 2, s * 0.7, s / 2], fill=c, width=w)
    elif kind == 'bat':
        d.rounded_rectangle([s * 0.12, s * 0.3, s * 0.8, s * 0.7], s * 0.06, outline=c, width=w); d.rectangle([s * 0.82, s * 0.42, s * 0.9, s * 0.58], fill=c)
        d.rectangle([s * 0.2, s * 0.38, s * 0.55, s * 0.62], fill=c)
    elif kind == 'timer':
        d.ellipse([w, s * 0.12, s - w, s - w], outline=c, width=w); d.line([s / 2, s * 0.56, s / 2, s * 0.32], fill=c, width=w); d.line([s * 0.38, w, s * 0.62, w], fill=c, width=w)
    elif kind == 'moon':
        d.ellipse([w, w, s - w, s - w], fill=c); d.ellipse([s * 0.3, -s * 0.05, s * 1.05, s * 0.75], fill=(0, 0, 0, 0))
    elif kind == 'bell':
        d.pieslice([s * 0.18, s * 0.12, s * 0.82, s * 0.86], 180, 360, fill=None, outline=c, width=w)
        d.line([s * 0.18, s * 0.49, s * 0.18, s * 0.7], fill=c, width=w); d.line([s * 0.82, s * 0.49, s * 0.82, s * 0.7], fill=c, width=w)
        d.line([s * 0.1, s * 0.72, s * 0.9, s * 0.72], fill=c, width=w); d.ellipse([s * 0.42, s * 0.76, s * 0.58, s * 0.92], fill=c)
    elif kind == 'cross':
        d.line([s * 0.12, s * 0.12, s * 0.88, s * 0.88], fill=c, width=int(w * 1.4)); d.line([s * 0.88, s * 0.12, s * 0.12, s * 0.88], fill=c, width=int(w * 1.4))
    elif kind == 'slash':
        d.line([s * 0.1, s * 0.1, s * 0.9, s * 0.9], fill=c, width=int(w * 1.3))
    elif kind == 'heart':
        d.polygon([(s * 0.1, s * 0.4), (s * 0.5, s * 0.9), (s * 0.9, s * 0.4)], fill=c)
        d.ellipse([s * 0.06, s * 0.14, s * 0.52, s * 0.6], fill=c); d.ellipse([s * 0.48, s * 0.14, s * 0.94, s * 0.6], fill=c)
    elif kind == 'sun':
        d.ellipse([s * 0.3, s * 0.3, s * 0.7, s * 0.7], outline=c, width=w)
        for k in range(8):
            a = k * math.pi / 4; d.line([s / 2 + math.cos(a) * s * 0.32, s / 2 + math.sin(a) * s * 0.32, s / 2 + math.cos(a) * s * 0.46, s / 2 + math.sin(a) * s * 0.46], fill=c, width=w)
    elif kind == 'plug':
        d.rounded_rectangle([s * 0.25, s * 0.3, s * 0.75, s * 0.62], s * 0.08, outline=c, width=w)
        d.line([s * 0.38, s * 0.3, s * 0.38, s * 0.1], fill=c, width=w); d.line([s * 0.62, s * 0.3, s * 0.62, s * 0.1], fill=c, width=w)
        d.line([s * 0.5, s * 0.62, s * 0.5, s * 0.92], fill=c, width=w)
    elif kind == 'bolt':
        d.polygon([(s * 0.58, s * 0.05), (s * 0.2, s * 0.55), (s * 0.47, s * 0.55), (s * 0.4, s * 0.95), (s * 0.8, s * 0.42), (s * 0.53, s * 0.42)], fill=c)
    elif kind == 'drop':
        d.polygon([(s * 0.5, s * 0.06), (s * 0.22, s * 0.56), (s * 0.78, s * 0.56)], fill=c); d.ellipse([s * 0.2, s * 0.36, s * 0.8, s * 0.94], fill=c)
    elif kind == 'swim':
        d.ellipse([s * 0.62, s * 0.18, s * 0.82, s * 0.38], fill=c)
        d.line([s * 0.12, s * 0.58, s * 0.4, s * 0.44, s * 0.6, s * 0.52, s * 0.86, s * 0.42], fill=c, width=w, joint='curve')
        for yy in (0.72, 0.86):
            pts = [(s * (0.08 + 0.12 * k), s * (yy + (0.035 if k % 2 else -0.035))) for k in range(8)]
            d.line(pts, fill=c, width=int(w * 0.8), joint='curve')
    elif kind == 'check':
        d.line([s * 0.14, s * 0.52, s * 0.4, s * 0.78, s * 0.88, s * 0.24], fill=c, width=int(w * 1.4), joint='curve')
    elif kind == 'quote':
        for x0 in (0.12, 0.54):
            d.ellipse([s * x0, s * 0.3, s * (x0 + 0.32), s * 0.62], fill=c); d.polygon([(s * x0, s * 0.48), (s * (x0 + 0.1), s * 0.9), (s * (x0 + 0.3), s * 0.5)], fill=c)
    elif kind == 'thermo':
        d.rounded_rectangle([s * 0.38, s * 0.06, s * 0.62, s * 0.7], s * 0.12, outline=c, width=w); d.ellipse([s * 0.28, s * 0.62, s * 0.72, s * 0.96], outline=c, width=w)
    elif kind == 'msg':
        d.rounded_rectangle([s * 0.08, s * 0.16, s * 0.92, s * 0.72], s * 0.14, outline=c, width=w); d.polygon([(s * 0.28, s * 0.7), (s * 0.24, s * 0.92), (s * 0.5, s * 0.72)], fill=c)
    return im.resize((sz, sz), Image.LANCZOS)


# ======================================================================================= base
HUD = {1: 'ZOOM', 2: 'GLYPH', 3: 'GLYPH', 4: 'GLYPH', 5: 'SENYAP', 6: 'BODI', 7: 'LAYAR', 8: 'PERFORMA', 9: 'KAMERA', 10: 'KAMERA',
       11: 'BATERAI', 12: 'KEKURANGAN', 13: 'KEKURANGAN', 14: 'HARGA', 15: 'NAMA', 16: 'STATUS', 17: 'SELANJUTNYA'}


def base():
    W_, H_ = 1080, 1920
    a = np.zeros((H_, W_, 4), np.float32); a[..., :3] = BLK; a[..., 3] = 255
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    r = np.hypot((xx - 540) / 600, (yy - 860) / 1050)
    a[..., :3] += (np.clip(1 - r, 0, 1) ** 1.6 * 14)[..., None]
    im = arr2img(a)
    g = dot_grid(W_, H_, 36, 2, color=(255, 255, 255), alpha=26); im.alpha_composite(g)
    im.save(T + 'bg.png')
    # dot screens for live text / photos (white dots on black, opaque)
    for p, rr in ((12, 4.6), (20, 8.0), (30, 12.5)):
        S = 2; g = Image.new('RGB', (W_ * S, H_ * S), (0, 0, 0)); d = ImageDraw.Draw(g)
        for y in np.arange(p * S / 2.0, H_ * S, p * S):
            for x in np.arange(p * S / 2.0, W_ * S, p * S):
                d.ellipse([x - rr * S, y - rr * S, x + rr * S, y + rr * S], fill=(255, 255, 255))
        g.resize((W_, H_), Image.LANCZOS).save(T + 'dg%d.png' % p)
    # scrim: darkens the top (counters) and bottom (captions) of the 3D render only
    sc = np.zeros((H_, W_, 4), np.float32)
    col = np.interp(np.arange(H_), [0, 300, 520, 1380, 1620, 1920], [215, 190, 0, 0, 190, 215])
    sc[..., 3] = col[:, None]; arr2img(sc).save(T + 'scrim.png')
    # LED flash frame for hard cuts
    dot_grid(W_, H_, 36, 7, color=WHITE, alpha=150).save(T + 'flash_dots.png')
    # red edge tone for the weaknesses part
    v = np.zeros((H_, W_, 4), np.float32); v[..., :3] = RED
    e = np.clip((np.hypot((xx - 540) / 540, (yy - 960) / 960) - 0.72) / 0.5, 0, 1)
    v[..., 3] = e * 120; arr2img(v).save(T + 'red_vig.png')
    # dot wipe frames: red dots growing from the top-left corner until the frame is solid red
    p = 60
    for k in range(8):
        im = canvas(W_, H_); d = ImageDraw.Draw(im)
        for y in range(p // 2, H_ + p, p):
            for x in range(p // 2, W_ + p, p):
                t = np.clip((k + 1) / 8.0 * 1.7 - (x / W_ + y / H_) / 2.0 * 0.7, 0, 1)
                rr = t * p * 0.75
                if rr > 0.5: d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=A(RED))
        im.save(T + 'dw_%02d.png' % k)
    # HUD per scene
    for n, label in HUD.items():
        im = canvas(W_, 220); d = ImageDraw.Draw(im)
        t = dot_text('%02d/17' % n, dot=7, gap=3, color=WHITE); im.alpha_composite(t, (60, 96))
        L = lab(label, 34, WHITE, 'Bold', tracking=5)
        col = RED
        im.alpha_composite(L, (1020 - L.size[0], 92)); d.rectangle([1020 - L.size[0] - 34, 106, 1020 - L.size[0] - 14, 126], fill=A(col))
        d.line([(60, 170), (1020, 170)], fill=A(WHITE, 70), width=2)
        for k in range(25): d.line([(60 + k * 40, 170), (60 + k * 40, 178 if k % 5 else 186)], fill=A(WHITE, 90), width=2)
        im.save(T + 'hud_%02d.png' % n)
    # generic pieces
    im = canvas(1000, 8); ImageDraw.Draw(im).rectangle([0, 1, 1000, 6], fill=A(WHITE)); im.save(T + 'line_w.png')
    im = canvas(1000, 8); ImageDraw.Draw(im).rectangle([0, 1, 1000, 6], fill=A(RED)); im.save(T + 'line_r.png')
    for nm, col in (('ring_w.png', WHITE), ('ring_r.png', RED)):
        im = canvas(600, 600); ImageDraw.Draw(im).ellipse([10, 10, 590, 590], outline=A(col), width=10); im.save(T + nm)
    # 24-dot ring progress frames (k*2 dots lit), used for hours / charge / timer
    for k in range(13):
        im = canvas(560, 560); d = ImageDraw.Draw(im)
        for j in range(24):
            a = -math.pi / 2 + j * 2 * math.pi / 24; x, y = 280 + 236 * math.cos(a), 280 + 236 * math.sin(a)
            col = A(WHITE) if j < 2 * k else A(DGREY)
            d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=col)
        im = glow(im, 8, 1.1) if k else im
        im.save(T + 'ring24_%02d.png' % k)


# ======================================================================================= captions
CAPS = {1: [('katanya bisa', 'ZOOM *140X*'), ('tapi kata', '*REVIEWER*')],
        2: [('di punggungnya ada', '*137* LAMPU LED'), ('bisa nampilin', 'GAMBAR DAN *ANGKA*')],
        4: [('bisa', '*DIATUR SENDIRI*'), ('tiap ada pesan dari', '*PACAR*')],
        5: [('langsung', 'MODE *SENYAP*'), ('notifikasi cukup lewat', '*LAMPU*')],
        6: [('bodinya', '*ALUMINIUM UTUH*')],
        7: [('prosesor', '*SNAPDRAGON*|*7 GEN 4*')],
        8: [('dites berat', '*TERUS-TERUSAN*'), ('bodinya cuma', '*HANGAT*')],
        9: [('kamera periskop', '*50MP*'), ('zoom optik', '*3,5X*'), ('bisa ditarik sampai', '*140X*')],
        10: [('zoom 3,5x', '*LEBIH DETAIL*')],
        11: [('tes Engadget', 'TAHAN *24 JAM*'), ('dicas penuh', '*± 1 JAM*')],
        12: [('klaim', '*5.000 NITS*'), ('diukur cuma', '*± 1.600 NITS*')],
        13: [('tahan air cuma', '*IP65*'), ('bukan buat', '*BERENANG*')],
        14: [('mulai', '*$499*'), ('versi India', '*± RP7,4 JUTA*')],
        16: [('tapi', '*BELUM* DIJUAL|RESMI')]}


def caps():
    for n, lst in CAPS.items():
        for j, (small, big) in enumerate(lst, 1):
            s = lab(small, 40, (170, 170, 170), 'SemiLight', tracking=5)
            b = dfit(big, 900, dmax=15)
            im = canvas(max(s.size[0], b.size[0]) + 8, s.size[1] + 14 + b.size[1] + 8)
            d = ImageDraw.Draw(im); d.rectangle([0, 10, 8, s.size[1] - 4], fill=A(RED))
            im.alpha_composite(s, (18, 0)); im.alpha_composite(b, (4, s.size[1] + 14))
            pl = canvas(im.size[0] + 48, im.size[1] + 44)
            ImageDraw.Draw(pl).rounded_rectangle([0, 0, pl.size[0] - 1, pl.size[1] - 1], 28, fill=(8, 8, 9, 190))
            pl.alpha_composite(im, (24, 22)); pl.save(T + 'a%02d_cap%d.png' % (n, j))


# ======================================================================================= photos
def crop_zoom(src, cx, cy, z, w=810, h=1080, mode='soft', seed=0):
    """3:4 crop of a 1080-wide frame centred on (cx, cy) at zoom z, scaled to w x h; high zoom = digital mush"""
    im = Image.open(src).convert('RGB'); W0, H0 = im.size
    cw = W0 / float(z); ch = cw * h / float(w)
    x0 = min(max(cx - cw / 2, 0), W0 - cw); y0 = min(max(cy - ch / 2, 0), H0 - ch)
    c = im.crop((int(x0), int(y0), int(x0 + max(cw, 2)), int(y0 + max(ch, 2))))
    if mode == 'mush':
        c = c.resize((max(3, int(cw)), max(4, int(ch))), Image.BILINEAR)
        out = c.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
        rng = np.random.default_rng(seed); a = np.asarray(out, np.float32)
        a += rng.normal(0, 9, a.shape[:2])[..., None]; out = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        blk = out.resize((w // 18, h // 18), Image.BILINEAR).resize((w, h), Image.NEAREST)
        out = Image.blend(out, blk, 0.55)
    elif mode == 'blur':
        out = c.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3.2))
        a = np.asarray(out, np.float32); a = (a - 128) * 0.9 + 128; out = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    else:
        out = c.resize((w, h), Image.LANCZOS)
        if mode == 'sharp': out = out.filter(ImageFilter.UnsharpMask(3, 160, 2))
    return out.convert('RGBA')


TGT = (736, 600)      # distant tower in kota04
TGT2 = (470, 560)     # upper facade of the glass tower (scene 9 zoom)


def vf_frame(w=810, h=1080, label=None, col=WHITE):
    """viewfinder: thin rounded frame + corner brackets (+ top label)"""
    im = canvas(w + 40, h + 40); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, w + 19, h + 19], 36, outline=A(col, 120), width=3)
    L = 70
    for (x, y, sx, sy) in ((20, 20, 1, 1), (w + 19, 20, -1, 1), (20, h + 19, 1, -1), (w + 19, h + 19, -1, -1)):
        d.line([(x, y + sy * 36), (x, y + sy * L)], fill=A(col), width=7); d.line([(x + sx * 36, y), (x + sx * L, y)], fill=A(col), width=7)
    d.line([(w / 2 + 20 - 30, h / 2 + 20), (w / 2 + 20 + 30, h / 2 + 20)], fill=A(col, 160), width=3)
    d.line([(w / 2 + 20, h / 2 + 20 - 30), (w / 2 + 20, h / 2 + 20 + 30)], fill=A(col, 160), width=3)
    return im


def rmask_img(im, r=36):
    im = im.convert('RGBA'); im.putalpha(rrmask(im.size[0], im.size[1], r)); return im


# ======================================================================================= scenes
def s01():
    for z, mode in ((1, 'soft'), (3.5, 'soft'), (12, 'blur'), (40, 'mush'), (140, 'mush')):
        cx, cy = (718, 556) if z == 140 else TGT      # 140x lands on the roof light: a smeared red/blue blob, not flat grey
        rmask_img(crop_zoom(FOTO + 'kota04.png', cx, cy, z, mode=mode, seed=int(z))).save(T + 's01_z%s.png' % str(z).replace('.', ''))
    vf_frame().save(T + 'vf_frame.png')
    # zoom scale bar
    im = canvas(1060, 150); d = ImageDraw.Draw(im)
    d.line([(60, 60), (940, 60)], fill=A(WHITE, 120), width=3)
    for k in range(45): d.line([(60 + k * 20, 60), (60 + k * 20, 70 if k % 5 else 80)], fill=A(WHITE, 140), width=2)
    for lbl, x in (('1X', 60), ('3,5X', 260), ('10X', 460), ('70X', 700), ('140X', 940)):
        t = dot_text(lbl, dot=6, gap=2, color=WHITE if lbl != '140X' else RED); im.alpha_composite(t, (int(x - t.size[0] / 2), 92))
    im.save(T + 's01_scale.png')
    im = canvas(40, 60); ImageDraw.Draw(im).polygon([(0, 0), (40, 0), (20, 34)], fill=A(RED)); im.save(T + 's01_mark.png')
    st = dfit('HAMPIR NGGAK|KEPAKAI', 760, dmax=14, color=WHITE, align='center')
    im = canvas(st.size[0] + 120, st.size[1] + 110); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, im.size[0] - 7, im.size[1] - 7], 26, fill=A(RED)); im.alpha_composite(st, (60, 55))
    im.rotate(-6, expand=True, resample=Image.BICUBIC).save(T + 's01_stamp.png')
    chip('KATA REVIEWER', WHITE, bgc=(30, 30, 32), border=(90, 90, 94), size=40, icon=icon('quote', 44, RED)).save(T + 's01_rev.png')
    chip('140X', WHITE, bgc=RED, dot=7, r=14).save(T + 's01_140.png')


def s02():
    t = dtext('*137*|LED MINI', dot=12)
    im = canvas(t.size[0] + 20, t.size[1] + 70); im.alpha_composite(t, (10, 0))
    im.alpha_composite(lab('lampu di punggung', 34, GREY, 'SemiLight'), (10, t.size[1] + 18)); im.save(T + 's02_lbl.png')
    chip('GAMBAR', WHITE, border=WHITE, size=38).save(T + 's02_c1.png')
    chip('ANGKA', WHITE, border=RED, size=38).save(T + 's02_c2.png')
    im = canvas(26, 26); ImageDraw.Draw(im).ellipse([2, 2, 24, 24], fill=A(RED)); im.save(T + 'dot_r.png')
    im = canvas(26, 26); ImageDraw.Draw(im).ellipse([2, 2, 24, 24], fill=A(WHITE)); im.save(T + 'dot_w.png')


def s03():
    items = [('JAM', 'clock'), ('BATERAI', 'bat'), ('TIMER', 'timer'), ('FASE BULAN', 'moon')]
    for k, (t, ic) in enumerate(items):
        for st in ('off', 'on'):
            col = WHITE if st == 'on' else (90, 90, 94)
            tt = dot_text(t, dot=7, gap=3, color=col); cw = 150 + tt.size[0]
            im = canvas(cw, 130); d = ImageDraw.Draw(im)
            d.rounded_rectangle([4, 4, cw - 5, 125], 30, fill=A((30, 30, 32)) if st == 'on' else A((20, 20, 22), 235), outline=A(RED if st == 'on' else (60, 60, 64)), width=4)
            im.alpha_composite(icon(ic, 70, col), (30, 30))
            tt = dot_text(t, dot=7, gap=3, color=col); im.alpha_composite(tt, (120, (130 - tt.size[1]) // 2))
            im.save(T + 's03_c%d_%s.png' % (k, st))


def s04():
    im = canvas(760, 200); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, 755, 195], 50, fill=A((30, 30, 32)), outline=A((80, 80, 84)), width=3)
    im.alpha_composite(icon('heart', 92, RED), (44, 54))
    im.alpha_composite(lab('pesan baru dari', 34, GREY, 'SemiLight'), (170, 40))
    im.alpha_composite(dot_text('PACAR', dot=10, gap=4, color=WHITE), (172, 94))
    im.save(T + 's04_notif.png')


def s05():
    b = icon('bell', 220, WHITE); s = icon('slash', 220, RED); b.alpha_composite(s); b.save(T + 's05_bell.png')
    for k in range(5):
        im = canvas(700, 220); d = ImageDraw.Draw(im); amp = [1.0, 0.65, 0.35, 0.12, 0.0][k]
        for j in range(17):
            h = (20 + 160 * abs(math.sin(j * 1.3 + 0.4)) * amp)
            d.rounded_rectangle([20 + j * 40, 110 - h / 2, 40 + j * 40, 110 + h / 2], 10, fill=A(WHITE if k < 4 else GREY))
        im.save(T + 's05_wave%d.png' % k)
    chip('NOTIFIKASI', WHITE, border=WHITE, size=36, icon=icon('msg', 40, WHITE)).save(T + 's05_notif.png')


def s06():
    W_, H_ = 1080, 1920
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    t = (xx * 0.8 + yy * 0.45) / (W_ * 0.8 + H_ * 0.45)
    a = np.zeros((H_, W_, 4), np.float32); a[..., :3] = 255
    a[..., 3] = np.exp(-((t - 0.5) / 0.05) ** 2) * 150
    arr2img(a).save(T + 's06_sheen.png')
    chip('ALUMINIUM UTUH', WHITE, border=WHITE, size=40).save(T + 's06_alu.png')
    # thickness dimension: two ticks 'gap' px apart (phone thickness at the measuring shot), arrows outside
    gap = 67
    im = canvas(gap + 260, 120); d = ImageDraw.Draw(im); x0 = 130; x1 = 130 + gap
    for x in (x0, x1): d.line([(x, 10), (x, 110)], fill=A(WHITE), width=4)
    d.line([(20, 60), (x0, 60)], fill=A(WHITE), width=4); d.line([(x1, 60), (gap + 240, 60)], fill=A(WHITE), width=4)
    d.polygon([(x0, 60), (x0 - 26, 46), (x0 - 26, 74)], fill=A(WHITE)); d.polygon([(x1, 60), (x1 + 26, 46), (x1 + 26, 74)], fill=A(WHITE))
    im.save(T + 's06_dim.png')
    # dot scale platform
    im = canvas(760, 150); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 740, 60], 20, fill=A((40, 40, 44)), outline=A(WHITE), width=3)
    for k in range(30): d.ellipse([46 + k * 23.5, 34, 58 + k * 23.5, 46], fill=A((90, 90, 94)))
    d.rectangle([340, 60, 420, 120], fill=A((40, 40, 44))); d.rounded_rectangle([200, 116, 560, 140], 12, fill=A((40, 40, 44)))
    im.save(T + 's06_scale.png')


def s07():
    S = 2; w = 620; im = canvas(w * S, w * S); d = ImageDraw.Draw(im)
    for k in range(16):    # pins
        for side in range(4):
            p = 70 + k * 30
            box = {0: [p, 10, p + 14, 50], 1: [p, w - 50, p + 14, w - 10], 2: [10, p, 50, p + 14], 3: [w - 50, p, w - 10, p + 14]}[side]
            d.rectangle([v * S for v in box], fill=A((150, 150, 156)))
    d.rounded_rectangle([40 * S, 40 * S, (w - 40) * S, (w - 40) * S], 34 * S, fill=A((26, 26, 28)), outline=A((110, 110, 116)), width=4 * S)
    d.rounded_rectangle([90 * S, 90 * S, (w - 90) * S, (w - 90) * S], 24 * S, fill=A((16, 16, 18)))
    im = im.resize((w, w), Image.LANCZOS)
    t = dtext('7 GEN 4', dot=11, color=WHITE); im.alpha_composite(t, ((w - t.size[0]) // 2, 300))
    L = lab('SNAPDRAGON', 44, (200, 200, 200), 'SemiBold', tracking=6); im.alpha_composite(L, ((w - L.size[0]) // 2, 220))
    ImageDraw.Draw(im).ellipse([130, 130, 156, 156], fill=A(RED))
    im.save(T + 's07_chip.png')
    t = dtext('6,83"', dot=10); im = canvas(t.size[0] + 60, t.size[1] + 110)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], 26, fill=(8, 8, 9, 180))
    im.alpha_composite(t, (30, 24)); im.alpha_composite(lab('inci', 34, GREY, 'SemiLight'), (33, t.size[1] + 34)); im.save(T + 's07_inch.png')
    chip('SNAPDRAGON 7 GEN 4', WHITE, bgc=(30, 30, 32), border=RED, size=40).save(T + 's07_lbl.png')
    # refresh meter: 24 dots in an arc (60 -> 144 Hz)
    im = canvas(520, 300); d = ImageDraw.Draw(im)
    for j in range(25):
        a = math.pi + j * math.pi / 24; x, y = 260 + 220 * math.cos(a), 260 + 220 * math.sin(a)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=A(DGREY))
    im.save(T + 's07_arc_off.png')
    for k in range(5):
        im = canvas(520, 300); d = ImageDraw.Draw(im); n_on = [10, 14, 18, 21, 25][k]
        for j in range(n_on):
            a = math.pi + j * math.pi / 24; x, y = 260 + 220 * math.cos(a), 260 + 220 * math.sin(a)
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=A(RED if j >= 21 else WHITE))
        glow(im, 6, 1.0).save(T + 's07_arc_%d.png' % k)


def s08():
    # 20 test loops as dot bars (frames: k bars shown), red 97% line
    w, h = 900, 620
    for k in range(21):
        im = canvas(w, h); d = ImageDraw.Draw(im)
        d.line([(60, 40), (60, 560), (880, 560)], fill=A(WHITE, 140), width=3)
        y97 = 560 - 0.97 * 480
        for x in range(60, 880, 26): d.line([(x, y97), (x + 14, y97)], fill=A(RED), width=4)
        vals = [99.6, 99.1, 98.8, 99.3, 98.6, 98.9, 98.4, 98.7, 98.2, 98.5, 98.1, 98.4, 97.9, 98.2, 98.0, 97.8, 98.1, 97.7, 97.9, 97.6]
        for j in range(k):
            x = 90 + j * 39; top = 560 - vals[j] / 100.0 * 480
            for yy in np.arange(552, top, -16): d.ellipse([x, yy - 12, x + 22, yy + 10 - 12], fill=A(WHITE))
        im.save(T + 's08_bars_%02d.png' % k)
    t = dot_text('97%', dot=5, gap=2, color=RED); im = canvas(t.size[0] + 4, t.size[1] + 4); im.alpha_composite(t, (2, 2)); im.save(T + 's08_97.png')
    lab('20 putaran tes beban', 32, GREY, 'SemiLight').save(T + 's08_axis.png')
    # thermometer: outline + fill + scale labels
    im = canvas(200, 640); d = ImageDraw.Draw(im)
    d.rounded_rectangle([70, 20, 130, 520], 30, outline=A(WHITE), width=5); d.ellipse([45, 480, 155, 590], outline=A(WHITE), width=5)
    im.save(T + 's08_thermo.png')
    im = canvas(40, 470); d = ImageDraw.Draw(im)
    for y in range(458, 0, -16): d.ellipse([8, y - 12, 32, y + 12 - 12], fill=A(WHITE))
    im.save(T + 's08_tfill.png')
    im = canvas(90, 90); ImageDraw.Draw(im).ellipse([5, 5, 85, 85], fill=A(WHITE)); im.save(T + 's08_bulb.png')
    lab('PANAS', 34, RED, 'Bold').save(T + 's08_panas.png')
    chip('HANGAT', BLK, bgc=WHITE, size=40).save(T + 's08_hangat.png')


def s09():
    # periscope cross-section: lens -> prism (45 deg) -> lens group -> sensor (light path in dots)
    im = canvas(900, 520); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 899, 519], 44, fill=(12, 12, 14, 220))
    d.rounded_rectangle([40, 160, 860, 420], 40, outline=A(WHITE, 120), width=3)
    d.polygon([(120, 190), (260, 190), (120, 330)], outline=A(WHITE), width=5)          # prism
    for x in (380, 450, 520): d.ellipse([x - 22, 210, x + 22, 390], outline=A(WHITE), width=5)  # lens group
    d.rectangle([740, 200, 770, 400], fill=A(RED))                                           # sensor
    for (x0, y0, x1, y1) in ((190, 40, 190, 262), (190, 262, 735, 300)):
        n = int(math.hypot(x1 - x0, y1 - y0) / 22)
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / float(n); y = y0 + (y1 - y0) * k / float(n); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=A(WHITE))
    for t, x, y in (('PRISMA', 190, 440), ('LENSA', 450, 440), ('SENSOR 50MP', 755, 440)):
        L = lab(t, 30, GREY, 'SemiBold'); im.alpha_composite(L, (int(x - L.size[0] / 2), y))
    im.save(T + 's09_peri.png')
    for z, mode in ((1, 'soft'), (3.5, 'sharp'), (10, 'blur'), (30, 'mush'), (140, 'mush')):
        rmask_img(crop_zoom(FOTO + 'kota04.png', TGT2[0], TGT2[1], z, mode=mode, seed=int(z) + 5)).save(T + 's09_z%s.png' % str(z).replace('.', ''))
    chip('3,5X OPTIK', BLK, bgc=WHITE, dot=7, r=14).save(T + 's09_opt.png')
    chip('140X DIGITAL', WHITE, bgc=RED, dot=7, r=14).save(T + 's09_dig.png')
    chip('PERISKOP', WHITE, border=WHITE, size=38).save(T + 's09_peri_lbl.png')


def s10():
    for nm, z, mode, t, sub, col in (('a', 2.2, 'sharp', '3,5X', 'HP INI', WHITE), ('b', 2.2, 'blur', '5X', 'PIXEL 10', GREY)):
        ph = crop_zoom(FOTO + 'kota04.png', 470, 760, z, w=860, h=640, mode=mode)
        im = canvas(860, 760); im.alpha_composite(rmask_img(ph, 30), (0, 0)); d = ImageDraw.Draw(im)
        tt = dot_text(t, dot=9, gap=3, color=col); im.alpha_composite(tt, (10, 664))
        L = lab(sub, 40, col, 'SemiBold', tracking=4); im.alpha_composite(L, (tt.size[0] + 40, 676))
        il = lab('ilustrasi', 26, (120, 120, 120), 'SemiLight', tracking=2); im.alpha_composite(il, (850 - il.size[0], 690))
        im.save(T + 's10_%s.png' % nm)
    chip('LEBIH DETAIL', BLK, bgc=WHITE, size=42, icon=icon('check', 46, RED)).save(T + 's10_check.png')
    chip("TES TOM'S GUIDE", WHITE, border=WHITE, size=38).save(T + 's10_test.png')


def s11():
    im = canvas(340, 600); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 60, 320, 590], 46, outline=A(WHITE), width=8); d.rounded_rectangle([120, 20, 220, 62], 14, fill=A(WHITE))
    im.save(T + 's11_bat.png')
    im = canvas(250, 480); d = ImageDraw.Draw(im)
    for y in range(470, 0, -26):
        for x in range(14, 250, 26): d.ellipse([x - 10, y - 20, x + 10, y], fill=A(WHITE))
    im.save(T + 's11_fill.png')
    chip('TES ENGADGET', WHITE, border=WHITE, size=38).save(T + 's11_test.png')
    im = icon('bolt', 150, RED); im.save(T + 's11_bolt.png')
    icon('plug', 150, WHITE).save(T + 's11_plug.png')


def s12():
    for nm, col in (('w', WHITE), ('r', RED)):
        im = canvas(170, 900); d = ImageDraw.Draw(im)
        for y in range(890, 0, -24):
            for x in range(17, 170, 24): d.ellipse([x - 9, y - 18, x + 9, y], fill=A(col))
        im.save(T + 's12_bar_%s.png' % nm)
    lab('KLAIM', 38, WHITE, 'Bold').save(T + 's12_klaim.png'); lab('DIUKUR', 38, RED, 'Bold').save(T + 's12_ukur.png')
    icon('sun', 140, WHITE).save(T + 's12_sun.png')
    im = canvas(560, 4); ImageDraw.Draw(im).rectangle([0, 0, 560, 4], fill=A(WHITE, 120)); im.save(T + 's12_base.png')


def s13():
    t = dtext('IP65', dot=24, color=WHITE)
    im = canvas(t.size[0] + 100, t.size[1] + 100); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, im.size[0] - 5, im.size[1] - 5], 40, fill=(16, 16, 18, 230), outline=A(WHITE), width=6); im.alpha_composite(t, (50, 50)); im.save(T + 's13_ip65.png')
    icon('drop', 46, WHITE).save(T + 's13_drop.png')
    # water: dot band with a wavy top edge (tileable 2160 wide)
    w, h = 2160, 900; im = canvas(w, h); d = ImageDraw.Draw(im)
    for y in range(0, h, 22):
        for x in range(0, w, 22):
            top = 60 + 26 * math.sin(x / w * 4 * math.pi)
            if y > top: d.ellipse([x + 4, y + 4, x + 16, y + 16], fill=A((200, 210, 220), 120))
    im.save(T + 's13_water.png')
    im = canvas(170, 700); d = ImageDraw.Draw(im)
    d.line([(120, 20), (120, 680)], fill=A(WHITE), width=4)
    for k in range(26):
        y = 680 - k * 25.6; d.line([(120, y), (120 - (40 if k % 5 == 0 else 20), y)], fill=A(WHITE), width=3)
    im.save(T + 's13_ruler.png')
    t = dtext('25 CM', dot=8); t.save(T + 's13_25.png')
    icon('swim', 300, WHITE).save(T + 's13_swim.png'); icon('cross', 300, RED).save(T + 's13_cross.png')
    chip('20 MENIT', WHITE, border=WHITE, dot=6, r=14).save(T + 's13_20.png')


def board(text, sub):
    w, h = 940, 470; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=A((18, 18, 20)), outline=A((90, 90, 96)), width=6)
    g = dot_grid(w - 60, h - 150, 22, 6, color=(40, 40, 44)); im.alpha_composite(g, (30, 30))
    if text:
        t = dfit(text, w - 100, dmax=22, color=WHITE, align='center'); im.alpha_composite(t, ((w - t.size[0]) // 2, 40 + (h - 170 - t.size[1]) // 2))
    L = lab(sub, 36, GREY, 'SemiBold', tracking=6); im.alpha_composite(L, ((w - L.size[0]) // 2, h - 92))
    for x in (40, w - 40): d.ellipse([x - 9, 40 - 9, x + 9, 40 + 9], fill=A((80, 80, 84)))
    return im


def s14():
    board('$499', 'HARGA MULAI').save(T + 's14_a.png'); board('', 'HARGA MULAI').save(T + 's14_blank.png')
    board('±RP7,4JT', 'SETARA (VERSI INDIA)').save(T + 's14_b.png')
    chip('VERSI INDIA', WHITE, border=RED, size=40).save(T + 's14_india.png')


def s15():
    dfit('NOTHING', 940, dmax=20).save(T + 's15_n1.png')
    dfit('PHONE *(4α)* PRO', 940, dmax=11).save(T + 's15_n2.png')
    chip('RILIS MARET 2026', BLK, bgc=WHITE, size=42).save(T + 's15_rilis.png')


INDO = [
    [(95.3, 5.6), (97.5, 5.2), (98.7, 3.8), (100.3, 2.3), (101.5, 1.6), (103.5, 0.9), (104.6, -1.0), (106.0, -3.0), (105.8, -5.8), (104.5, -5.9), (102.3, -4.0), (100.4, -1.0), (98.8, 1.7), (97.2, 3.3)],
    [(105.2, -6.8), (106.5, -6.0), (108.3, -6.2), (110.4, -6.9), (112.6, -6.9), (114.4, -7.7), (114.5, -8.7), (112.0, -8.3), (110.0, -8.1), (108.0, -7.8), (106.4, -7.4)],
    [(114.6, -8.2), (115.7, -8.3), (116.5, -8.4), (119.0, -8.3), (121.0, -8.3), (123.0, -8.2), (125.0, -8.3), (127.0, -8.2), (125.5, -9.4), (124.0, -10.1), (120.5, -10.0), (118.0, -8.9), (115.5, -8.8)],
    [(109.0, 1.8), (109.6, 1.9), (110.5, 1.0), (111.8, 1.0), (112.8, 1.5), (114.6, 1.4), (115.6, 3.0), (116.0, 4.3), (117.6, 4.2), (118.0, 2.3), (119.0, 1.0), (117.8, 0.5), (117.5, -1.0), (116.5, -2.2), (116.0, -3.9), (114.6, -4.0), (113.0, -3.2), (111.6, -3.0), (110.2, -2.9), (110.0, -1.3), (109.0, 0.0)],
    [(119.0, -3.5), (119.5, 0.5), (120.2, 0.8), (121.0, 1.0), (122.5, 1.0), (124.3, 1.4), (125.2, 1.6), (124.8, 0.6), (123.0, 0.4), (121.0, 0.3), (120.5, -0.8), (121.6, -1.0), (123.3, -0.9), (122.8, -1.6), (121.5, -1.8), (122.0, -3.0), (122.5, -4.6), (121.6, -4.8), (121.0, -3.0), (120.5, -2.9), (120.6, -5.5), (119.6, -5.6), (119.4, -4.5)],
    [(127.5, 2.2), (128.6, 1.3), (128.0, 0.6), (128.8, 0.3), (128.2, -0.8), (127.3, -0.3), (127.9, 0.8)],
    [(128.0, -3.0), (130.8, -3.0), (130.6, -3.8), (128.3, -3.6)], [(126.0, -3.1), (127.2, -3.2), (127.0, -3.8), (126.1, -3.7)],
    [(131.0, -1.2), (132.0, -0.4), (134.0, -0.8), (135.0, -3.2), (136.5, -2.2), (138.0, -1.6), (140.7, -2.6), (141.0, -9.1), (139.5, -8.1), (138.0, -8.4), (137.6, -7.4), (138.5, -6.8), (137.8, -5.2), (135.0, -4.4), (133.6, -3.9), (132.6, -4.1), (131.9, -2.8), (132.8, -2.2)]]


def inside(pt, poly):
    x, y = pt; c = False; n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c


def s16():
    t = dtext('#1', dot=18, color=RED)
    pt = dot_text('PERTAMA', dot=8, gap=3, color=WHITE)
    im = canvas(t.size[0] + 40 + pt.size[0], t.size[1] + 20); im.alpha_composite(t, (0, 10))
    im.alpha_composite(pt, (t.size[0] + 30, 20))
    im.alpha_composite(lab('HP nothing dengan', 30, GREY, 'SemiLight'), (t.size[0] + 30, 100)); im.save(T + 's16_first.png')
    chip('ALUMINIUM UTUH', WHITE, border=WHITE, size=40).save(T + 's16_alu.png')
    lon0, lon1, lat0, lat1 = 94.5, 141.5, 6.5, -11.0; Wm = 980; sc = Wm / (lon1 - lon0); Hm = int((lat0 - lat1) * sc)
    for nm, col in (('s16_map.png', WHITE), ('s16_map_r.png', RED)):
        im = canvas(Wm, Hm); d = ImageDraw.Draw(im); step = 0.52
        for lat in np.arange(lat0, lat1, -step):
            for lon in np.arange(lon0, lon1, step):
                if any(inside((lon, lat), p) for p in INDO):
                    x, y = (lon - lon0) * sc, (lat0 - lat) * sc; d.ellipse([x - 4.6, y - 4.6, x + 4.6, y + 4.6], fill=A(col))
        im.save(T + nm)
    chip('BELUM RESMI', WHITE, bgc=RED, dot=7, r=14, icon=icon('cross', 40, WHITE)).save(T + 's16_belum.png')


def s17():
    dtext('KARENA...', dot=16).save(T + 's17_karena.png')


SECTIONS = ['base', 'caps'] + ['s%02d' % k for k in range(1, 18)]

if __name__ == '__main__':
    todo = sys.argv[1:] or SECTIONS
    for sct in todo:
        if sct in globals():
            globals()[sct](); print(sct, 'ok')
