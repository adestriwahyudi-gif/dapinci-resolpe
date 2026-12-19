# prep.py - every 2D texture for Video 4 "vivo X300 Pro" in the "Viewfinder ZEISS" style: warm charcoal stage, a
# photographer's viewfinder frame (corner brackets, camera data row, exposure scale), AF boxes that lock in amber, a
# focal-length scale, aperture-iris transition frames, blue anamorphic flare, Century Gothic + Consolas.
# python prep.py [section ...]  sections: base iris sky caps s01 ... s17 (none = all). Phone/lens/grip: prep_hp.py.
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *

WARM = (242, 238, 230); GREY = (168, 160, 150); DIM = (110, 104, 96); AMBER = (255, 178, 60); BLUE = (61, 123, 255)
RED = (232, 72, 60); PLATE = (14, 12, 11)
CG = WF + 'GOTHIC.TTF'; CGB = WF + 'GOTHICB.TTF'; CON = 'consolas'; CONB = 'consolas_b'
SKY = P_ROOT + '03_Aset/foto/skyline_golden_chuttersnap_cc0.jpg'


def A(c, a=255): return tuple(c) + (a,)


def canvas(w, h): return Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))


def lab(s, size=30, color=GREY, font=CON, tracking=4, upper=True):
    s = s.upper() if upper else s
    f = F(font, size); w = int(text_size(s, f, tracking)) + 10; asc, desc = f.getmetrics()
    im = canvas(w, asc + desc + 8); draw_text(ImageDraw.Draw(im), (5, 4), s, f, A(color), tracking)
    return im


def ttl(s, size=90, color=WARM, hi=AMBER, font=CGB, tracking=2, maxw=940):
    """title line(s); *...* = amber; '|' = new line; shrinks to maxw"""
    def segs(line):
        out = []; hl = False
        for part in line.split('*'):
            if part: out.append((part, hi if hl else color))
            hl = not hl
        return out
    lines = [segs(L) for L in s.split('|')]
    while True:
        f = F(font, size); ws = [sum(text_size(t, f, tracking) for t, _ in L) for L in lines]
        if max(ws) <= maxw or size < 26: break
        size = int(size * 0.94)
    asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.02)
    im = canvas(max(ws) + 12, lh * len(lines) + 10); d = ImageDraw.Draw(im)
    for i, L in enumerate(lines):
        x = 6 + (max(ws) - ws[i]) / 2
        for t, col in L:
            draw_text(d, (x, 4 + i * lh), t, f, A(col), tracking); x += text_size(t, f, tracking) + tracking
    return im


def brackets(d, x0, y0, x1, y1, arm, col, th=4):
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        d.line([(x, y), (x + sx * arm, y)], fill=col, width=th); d.line([(x, y), (x, y + sy * arm)], fill=col, width=th)


def plate(w, h, accent=AMBER, a=200, br=True):
    """viewfinder info plate: dark translucent, amber bar on the left, tiny corner brackets (padding 30)"""
    P_ = 30; im = canvas(w + 2 * P_, h + 2 * P_)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([P_, P_, P_ + w - 1, P_ + h - 1], 12, fill=255)
    im.alpha_composite(shadow(m, 18, (0, 10), 0.55))
    d = ImageDraw.Draw(im); d.rounded_rectangle([P_, P_, P_ + w - 1, P_ + h - 1], 12, fill=A(PLATE, a))
    d.rectangle([P_, P_ + 14, P_ + 6, P_ + h - 15], fill=A(accent))
    if br: brackets(d, P_ + 14, P_ + 10, P_ + w - 12, P_ + h - 10, 18, A(WARM, 150), 2)
    return im


def tag(top, val, sub=None, accent=AMBER, vsize=84, vcol=WARM, w=None, vfont=CGB):
    """plate with a small Consolas label, a big value and an optional sub line"""
    L = lab(top, 28, GREY); V = ttl(val, vsize, vcol, AMBER if accent != RED else RED, font=vfont, maxw=880)
    S = lab(sub, 24, DIM, tracking=3) if sub else None
    ww = max(w or 0, max(L.size[0], V.size[0], S.size[0] if S else 0) + 80)
    hh = 26 + L.size[1] + V.size[1] + (S.size[1] + 2 if S else 0) + 22
    im = plate(ww, hh, accent); x0 = 30 + 40
    y = 30 + 22; im.alpha_composite(L, (x0, y)); y += L.size[1] - 4
    im.alpha_composite(V, (x0 - 6, y)); y += V.size[1]
    if S: im.alpha_composite(S, (x0, y))
    return im


def chip(text, color=WARM, border=AMBER, size=30, icon=None, fillc=PLATE, fa=215, tracking=4, font=CONB):
    t = lab(text, size, color, font, tracking)
    iw = icon.size[0] + 14 if icon else 0
    w, h = t.size[0] + 50 + iw, t.size[1] + 22
    im = canvas(w + 8, h + 8); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w + 3, h + 3], 8, fill=A(fillc, fa), outline=A(border, 220), width=2)
    if icon: im.alpha_composite(icon, (4 + 24, 4 + (h - icon.size[1]) // 2))
    im.alpha_composite(t, (4 + 24 + iw, 4 + 11))
    return im


def icon(kind, sz=90, col=WARM, w=None):
    S = 4; s = sz * S; im = canvas(s, s); d = ImageDraw.Draw(im); w = (w or max(4, sz // 16)) * S; c = A(col)
    if kind == 'check': d.line([(s * .15, s * .52), (s * .4, s * .76), (s * .86, s * .24)], fill=c, width=int(w * 1.4), joint='curve')
    elif kind == 'cross': d.line([(s * .18, s * .18), (s * .82, s * .82)], fill=c, width=int(w * 1.4)); d.line([(s * .82, s * .18), (s * .18, s * .82)], fill=c, width=int(w * 1.4))
    elif kind == 'bolt': d.polygon([(s * .58, s * .04), (s * .2, s * .56), (s * .47, s * .56), (s * .4, s * .96), (s * .8, s * .42), (s * .53, s * .42)], fill=c)
    elif kind == 'warn':
        d.polygon([(s * .5, s * .08), (s * .94, s * .88), (s * .06, s * .88)], outline=c, width=w); d.line([(s * .5, s * .36), (s * .5, s * .62)], fill=c, width=w)
        d.ellipse([s * .46, s * .7, s * .54, s * .78], fill=c)
    elif kind == 'drop': d.polygon([(s * .5, s * .06), (s * .22, s * .56), (s * .78, s * .56)], fill=c); d.ellipse([s * .2, s * .34, s * .8, s * .94], fill=c)
    elif kind == 'lens':
        d.ellipse([s * .1, s * .1, s * .9, s * .9], outline=c, width=w); d.ellipse([s * .3, s * .3, s * .7, s * .7], outline=c, width=w)
    elif kind == 'trophy':
        d.rectangle([s * .3, s * .12, s * .7, s * .5], outline=c, width=w); d.arc([s * .12, s * .12, s * .4, s * .4], 90, 270, fill=c, width=w)
        d.arc([s * .6, s * .12, s * .88, s * .4], 270, 90, fill=c, width=w); d.line([(s * .5, s * .5), (s * .5, s * .74)], fill=c, width=w)
        d.rectangle([s * .3, s * .74, s * .7, s * .86], fill=c)
    elif kind == 'android':
        d.chord([s * .2, s * .2, s * .8, s * .8], 180, 360, fill=c); d.rectangle([s * .2, s * .54, s * .8, s * .86], fill=c)
        for x in (.38, .62): d.ellipse([s * x - s * .04, s * .34, s * x + s * .04, s * .42], fill=(0, 0, 0, 0))
    return im.resize((sz, sz), Image.LANCZOS)


def hairline(w, col=WARM, a=210, th=3, glow_=True):
    im = canvas(w, 24); ImageDraw.Draw(im).line([(0, 12), (w, 12)], fill=A(col, a), width=th)
    return glow(im, 4, 1.0) if glow_ else im


# ======================================================================================= base
HUD = {1: 'TELE JARAK JAUH', 2: 'KAMERA ZOOM', 3: 'LENSA TAMBAHAN', 4: 'GRIP KAMERA', 5: 'GRIP KAMERA', 6: 'SKOR ZOOM', 7: 'KAMERA',
       8: 'VIDEO', 9: 'BATERAI', 10: 'KETAHANAN', 11: 'KETAHANAN', 12: 'KEKURANGAN', 13: 'KEKURANGAN', 14: 'HARGA', 15: 'HARGA',
       16: 'NAMA', 17: 'PENUTUP'}
EXP = {1: ('1/1000', 'F4.0', '100', '200mm'), 2: ('1/250', 'F2.7', '100', '85mm'), 3: ('1/500', 'F2.7', '100', '200mm'), 4: ('1/250', 'F1.6', '200', '23mm'),
       5: ('1/125', 'F1.6', '400', '23mm'), 6: ('1/250', 'F2.0', '100', '35mm'), 7: ('1/250', 'F1.6', '100', '23mm'), 8: ('1/240', 'F1.6', '200', '23mm'),
       9: ('1/125', 'F2.0', '400', '35mm'), 10: ('1/2000', 'F2.0', '100', '35mm'), 11: ('1/1000', 'F2.0', '200', '35mm'), 12: ('1/60', 'F4.0', '3200', '1600mm'),
       13: ('1/60', 'F2.0', '800', '35mm'), 14: ('1/250', 'F2.7', '100', '85mm'), 15: ('1/250', 'F2.7', '100', '85mm'), 16: ('1/500', 'F2.7', '100', '200mm'),
       17: ('1/250', 'F2.0', '100', '35mm')}


def base():
    W_, H_ = 1080, 1920
    a = lin(W_, H_, [(0, (30, 25, 21)), (0.5, (16, 14, 12)), (1, (5, 4, 4))], ang=90)
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    pool = np.clip(1 - np.hypot((xx - 560) / 640, (yy - 820) / 780), 0, 1) ** 2.2
    a[..., 0] += pool * 34; a[..., 1] += pool * 24; a[..., 2] += pool * 12
    a[..., :3] += np.random.default_rng(2).normal(0, 1.1, (H_, W_, 1))
    arr2img(a).save(T + 'bg.png')
    # golden light leak from the top right (Screen, breathing)
    g = np.zeros((H_, W_, 4), np.float32); g[..., 0], g[..., 1], g[..., 2] = 255, 168, 80
    g[..., 3] = np.clip(1 - np.hypot((xx - 1080) / 900, (yy - 120) / 900), 0, 1) ** 2.4 * 110
    arr2img(g).save(T + 'leak.png')
    # red edge tone for the weaknesses (12-13)
    r = np.hypot((xx - 540) / 700.0, (yy - 960) / 1150.0)
    v = np.zeros((H_, W_, 4), np.float32); v[..., :3] = RED; v[..., 3] = np.clip((r - 0.5) / 0.5, 0, 1) ** 1.7 * 120
    arr2img(v).save(T + 'red_vig.png')
    # dark vignette for the viewfinder look
    v = np.zeros((H_, W_, 4), np.float32); v[..., 3] = np.clip((r - 0.62) / 0.45, 0, 1) ** 1.5 * 170
    arr2img(v).save(T + 'vf_vig.png')
    # HUD: viewfinder brackets + data row + topic + exposure scale
    for n, topic in HUD.items():
        im = canvas(W_, H_); d = ImageDraw.Draw(im)
        brackets(d, 48, 214, 1032, 1782, 66, A(WARM, 170), 4)
        sh, fn, iso, mm = EXP[n]; f = F(CON, 28); y = 104
        d.rounded_rectangle([60, y - 4, 100, y + 34], 5, outline=A(WARM, 200), width=2); d.text((80, y + 15), 'M', font=F(CONB, 26), fill=A(WARM, 230), anchor='mm')
        draw_text(d, (122, y), '%s   %s   ISO %s' % (sh, fn, iso), f, A(WARM, 215), 1)
        d.text((866, y + 15), mm, font=F(CONB, 28), fill=A(AMBER), anchor='rm')
        d.rounded_rectangle([900, y + 2, 990, y + 30], 4, outline=A(WARM, 210), width=2); d.rectangle([992, y + 9, 998, y + 23], fill=A(WARM, 210))
        for k in range(3): d.rectangle([906 + k * 27, y + 7, 927 + k * 27, y + 25], fill=A(WARM, 210))
        col = RED if n in (12, 13) else AMBER
        L = lab('%02d' % n, 26, col, CONB, 3); M = lab(topic, 26, WARM, CG, 7)
        tw = L.size[0] + 22 + M.size[0]; x0 = (W_ - tw) // 2
        im.alpha_composite(L, (x0, 152)); d.ellipse([x0 + L.size[0] + 6, 168, x0 + L.size[0] + 12, 174], fill=A(WARM, 160)); im.alpha_composite(M, (x0 + L.size[0] + 22, 152))
        # exposure scale
        y = 1846; d.line([(390, y), (690, y)], fill=A(WARM, 120), width=2)
        for k in range(-3, 4):
            x = 540 + k * 50; d.line([(x, y - (14 if k % 3 == 0 else 8)), (x, y)], fill=A(WARM, 170), width=2)
        d.polygon([(540, y + 6), (532, y + 20), (548, y + 20)], fill=A(AMBER))
        for k, t in ((-3, '-3'), (3, '+3')): d.text((540 + k * 50, y - 30), t, font=F(CON, 20), fill=A(WARM, 140), anchor='mm')
        im.save(T + 'hud_%02d.png' % n)
    hairline(1000).save(T + 'line_w.png'); hairline(1000, AMBER).save(T + 'line_a.png'); hairline(1000, RED).save(T + 'line_r.png')
    hairline(1000, BLUE).save(T + 'line_b.png')
    for nm, col in (('ring_a.png', AMBER), ('ring_w.png', WARM), ('ring_b.png', BLUE), ('ring_r.png', RED)):
        im = canvas(600, 600); ImageDraw.Draw(im).ellipse([10, 10, 590, 590], outline=A(col), width=6); glow(im, 6, 1.0).save(T + nm)
    for nm, col in (('dot_a.png', AMBER), ('dot_w.png', WARM), ('dot_r.png', RED)):
        im = canvas(30, 30); ImageDraw.Draw(im).ellipse([4, 4, 26, 26], fill=A(col)); glow(im, 4, 1.2).save(T + nm)
    # AF boxes
    for nm, col in (('af_w.png', WARM), ('af_a.png', AMBER), ('af_r.png', RED)):
        im = canvas(260, 260); d = ImageDraw.Draw(im); brackets(d, 14, 14, 246, 246, 58, A(col), 6)
        d.line([(120, 130), (140, 130)], fill=A(col, 200), width=3); d.line([(130, 120), (130, 140)], fill=A(col, 200), width=3)
        glow(im, 3, 1.0).save(T + nm)
    # anamorphic flare (blue), core, ghosts; light streak for the sheen
    fw, fh = 1600, 300; f_ = np.zeros((fh, fw, 4), np.float32); y_, x_ = np.mgrid[0:fh, 0:fw].astype(np.float32)
    band = np.exp(-((y_ - fh / 2) / 7) ** 2) * np.exp(-((x_ - fw / 2) / 620) ** 2)
    halo = np.exp(-((y_ - fh / 2) / 40) ** 2) * np.exp(-((x_ - fw / 2) / 300) ** 2) * 0.35
    f_[..., 0] = 120; f_[..., 1] = 170; f_[..., 2] = 255; f_[..., 3] = np.clip(band + halo, 0, 1) * 255
    core = np.exp(-(((x_ - fw / 2) / 24) ** 2 + ((y_ - fh / 2) / 24) ** 2))
    for ch, v in enumerate((255, 250, 240)): f_[..., ch] = f_[..., ch] * (1 - core) + v * core
    f_[..., 3] = np.maximum(f_[..., 3], core * 255); arr2img(f_).save(T + 'flare_h.png')
    im = canvas(320, 320); d = ImageDraw.Draw(im)
    pts = [(160 + 120 * math.cos(math.radians(30 + 60 * k)), 160 + 120 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    d.polygon(pts, fill=A((90, 140, 255), 40), outline=A((140, 180, 255), 90)); glow(im, 6, 1.0).save(T + 'flare_ghost.png')
    im = canvas(200, 200); d = ImageDraw.Draw(im); d.ellipse([60, 60, 140, 140], outline=A((255, 190, 110), 110), width=6); glow(im, 8, 1.0).save(T + 'flare_ring.png')
    s = np.zeros((H_, W_, 4), np.float32); s[..., 0], s[..., 1], s[..., 2] = 255, 236, 206
    t = (xx * 0.85 + yy * 0.5) / (W_ * 0.85 + H_ * 0.5)
    s[..., 3] = np.exp(-((t - 0.5) / 0.006) ** 2) * 230 + np.exp(-((t - 0.5) / 0.05) ** 2) * 60
    arr2img(s).save(T + 'streak.png')
    im = canvas(40, 40); ImageDraw.Draw(im).ellipse([12, 12, 28, 28], fill=A((255, 214, 160), 200)); glow(im, 5, 1.4).save(T + 'dust.png')
    # focal-length scale (log, 520 px per octave from 14 mm) + amber index
    marks = [14, 24, 35, 50, 85, 135, 200, 400, 800, 1600]
    W_s = int(300 + 520 * math.log2(1600 / 14.0) + 300); im = canvas(W_s, 150); d = ImageDraw.Draw(im)
    for k in range(int(math.log2(1600 / 14.0) * 10) + 1):
        x = 300 + 52 * k; d.line([(x, 60), (x, 80)], fill=A(WARM, 120), width=2)
    for m_ in marks:
        x = 300 + 520 * math.log2(m_ / 14.0); d.line([(x, 46), (x, 92)], fill=A(WARM, 230), width=4)
        d.text((x, 122), str(m_), font=F(CGB, 34), fill=A(AMBER if m_ in (85, 200) else WARM), anchor='mm')
    d.line([(300, 70), (W_s - 300, 70)], fill=A(WARM, 90), width=2); im.save(T + 'dial_scale.png')
    im = canvas(60, 60); ImageDraw.Draw(im).polygon([(30, 52), (8, 10), (52, 10)], fill=A(AMBER)); glow(im, 3, 1.0).save(T + 'dial_index.png')
    lab('mm', 26, GREY, CON, 2, upper=False).save(T + 'dial_mm.png')
    pl = plate(960, 170, AMBER, 190); pl.save(T + 'dial_plate.png')
    im = canvas(26, 26); ImageDraw.Draw(im).ellipse([2, 2, 24, 24], fill=A(RED)); glow(im, 5, 1.3).save(T + 'rec_dot.png')


def dial_x(mm):
    return 300 + 520 * math.log2(mm / 14.0)


# ======================================================================================= iris
def iris():
    """aperture iris frames iris_00 (closed) .. iris_12 (open): 8 dark coated blades around an octagon"""
    W_, H_ = 1080, 1920; n = 8
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); dx, dy = xx - 540, yy - 960
    r = np.hypot(dx, dy) + 1e-3; th = np.arctan2(dy, dx)
    for k in range(13):
        Rk = 1250 * (k / 12.0) ** 1.5; phi = math.radians(32 * (1 - k / 12.0))
        rel = np.mod(th - phi, 2 * math.pi / n) - math.pi / n
        ap = Rk * math.cos(math.pi / n)
        dist = r * np.cos(rel) - ap                                     # >0 outside the aperture
        blade = np.floor(np.mod(th - phi + 0.55 * np.log(r / max(Rk, 20.0) + 1.0), 2 * math.pi) / (2 * math.pi / n)).astype(int)
        shade = 0.62 + 0.38 * ((blade * 3) % n) / float(n - 1)
        base = 22 + 18 * shade + 10 * np.clip(1 - r / 1400.0, 0, 1)
        a = np.zeros((H_, W_, 4), np.float32)
        a[..., 0] = base * 0.92; a[..., 1] = base * 0.95; a[..., 2] = base * 1.05
        rim = np.exp(-(np.maximum(dist, 0) / 5.0) ** 2) * (dist > -1)
        a[..., 0] += rim * 40; a[..., 1] += rim * 70; a[..., 2] += rim * 140
        a[..., 3] = np.clip(dist + 1.5, 0, 1.5) / 1.5 * 255
        arr2img(a).save(T + 'iris_%02d.png' % k)


# ======================================================================================= skyline layers (CC0 photo)
SKY_FRAME = (0.52, 0.5)          # portrait cover crop centre (fractions of the photo)
TARGET = (0.552, 0.778)          # zoom target on the pale tower (fractions of the photo)


def sky_rect(zoom, centre):
    """source rect of a portrait (9:16) view at `zoom` (1 = full height) centred on `centre` (photo fractions)"""
    im = Image.open(SKY); W0, H0 = im.size
    ch = H0 / zoom; cw = ch * 9 / 16.0
    x0 = centre[0] * W0 - cw / 2; y0 = centre[1] * H0 - ch / 2
    return im, (x0, y0, x0 + cw, y0 + ch)


def sky():
    im, r = sky_rect(1.0, SKY_FRAME); W0, H0 = im.size
    x0 = min(max(r[0], 0), W0 - (r[2] - r[0])); r = (x0, 0, x0 + (r[2] - r[0]), H0)
    im.crop([int(v) for v in r]).resize((2160, 3840), Image.LANCZOS).save(T + 's01_sky_a.png')
    # target in frame coordinates (for gaya): print it
    tx = (TARGET[0] * W0 - r[0]) / (r[2] - r[0]); ty = TARGET[1]
    print('sky target frame xy (from top):', round(tx, 4), round(ty, 4))
    for nm, z in (('b', 4.0), ('c', 10.0)):
        _, rr = sky_rect(z, TARGET); im.crop([int(v) for v in rr]).resize((1080, 1920), Image.LANCZOS).save(T + 's01_sky_%s.png' % nm)
    # 1.600 mm smear for scene 12: a tiny crop blown up, over-sharpened and posterised (what "kebablasan" looks like)
    _, rr = sky_rect(26.0, (TARGET[0], TARGET[1] - 0.01)); sm_ = im.crop([int(v) for v in rr])
    big = sm_.resize((90, 160), Image.BILINEAR).resize((1080, 1920), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    big = big.filter(ImageFilter.UnsharpMask(radius=12, percent=420, threshold=0)).quantize(24).convert('RGB')
    big.filter(ImageFilter.ModeFilter(9)).save(T + 's12_mush.png')
    _, rr = sky_rect(6.0, TARGET); im.crop([int(v) for v in rr]).resize((1080, 1920), Image.LANCZOS).save(T + 's12_sharp.png')


# ======================================================================================= captions
CAPS = {1: [('reviewer bisa lihat', '*ORANG* DI DALAM GEDUNG')],
        2: [('kamera zoom', '*200MP*'), ('bisa dipasangi', 'LENSA *TAMBAHAN*')],
        3: [('secara optik', '*85MM* → *200MM*')],
        4: [('tombol jepret', '*DUA TAHAP*'), ('rasanya kayak pegang', 'KAMERA *BENERAN*')],
        5: [('baterai grip', '*2.300* MAH'), ('di bagian bawah', 'LUBANG *TRIPOD*')],
        6: [('tes phonearena', 'SKOR ZOOM *TERTINGGI*')],
        7: [('utama · sudut lebar · depan', 'SEMUA *50MP*')],
        8: [('kamera utama & zoom', 'VIDEO *4K 120FPS*')],
        9: [('baterai', '*6.510* MAH'), ('dicas 90 watt', 'PENUH *31 MENIT*')],
        10: [('tahan air & debu', '*IP68* + *IP69*')],
        11: [('dilempar anak 2 tahun ±6 kali', 'KACA *TETAP AMAN*')],
        12: [('kekurangan', 'ZOOM 1.600MM *KEBABLASAN*'), ('saat panas', 'PERFORMA *TURUN*')],
        13: [('update android', 'CUMA *4 TAHUN*')],
        17: [('satu set lengkap', 'HAMPIR NYAMAIN|*KAMERA BENERAN*')]}


def caps():
    for n, lst in CAPS.items():
        weak = n in (12, 13)
        for j, (small, big) in enumerate(lst, 1):
            s = lab(small, 28, (196, 188, 176), CON, 4)
            b = ttl(big, 76, WARM, RED if weak else AMBER, font=CGB, tracking=2, maxw=860)
            w = max(s.size[0], b.size[0]) + 90; h = s.size[1] + b.size[1] + 40
            im = plate(w, h, RED if weak else AMBER)
            im.alpha_composite(s, (30 + (w - s.size[0]) // 2, 30 + 18)); im.alpha_composite(b, (30 + (w - b.size[0]) // 2, 30 + 14 + s.size[1]))
            im.save(T + 'a%02d_cap%d.png' % (n, j))


# ======================================================================================= scenes
def s01():
    # foreground hill silhouette with a warm rim and grass texture
    w, h = 1080, 760; S = 2; im = canvas(w * S, h * S); d = ImageDraw.Draw(im)
    xs = np.linspace(0, w, 60); ys = h * 0.42 - np.sin(xs / w * math.pi * 0.9 + 0.3) * h * 0.26 + np.sin(xs / 70.0) * 8
    pts = [(x * S, y * S) for x, y in zip(xs, ys)] + [(w * S, h * S), (0, h * S)]
    d.polygon(pts, fill=(10, 8, 7, 255)); d.line([(x * S, y * S) for x, y in zip(xs, ys)], fill=(255, 170, 90, 200), width=4 * S)
    rng = np.random.default_rng(4)
    for k in range(260):
        x = rng.uniform(0, w); y = np.interp(x, xs, ys); L = rng.uniform(8, 26)
        d.line([(x * S, y * S), ((x + rng.uniform(-6, 6)) * S, (y - L) * S)], fill=(18, 14, 12, 255), width=2 * S)
    im = im.resize((w, h), Image.LANCZOS); im.save(T + 's01_bukit.png')
    # lit window with a person silhouette (illustration) - drawn at the size it fills at the end of the zoom
    w, h = 300, 220; S = 3; im = canvas(w * S, h * S); d = ImageDraw.Draw(im)
    g = arr2img(lin(w * S, h * S, [(0, (255, 214, 150)), (1, (220, 150, 80))], ang=90)); im.alpha_composite(g)
    d.rectangle([0, 0, w * S - 1, h * S - 1], outline=(40, 34, 30, 255), width=10 * S)
    d.line([(w * S / 2, 0), (w * S / 2, h * S)], fill=(40, 34, 30, 255), width=6 * S)
    cx, cy = w * S * 0.68, h * S * 0.62
    d.ellipse([cx - 20 * S, cy - 64 * S, cx + 20 * S, cy - 24 * S], fill=(46, 32, 26, 255))
    d.rounded_rectangle([cx - 34 * S, cy - 26 * S, cx + 34 * S, cy + 70 * S], 22 * S, fill=(46, 32, 26, 255))
    d.rectangle([w * S * 0.08, h * S * 0.7, w * S * 0.42, h * S * 0.78], fill=(120, 80, 50, 255))      # desk
    im = im.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1)); im.save(T + 's01_jendela.png')
    chip('ILUSTRASI', GREY, DIM, 22).save(T + 's01_ilus.png')
    chip('DARI ATAS BUKIT', WARM, AMBER, 28).save(T + 's01_bukitc.png')
    chip('JAUH BANGET', WARM, AMBER, 28).save(T + 's01_jauh.png')


def s02():
    tag('kamera zoom periskop', '*200*MP', None, vsize=96).save(T + 's02_200.png')
    # professional camera line drawing
    S = 3; w, h = 420, 300; im = canvas(w * S, h * S); d = ImageDraw.Draw(im); c = A(WARM); lw = 7 * S
    d.rounded_rectangle([20 * S, 80 * S, 400 * S, 280 * S], 30 * S, outline=c, width=lw)
    d.polygon([(140 * S, 80 * S), (170 * S, 36 * S), (260 * S, 36 * S), (290 * S, 80 * S)], outline=c, width=lw)
    d.ellipse([140 * S, 110 * S, 300 * S, 270 * S], outline=c, width=lw); d.ellipse([175 * S, 145 * S, 265 * S, 235 * S], outline=A(AMBER), width=lw)
    d.rounded_rectangle([40 * S, 50 * S, 100 * S, 80 * S], 8 * S, outline=c, width=lw // 2); d.rectangle([330 * S, 100 * S, 370 * S, 120 * S], fill=c)
    im = glow(im.resize((w, h), Image.LANCZOS), 4, 0.8); im.save(T + 's02_pro.png')
    ttl('KAMERA PROFESIONAL', 46, WARM, AMBER, CG, 6).save(T + 's02_prow.png')
    chip('LENSA TAMBAHAN', WARM, BLUE, 30).save(T + 's02_lensa.png')


def s03():
    chip('2,35x  OPTIK', WARM, AMBER, 32, icon=icon('lens', 36, AMBER)).save(T + 's03_235.png')
    # angle-of-view wedges from a lens point (85 mm 28.6 deg, 200 mm 12.3 deg - horizontal FOV for 36 mm width)
    for nm, deg, col in (('s03_cone85', 2 * math.degrees(math.atan(18 / 85.0)), WARM), ('s03_cone200', 2 * math.degrees(math.atan(18 / 200.0)), AMBER)):
        w, h = 900, 700; im = canvas(w, h); d = ImageDraw.Draw(im); a = math.radians(deg / 2)
        p0 = (w / 2, h - 20); L = 660
        p1 = (w / 2 - math.sin(a) * L, h - 20 - math.cos(a) * L); p2 = (w / 2 + math.sin(a) * L, h - 20 - math.cos(a) * L)
        d.polygon([p0, p1, p2], fill=A(col, 46)); d.line([p0, p1], fill=A(col, 220), width=4); d.line([p0, p2], fill=A(col, 220), width=4)
        d.arc([p0[0] - 160, p0[1] - 160, p0[0] + 160, p0[1] + 160], -90 - deg / 2, -90 + deg / 2, fill=A(col), width=4)
        glow(im, 4, 0.9).save(T + nm + '.png')
        lab('%.1f°' % deg, 28, col, CONB, 2, upper=False).save(T + nm + '_deg.png')
    lab('sudut pandang', 26, GREY).save(T + 's03_sudut.png')


def s04():
    chip('TEKAN SETENGAH = FOKUS', WARM, AMBER, 28).save(T + 's04_half.png')
    chip('TEKAN PENUH = JEPRET', WARM, WARM, 28).save(T + 's04_full.png')
    for k, col in ((1, AMBER), (2, WARM)):
        im = canvas(110, 110); d = ImageDraw.Draw(im); d.ellipse([4, 4, 105, 105], fill=A(PLATE, 230), outline=A(col), width=4)
        t = ttl(str(k), 58, col, col, font=CGB); im.alpha_composite(t, ((110 - t.size[0]) // 2, (110 - t.size[1]) // 2 - 2)); im.save(T + 's04_n%d.png' % k)
    # press arrow
    im = canvas(80, 140); d = ImageDraw.Draw(im); d.line([(40, 0), (40, 100)], fill=A(AMBER), width=8); d.polygon([(14, 92), (66, 92), (40, 136)], fill=A(AMBER)); glow(im, 3, 1).save(T + 's04_arrow.png')


def s05():
    w, h = 300, 520
    for k in range(11):
        im = canvas(w, h); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 50, w - 20, h - 20], 34, outline=A(AMBER), width=6); d.rounded_rectangle([w / 2 - 50, 22, w / 2 + 50, 52], 10, fill=A(AMBER))
        fh = (h - 110) * k / 10.0
        if fh > 0: d.rounded_rectangle([42, h - 42 - fh, w - 42, h - 42], 20, fill=A(AMBER, 190))
        (glow(im, 5, 0.9) if k else im).save(T + 's05_batt%02d.png' % k)
    lab('mAh', 34, GREY, CON, 2, upper=False).save(T + 's05_mah.png')
    # tripod (line drawing)
    S = 3; w, h = 360, 520; im = canvas(w * S, h * S); d = ImageDraw.Draw(im); c = A(WARM); lw = 7 * S
    d.rounded_rectangle([140 * S, 0, 220 * S, 60 * S], 12 * S, outline=c, width=lw); d.line([(180 * S, 60 * S), (180 * S, 200 * S)], fill=c, width=lw)
    for x in (20, 180, 340): d.line([(180 * S, 200 * S), (x * S, 510 * S)], fill=c, width=lw)
    d.line([(110 * S, 330 * S), (250 * S, 330 * S)], fill=A(WARM, 120), width=lw // 2)
    glow(im.resize((w, h), Image.LANCZOS), 4, 0.8).save(T + 's05_tripod.png')
    chip('LUBANG TRIPOD', WARM, AMBER, 28).save(T + 's05_lubang.png')
    chip('BATERAI SENDIRI', WARM, AMBER, 28, icon=icon('bolt', 30, AMBER)).save(T + 's05_sendiri.png')


def s06():
    for nm, col in (('s06_bar_g', (92, 86, 80)), ('s06_bar_a', AMBER)):
        im = canvas(120, 1000); d = ImageDraw.Draw(im); a = lin(120, 1000, [(0, tuple(min(255, v + 30) for v in col)), (1, tuple(int(v * 0.7) for v in col))], ang=0)
        g = arr2img(a); g.putalpha(rrmask(120, 1000, 14)); im.alpha_composite(g); im.save(T + nm + '.png')
    for k, t in enumerate(('HP A', 'HP B', 'HP C', 'HP D', 'HP INI')):
        lab(t, 26, AMBER if k == 4 else GREY, CONB, 2).save(T + 's06_l%d.png' % k)
    im = canvas(280, 280); d = ImageDraw.Draw(im); d.ellipse([6, 6, 274, 274], fill=A(PLATE, 230), outline=A(AMBER), width=6)
    t = ttl('#1', 96, AMBER, AMBER, font=CGB); im.alpha_composite(t, ((280 - t.size[0]) // 2, 54)); u = lab('zoom', 28, WARM, CONB, 6); im.alpha_composite(u, ((280 - u.size[0]) // 2, 176))
    glow(im, 6, 0.8).save(T + 's06_no1.png')
    chip('TES PHONEARENA', WARM, DIM, 26).save(T + 's06_src.png')
    lab('skor zoom', 26, GREY).save(T + 's06_axis.png')
    hairline(900, WARM, 140, 3, False).save(T + 's06_base.png')


def s07():
    for nm, big, sub, col in (('s07_main', '*50*MP', 'UTAMA', AMBER), ('s07_wide', '*50*MP', 'SUDUT LEBAR', AMBER), ('s07_front', '*50*MP', 'DEPAN', AMBER)):
        tag(sub, big, None, vsize=64).save(T + nm + '.png')
    ttl('*50* · *50* · *50*', 120, WARM, AMBER, CG, 4).save(T + 's07_triple.png')
    lab('megapiksel', 28, GREY).save(T + 's07_mp.png')


def s08():
    # film strip of skyline frames (vertical, scrolls)
    fw, fh = 300, 200; n = 14; im = canvas(fw + 80, n * (fh + 20)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, fw + 79, n * (fh + 20)], fill=A((16, 14, 12), 240))
    src = Image.open(SKY).convert('RGB')
    for k in range(n):
        y = k * (fh + 20) + 10; cx = 0.36 + 0.02 * k
        fr = src.crop((int(cx * src.width - 600), int(0.62 * src.height), int(cx * src.width + 600), int(0.62 * src.height + 800))).resize((fw, fh), Image.LANCZOS)
        im.paste(fr, (40, y))
        for j in range(5):
            yy_ = y + j * 42 + 8; d.rounded_rectangle([10, yy_, 28, yy_ + 22], 4, fill=A((60, 54, 48))); d.rounded_rectangle([fw + 52, yy_, fw + 70, yy_ + 22], 4, fill=A((60, 54, 48)))
    im.save(T + 's08_film.png')
    tag('video', '*4K* 120FPS', None, vsize=80).save(T + 's08_4k.png')
    chip('KAMERA UTAMA', WARM, AMBER, 26, icon=icon('check', 28, AMBER)).save(T + 's08_utama.png')
    chip('KAMERA ZOOM', WARM, AMBER, 26, icon=icon('check', 28, AMBER)).save(T + 's08_zoom.png')
    lab('120 frame / detik', 26, GREY, CON, 3, upper=False).save(T + 's08_fps.png')


def s09():
    im = canvas(200, 200); d = ImageDraw.Draw(im); d.ellipse([4, 4, 195, 195], fill=A(PLATE, 230), outline=A(AMBER), width=5)
    im.alpha_composite(icon('bolt', 110, AMBER), (45, 45)); glow(im, 5, 0.8).save(T + 's09_bolt.png')
    ttl('*90* W', 84, WARM, AMBER, CGB).save(T + 's09_90w.png')
    lab('mAh', 40, GREY, CON, 2, upper=False).save(T + 's09_mah.png')
    im = canvas(320, 320); d = ImageDraw.Draw(im); d.ellipse([10, 30, 310, 330 - 20], outline=A(WARM, 200), width=6)
    d.rounded_rectangle([135, 0, 185, 26], 6, fill=A(WARM, 200)); im.save(T + 's09_watch.png')
    lab('menit', 28, GREY).save(T + 's09_menit.png')
    chip('TES PHONEARENA', WARM, DIM, 26).save(T + 's09_src.png')


def s10():
    # pressurised water jet (diagonal streak bundle) + droplets
    w, h = 1300, 260; im = canvas(w, h); d = ImageDraw.Draw(im); rng = np.random.default_rng(5)
    for k in range(70):
        y = h / 2 + rng.normal(0, 14 + 0 * k); x0 = rng.uniform(0, 300); L = rng.uniform(500, 1200)
        d.line([(x0, y), (min(w, x0 + L), y + rng.normal(0, 6))], fill=(220, 236, 255, int(rng.uniform(60, 190))), width=int(rng.uniform(2, 6)))
    glow(im.filter(ImageFilter.GaussianBlur(1.5)), 6, 1.0).save(T + 's10_jet.png')
    for k, r in enumerate((10, 16, 24)):
        im = canvas(r * 2 + 12, r * 2 + 12); d = ImageDraw.Draw(im)
        d.ellipse([6, 6, 6 + 2 * r, 6 + 2 * r], fill=(200, 222, 255, 120), outline=(240, 248, 255, 220), width=2)
        d.ellipse([6 + r * 0.4, 6 + r * 0.35, 6 + r * 0.8, 6 + r * 0.75], fill=(255, 255, 255, 230)); im.save(T + 's10_drop%d.png' % k)
    for nm, t in (('s10_ip68', 'IP68'), ('s10_ip69', 'IP69')):
        V = ttl(t, 100, WARM, AMBER, CGB); w_, h_ = V.size[0] + 80, V.size[1] + 40
        im = plate(w_, h_, BLUE); im.alpha_composite(V, (30 + 40, 30 + 20)); im.save(T + nm + '.png')
    chip('SEMPROTAN BERTEKANAN', WARM, BLUE, 28, icon=icon('drop', 30, (150, 190, 255))).save(T + 's10_semprot.png')
    im = canvas(120, 120); im.alpha_composite(icon('drop', 120, (150, 190, 255))); im.save(T + 's10_dropi.png')


def s11():
    im = canvas(1000, 40); d = ImageDraw.Draw(im); d.line([(0, 20), (1000, 20)], fill=A(WARM, 150), width=3)
    for k in range(40): d.line([(k * 26, 23), (k * 26 - 12, 38)], fill=A(WARM, 60), width=2)
    im.save(T + 's11_lantai.png')
    chip('ANAK 2 TAHUN', WARM, AMBER, 28).save(T + 's11_anak.png')
    chip('REVIEWER ANDROID CENTRAL', WARM, DIM, 24).save(T + 's11_src.png')
    chip('KACA TETAP AMAN', WARM, AMBER, 30, icon=icon('check', 32, AMBER)).save(T + 's11_aman.png')
    im = canvas(260, 90); d = ImageDraw.Draw(im)
    for k, (x0, x1) in enumerate(((10, 70), (190, 250))): d.line([(x0 + 30, 70), (x0 if k == 0 else x1, 20)], fill=A(AMBER, 200), width=5)
    d.line([(130, 70), (130, 8)], fill=A(AMBER, 200), width=5); glow(im, 3, 1).save(T + 's11_hit.png')
    lab('lemparan', 26, GREY).save(T + 's11_lemp.png')


def s12():
    chip('200 MM', WARM, WARM, 26).save(T + 's12_200.png')
    chip('1.600 MM', WARM, RED, 26).save(T + 's12_1600.png')
    im = canvas(560, 200); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 8, 551, 191], 18, outline=A(RED), width=6)
    t = ttl('KEBABLASAN', 64, RED, RED, CGB, 3); im.alpha_composite(t, ((560 - t.size[0]) // 2, (200 - t.size[1]) // 2))
    im.rotate(-7, expand=True, resample=Image.BICUBIC).save(T + 's12_stamp.png')
    # thermometer: tube + bulb, fill (cropped in Fusion)
    w, h = 140, 560; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([45, 10, 95, 450], 25, outline=A(WARM, 220), width=5); d.ellipse([20, 420, 120, 520], outline=A(WARM, 220), width=5)
    for k in range(8): d.line([(100, 60 + k * 50), (118, 60 + k * 50)], fill=A(WARM, 140), width=3)
    im.save(T + 's12_thermo.png')
    im = canvas(w, h); d = ImageDraw.Draw(im); d.rounded_rectangle([57, 30, 83, 470], 13, fill=A(RED)); d.ellipse([32, 432, 108, 508], fill=A(RED)); glow(im, 6, 0.9).save(T + 's12_thermo_fill.png')
    # performance graph: axes + falling line (wiped from the left)
    w, h = 700, 380; im = canvas(w, h); d = ImageDraw.Draw(im)
    d.line([(40, 10), (40, h - 40), (w - 10, h - 40)], fill=A(WARM, 150), width=3)
    pts = [(40 + k * 22, min(h - 60, 70 + (0 if k < 9 else (k - 9) ** 1.35 * 10) + 6 * math.sin(k))) for k in range(30)]
    d.line(pts, fill=A(RED), width=7, joint='curve'); glow(im, 4, 0.9).save(T + 's12_graph.png')
    lab('performa', 24, GREY).save(T + 's12_perf.png'); lab('waktu / suhu', 24, GREY).save(T + 's12_time.png')
    chip('PERFORMA TURUN', WARM, RED, 28, icon=icon('warn', 30, RED)).save(T + 's12_turun.png')


def s13():
    for nm, fillc, out in (('s13_on_r', RED, RED), ('s13_on_w', WARM, WARM), ('s13_off', None, (90, 84, 78))):
        im = canvas(104, 104); d = ImageDraw.Draw(im); d.rounded_rectangle([6, 6, 97, 97], 14, fill=A(fillc, 200) if fillc else None, outline=A(out), width=4)
        (glow(im, 4, 0.9) if fillc else im).save(T + nm + '.png')
    lab('HP INI', 30, RED, CONB, 3).save(T + 's13_hpini.png'); lab('PESAING', 30, WARM, CONB, 3).save(T + 's13_pesaing.png')
    ttl('*4* TAHUN', 60, WARM, RED, CGB).save(T + 's13_4.png'); ttl('*7* TAHUN', 60, WARM, WARM, CGB).save(T + 's13_7.png')
    im = canvas(110, 110); im.alpha_composite(icon('android', 110, (150, 200, 120))); im.save(T + 's13_android.png')
    lab('jaminan update android', 26, GREY).save(T + 's13_lab.png')


def s14():
    tag('harga hp', 'Rp', '16/512 GB  ·  RESMI DI INDONESIA', vsize=60, w=820).save(T + 's14_plate.png')


def s15():
    tag('lensa tambahan', 'Rp*2.999.000*', 'TELEPHOTO EXTENDER 2,35x', vsize=70, accent=BLUE).save(T + 's15_lensa.png')
    tag('grip kamera', 'Rp*1.599.000*', 'TOMBOL 2 TAHAP · 2.300 MAH', vsize=70).save(T + 's15_grip.png')
    ttl('+', 110, AMBER, AMBER, CG).save(T + 's15_plus.png')


def s16():
    ttl('vivo X300 Pro', 124, WARM, AMBER, CG, 2, maxw=960).save(T + 's16_nama.png')
    lab('TELEPHOTO EXTENDER KIT  ·  ZEISS', 30, (190, 205, 255), CONB, 5).save(T + 's16_kit.png')
    chip('RESMI DI INDONESIA  ·  20 NOV 2025', WARM, AMBER, 30).save(T + 's16_rilis.png')


def s17():
    tag('satu set lengkap', '≈ Rp*23,6* JUTA', 'HP + LENSA + GRIP', vsize=76).save(T + 's17_set.png')
    S = 3; w, h = 420, 300; im = canvas(w * S, h * S); d = ImageDraw.Draw(im); c = A(WARM); lw = 7 * S
    # mirrorless camera, front view: flat body, grip on the left, centred lens mount, small top dials
    d.rounded_rectangle([20 * S, 70 * S, 400 * S, 260 * S], 26 * S, outline=c, width=lw)
    d.rounded_rectangle([20 * S, 70 * S, 110 * S, 260 * S], 26 * S, outline=c, width=lw // 2)
    d.rectangle([150 * S, 40 * S, 250 * S, 70 * S], outline=c, width=lw // 2)
    d.rounded_rectangle([300 * S, 52 * S, 350 * S, 70 * S], 6 * S, fill=c)
    d.ellipse([170 * S, 95 * S, 330 * S, 255 * S], outline=c, width=lw); d.ellipse([205 * S, 130 * S, 295 * S, 220 * S], outline=A(AMBER), width=lw // 2)
    glow(im.resize((w, h), Image.LANCZOS), 4, 0.8).save(T + 's17_cam.png')
    ttl('KAMERA BENERAN', 46, WARM, AMBER, CG, 5).save(T + 's17_camw.png')
    ttl('≈', 150, AMBER, AMBER, CG).save(T + 's17_approx.png')


SECTIONS = ['base', 'iris', 'sky', 'caps'] + ['s%02d' % k for k in range(1, 18)]

if __name__ == '__main__':
    todo = sys.argv[1:] or SECTIONS
    for sct in todo:
        if sct in globals(): globals()[sct](); print(sct, 'ok')
