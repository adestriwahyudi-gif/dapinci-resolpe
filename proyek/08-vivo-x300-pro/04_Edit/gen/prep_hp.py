# prep_hp.py - procedural vivo X300 Pro textures + the Telephoto Extender Kit (lens and grip) for Video 4.
# Sizes: phone 161.98 x 75.48 x 7.99 mm (GSMArena / vivo). Design read from the Commons reference photos in
# 03_Aset/referensi (reference only, never shown): flat satin-glass back, very large round camera module centred near the
# top (about 58 mm), four lens openings inside a black glass disc (top-left = periscope with a square prism window), a
# vertical two-LED flash pill top-left, flat metal frame, flat screen with a centred punch hole. The extender is a black
# tube with a blue ring and a large coated front element on an adapter ring over the module; the grip is a camera-style
# handle on the bottom end (landscape) with a two-stage shutter, a red record button and a tripod thread underneath.
# The vivo wordmark and the ZEISS badge only exist on the *_logo textures (used from scene 16).
#   python prep_hp.py [body scr ext grip]
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *

PW_MM, PH_MM, T_MM, R_MM = 75.48, 161.98, 7.99, 8.5
TW = 1000; TH = int(round(TW * PH_MM / PW_MM))         # 2146
K = TW / PW_MM                                          # 13.25 px per mm
R = int(R_MM * K)
BZ = int(1.6 * K)                                       # screen bezel
SW, SH = TW - 2 * BZ, TH - 2 * BZ; SR = R - BZ
MOD = dict(cx=500, cy=int(40 * K), d=int(58 * K))       # camera module (as seen from behind)
LENS = {'tele': (-148, -151), 'main': (148, -151), 'wide': (-148, 151), 'aux': (148, 151)}   # seen from behind: tele top-left
FLASH = (int(8 * K), int(12 * K))
BACK = (206, 194, 176); BACK_D = (178, 166, 148); FRAME = (176, 170, 160); FRAME_L = (214, 208, 198)
WARM = (242, 238, 230); AMBER = (255, 178, 60); BLUE = (61, 123, 255); RED = (232, 72, 60)
CG = WF + 'GOTHIC.TTF'; CGB = WF + 'GOTHICB.TTF'; CON = 'consolas'; CONB = 'consolas_b'
S2 = 2


def edge_hl(im, m, s=1, strength=0.55, col=(240, 236, 228)):
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(7 * s + (1 - (7 * s) % 2))))
    hl = fill(im.size, col); hl.putalpha(edge.point(lambda v: int(v * strength)))
    return Image.alpha_composite(im, hl)


def noise_img(w, h, amp, seed=0):
    rng = np.random.default_rng(seed); return rng.normal(0, amp, (h, w, 1)).astype(np.float32)


# ------------------------------------------------------------------ phone body
def front():
    s = S2; m = rrmask(TW * s, TH * s, R * s)
    im = fill((TW * s, TH * s), FRAME); d = ImageDraw.Draw(im)
    i = int(0.45 * K * s); d.rounded_rectangle([i, i, TW * s - i, TH * s - i], (R - 6) * s, fill=(6, 6, 7))
    d.rounded_rectangle([BZ * s, BZ * s, (TW - BZ) * s, (TH - BZ) * s], SR * s, fill=(1, 1, 2))
    im = edge_hl(im, m, s, 0.5); im.putalpha(m)
    return im.resize((TW, TH), Image.LANCZOS)


def front_glass():
    """over the screen: punch hole + faint diagonal sheen (always on top of the screen content)"""
    s = S2; im = Image.new('RGBA', (TW * s, TH * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, r = 500, BZ + int(4.4 * K), int(1.5 * K)
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=(0, 0, 0, 255))
    d.ellipse([(cx - r * 0.45) * s, (cy - r * 0.45) * s, (cx + r * 0.45) * s, (cy + r * 0.45) * s], fill=(24, 30, 52, 255))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).polygon([(0.55 * TW * s, 0), (0.95 * TW * s, 0), (0.25 * TW * s, TH * s), (-0.15 * TW * s, TH * s)], fill=13)
    sh = ImageChops.multiply(sh, rrmask(TW * s, TH * s, SR * s, box=[BZ * s, BZ * s, (TW - BZ) * s, (TH - BZ) * s]))
    g = fill(im.size, (255, 255, 255)); g.putalpha(sh)
    return Image.alpha_composite(im, g).resize((TW, TH), Image.LANCZOS)


def back(logo=False):
    s = S2; W_, H_ = TW * s, TH * s; m = rrmask(W_, H_, R * s)
    a = lin(W_, H_, [(0, BACK + (255,)), (0.55, tuple(int(v * 0.97) for v in BACK) + (255,)), (1, BACK_D + (255,))], ang=80)
    a[..., :3] += noise_img(W_, H_, 1.6, 3)
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    sheen = np.exp(-(((xx * 0.55 + yy * 0.45) / (W_ * 0.55 + H_ * 0.45) - 0.42) / 0.09) ** 2) * 16
    a[..., :3] += sheen[..., None]
    im = arr2img(a)
    # module seat shadow (seen when the raised planes are edge-on) + flash pill
    cx, cy, dm = MOD['cx'] * s, MOD['cy'] * s, MOD['d'] * s
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).ellipse([cx - dm / 2 - 6 * s, cy - dm / 2 - 6 * s, cx + dm / 2 + 6 * s, cy + dm / 2 + 6 * s], fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(14 * s)); dk = fill(im.size, (40, 30, 20)); dk.putalpha(sh); im = Image.alpha_composite(im, dk)
    d = ImageDraw.Draw(im); fx, fy = FLASH; pw, ph = int(4.2 * K), int(10 * K)
    d.rounded_rectangle([(fx - pw / 2) * s, (fy - ph / 2) * s, (fx + pw / 2) * s, (fy + ph / 2) * s], pw * s // 2, fill=(150, 144, 134))
    for k in (-1, 1):
        ly = fy + k * ph * 0.22; r_ = pw * 0.32
        d.ellipse([(fx - r_) * s, (ly - r_) * s, (fx + r_) * s, (ly + r_) * s], fill=(246, 238, 214))
    if logo:
        f = F(CG, 92 * s); t = 'vivo'
        tw = text_size(t, f, 6 * s); draw_text(d, ((W_ - tw) / 2, 1690 * s), t, f, (122, 112, 98), 6 * s)
    im = edge_hl(im, m, s, 0.6); im.putalpha(m)
    return im.resize((TW, TH), Image.LANCZOS)


def lens_img(rad, s=2, tint=(30, 36, 70)):
    S = int(rad * 2 * s); im = Image.new('RGBA', (S + 8, S + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2 + 4
    d.ellipse([4, 4, S + 4, S + 4], fill=(60, 60, 64)); d.ellipse([4 + 4 * s, 4 + 4 * s, S + 4 - 4 * s, S + 4 - 4 * s], fill=(10, 10, 12))
    for rr, col in ((0.74, (20, 22, 28)), (0.55, (8, 10, 18)), (0.34, tint), (0.15, (4, 4, 8))):
        r_ = rad * s * rr; d.ellipse([c - r_, c - r_, c + r_, c + r_], fill=col)
    d.ellipse([c - rad * s * 0.42, c - rad * s * 0.48, c - rad * s * 0.18, c - rad * s * 0.26], fill=(170, 180, 230, 190))
    d.ellipse([c + rad * s * 0.14, c + rad * s * 0.18, c + rad * s * 0.24, c + rad * s * 0.28], fill=(140, 100, 190, 150))
    return im.resize((S // s + 4, S // s + 4), Image.LANCZOS)


def cam_cap(logo=False):
    """raised module top (square texture, disc fills it), seen from behind"""
    D = MOD['d']; s = 2; S = D * s; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); c = S / 2
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(xx - c, yy - c) / (S / 2.0)
    a = np.zeros((S, S, 4), np.float32)
    ring = (r > 0.925) & (r <= 1.0)
    ang = np.arctan2(yy - c, xx - c)
    lit = 0.5 + 0.5 * np.cos(ang + 2.3)                         # bevel light from top-left
    for ch, v in enumerate(FRAME_L): a[..., ch] = np.where(ring, v * (0.62 + 0.45 * lit), 0)
    glass = r <= 0.925
    g = 14 + 10 * (1 - r)
    for ch in range(3): a[..., ch] = np.where(glass, g, a[..., ch])
    a[..., 3] = np.where(r <= 1.0, 255, 0)
    refl = np.exp(-((r - 0.74) / 0.05) ** 2) * np.clip(np.cos(ang + 2.4), 0, 1) ** 3 * 34 * glass
    a[..., :3] += refl[..., None]
    im = arr2img(a); d = ImageDraw.Draw(im)
    d.ellipse([S * 0.0375, S * 0.0375, S - S * 0.0375, S - S * 0.0375], outline=(90, 86, 80, 255), width=2 * s)
    for name, (dx, dy) in LENS.items():
        lx, ly = c + dx * s, c + dy * s; rr = 104 * s
        d.ellipse([lx - rr, ly - rr, lx + rr, ly + rr], fill=(9, 9, 11, 255), outline=(120, 116, 110, 255), width=2 * s)
        for k in range(4):     # fine tick marks on the ring (like the reference)
            t = k * math.pi / 2 + math.pi / 4; d.line([(lx + math.cos(t) * (rr - 6 * s), ly + math.sin(t) * (rr - 6 * s)), (lx + math.cos(t) * rr, ly + math.sin(t) * rr)], fill=(150, 146, 140, 255), width=2 * s)
        if name == 'tele':
            q = 66 * s; d.rounded_rectangle([lx - q, ly - q, lx + q, ly + q], 10 * s, fill=(22, 24, 30, 255), outline=(90, 92, 100, 255), width=2 * s)
            d.rounded_rectangle([lx - q * 0.62, ly - q * 0.62, lx + q * 0.62, ly + q * 0.62], 6 * s, fill=(12, 14, 26, 255))
            d.ellipse([lx - q * 0.5, ly - q * 0.55, lx - q * 0.15, ly - q * 0.25], fill=(150, 160, 220, 170))
        else:
            L = lens_img({'main': 84, 'wide': 74, 'aux': 54}[name], s)
            im.alpha_composite(L, (int(lx - L.size[0] / 2), int(ly - L.size[1] / 2)))
    d.ellipse([c - 7 * s, c + 70 * s, c + 7 * s, c + 84 * s], fill=(40, 40, 46, 255))       # laser AF dot
    if logo:
        bw, bh = 74 * s, 50 * s; d.rectangle([c - bw / 2, c - bh / 2 - 8 * s, c + bw / 2, c + bh / 2 - 8 * s], fill=(18, 64, 196, 255))
        f = F(CGB, 15 * s); t = 'ZEISS'; tw = text_size(t, f, 1 * s); draw_text(d, (c - tw / 2, c - 18 * s), t, f, (255, 255, 255, 255), 1 * s)
        f2 = F(CG, 22 * s); d.text((c, c + 44 * s), 'T*', font=f2, fill=(226, 64, 52, 255), anchor='mm')
    return im.resize((D, D), Image.LANCZOS)


def cam_rim():
    D = MOD['d']; s = 2; im = Image.new('RGBA', (D * s, D * s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([0, 0, D * s - 1, D * s - 1], fill=FRAME + (255,))
    return im.resize((D, D), Image.LANCZOS)


def frame_tex():
    im = fill((TW, TH), FRAME); im.putalpha(rrmask(TW, TH, R)); return im


def strip(w, h, col, items, horiz=False):
    a = lin(w, h, [(0, tuple(max(0, v - 26) for v in col)), (0.5, tuple(min(255, v + 34) for v in col)), (1, tuple(max(0, v - 30) for v in col))],
            ang=0 if not horiz else 90)
    im = arr2img(a); d = ImageDraw.Draw(im); L = h if not horiz else w
    for kind, pf, sz in items:
        c = pf * L
        if kind == 'btn':
            d.rounded_rectangle([w * 0.18, c - sz / 2, w * 0.82, c + sz / 2], 12, fill=tuple(min(255, v + 22) for v in col), outline=tuple(max(0, v - 40) for v in col), width=2)
        elif kind == 'usb':
            d.rounded_rectangle([c - sz / 2, h * 0.24, c + sz / 2, h * 0.76], 14, fill=(10, 10, 12))
        elif kind == 'holes':
            for k in range(6): d.ellipse([c + k * 18 - 5, h / 2 - 5, c + k * 18 + 5, h / 2 + 5], fill=(30, 28, 26))
        elif kind == 'dot':
            d.ellipse([c - sz / 2, h / 2 - sz / 2, c + sz / 2, h / 2 + sz / 2], fill=(30, 28, 26))
    return im


# ------------------------------------------------------------------ screens (own camera-app design, no real logos)
ICONS = [((52, 120, 246), 'phone'), ((46, 184, 92), 'msg'), ((240, 72, 92), 'cam'), ((255, 170, 40), 'gal'), ((120, 128, 140), 'set'),
         ((235, 60, 60), 'play'), ((60, 170, 120), 'map'), ((250, 110, 40), 'music'), ((70, 140, 255), 'mail'), ((130, 90, 230), 'cal'),
         ((40, 40, 46), 'clock'), ((250, 200, 60), 'note')]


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


def app_icon(col, kind, s=150):
    S = s * 2; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = lin(S, S, [(0, tuple(min(255, v + 30) for v in col)), (1, tuple(max(0, v - 20) for v in col))], ang=70)
    g = arr2img(a); g.putalpha(rrmask(S, S, int(S * 0.32))); im.alpha_composite(g)
    glyph(d, kind, S / 2, S / 2, S)
    return im.resize((s, s), Image.LANCZOS)


def status(d, w, y=40, col=(245, 240, 232)):
    d.text((70, y), '10:39', font=F('segoe_sb', 38), fill=col)
    for k in range(4): d.rectangle([w - 210 + k * 13, y + 26 - k * 6, w - 203 + k * 13, y + 33], fill=col)
    d.rounded_rectangle([w - 140, y + 6, w - 86, y + 33], 7, outline=col, width=3); d.rectangle([w - 135, y + 11, w - 100, y + 28], fill=col)


def sky_crop(w, h, cx=0.5, cy=0.62, zoom=1.0):
    """cover-fit crop of the golden skyline photo (CC0) around (cx, cy) (fractions), zoom >= 1"""
    im = Image.open(P_ROOT + '03_Aset/foto/skyline_golden_chuttersnap_cc0.jpg').convert('RGB')
    W0, H0 = im.size; ar = w / float(h)
    ch = H0 / zoom; cw = ch * ar
    if cw > W0 / zoom: cw = W0 / zoom; ch = cw / ar
    x0 = min(max(cx * W0 - cw / 2, 0), W0 - cw); y0 = min(max(cy * H0 - ch / 2, 0), H0 - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((int(w), int(h)), Image.LANCZOS).convert('RGBA')


def scr_mask(im):
    im = im.convert('RGBA'); im.putalpha(ImageChops.multiply(im.getchannel('A'), rrmask(SW, SH, SR))); return im


def wallpaper():
    a = lin(SW, SH, [(0, (36, 22, 40)), (0.45, (150, 74, 48)), (0.62, (236, 150, 70)), (0.8, (90, 46, 40)), (1, (18, 12, 14))], ang=90)
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    sun = np.exp(-(((xx - SW * 0.62) / 160) ** 2 + ((yy - SH * 0.6) / 160) ** 2)) * 90
    a[..., 0] += sun; a[..., 1] += sun * 0.75; a[..., 2] += sun * 0.4
    for k, (amp, base, col) in enumerate(((60, 0.68, (60, 30, 36)), (80, 0.76, (34, 18, 24)), (50, 0.86, (16, 10, 12)))):
        ridge = SH * base + np.sin(xx / SW * math.pi * (1.3 + k * 0.6) + k) * amp
        m = yy > ridge
        for ch in range(3): a[..., ch] = np.where(m, col[ch], a[..., ch])
    return arr2img(a)


def home():
    im = wallpaper(); d = ImageDraw.Draw(im); status(d, SW)
    d.text((SW / 2, 380), '10:39', font=F(CG, 230), fill=WARM, anchor='mm')
    d.text((SW / 2, 540), 'Kamis, 4 Desember', font=F(CG, 50), fill=(250, 232, 210), anchor='mm')
    for row in range(2):
        for cc in range(4):
            col, kind = ICONS[(row * 4 + cc) % len(ICONS)]; ic = app_icon(col, kind, 150); im.alpha_composite(ic, (int(95 + cc * 210), 1300 + row * 250))
    d.rounded_rectangle([60, SH - 290, SW - 60, SH - 90], 90, fill=(255, 255, 255, 40))
    for i in range(4):
        col, kind = ICONS[8 + i]; ic = app_icon(col, kind, 140); im.alpha_composite(ic, (int(110 + i * 205), SH - 260))
    return scr_mask(im)


def cam_ui(mode='FOTO', zoom='3.7', tele=False, rec=False, zoomsky=1.0, sky=(0.5, 0.66)):
    im = fill((SW, SH), (0, 0, 0)); d = ImageDraw.Draw(im)
    pv = sky_crop(SW, int(SW * 4 / 3), sky[0], sky[1], zoomsky); y0 = 330; im.alpha_composite(pv, (0, y0))
    status(d, SW, 36)
    # top icons (flash, hdr, settings) as simple glyphs
    for k, t in enumerate(('⚡', 'HDR', '…')):
        d.text((150 + k * 330, 190), t, font=F('segsym' if k != 1 else CONB, 46), fill=WARM, anchor='mm')
    # grid lines + level
    for k in (1, 2):
        d.line([(SW * k / 3, y0), (SW * k / 3, y0 + pv.size[1])], fill=(255, 255, 255, 60), width=2)
        d.line([(0, y0 + pv.size[1] * k / 3), (SW, y0 + pv.size[1] * k / 3)], fill=(255, 255, 255, 60), width=2)
    zy = y0 + pv.size[1] - 110
    pills = ['0.6', '1', '3.7', '10'] if not tele else ['85', '200', '400', '800']
    d.rounded_rectangle([SW / 2 - 300, zy - 50, SW / 2 + 300, zy + 50], 50, fill=(0, 0, 0, 120))
    for k, p in enumerate(pills):
        x = SW / 2 - 225 + k * 150; on = (p == zoom)
        if on: d.ellipse([x - 46, zy - 46, x + 46, zy + 46], fill=(30, 30, 30, 200))
        d.text((x, zy), p + ('x' if on and not tele else ''), font=F(CGB if on else CG, 40 if on else 34), fill=AMBER if on else WARM, anchor='mm')
    if tele:
        d.rounded_rectangle([SW / 2 - 190, y0 + 40, SW / 2 + 190, y0 + 110], 35, fill=(0, 0, 0, 140))
        d.text((SW / 2, y0 + 75), 'TELE EXTENDER', font=F(CGB, 34), fill=AMBER, anchor='mm')
    if rec:
        d.rounded_rectangle([SW / 2 - 170, y0 + 40, SW / 2 + 170, y0 + 112], 36, fill=(0, 0, 0, 150))
        d.ellipse([SW / 2 - 140, y0 + 60, SW / 2 - 108, y0 + 92], fill=RED)
        d.rounded_rectangle([SW - 230, 160, SW - 60, 230], 14, outline=WARM, width=3); d.text((SW - 145, 195), '4K 120', font=F(CONB, 36), fill=WARM, anchor='mm')
    modes = ['MALAM', 'POTRET', 'FOTO', 'VIDEO', 'PRO']
    my = y0 + pv.size[1] + 90
    for k, m_ in enumerate(modes):
        x = SW / 2 + (k - modes.index(mode)) * 210
        d.text((x, my), m_, font=F(CGB if m_ == mode else CG, 36), fill=AMBER if m_ == mode else (210, 204, 196), anchor='mm')
    by = SH - 260
    if rec:
        d.ellipse([SW / 2 - 92, by - 92, SW / 2 + 92, by + 92], outline=WARM, width=8); d.rounded_rectangle([SW / 2 - 36, by - 36, SW / 2 + 36, by + 36], 12, fill=RED)
    else:
        d.ellipse([SW / 2 - 92, by - 92, SW / 2 + 92, by + 92], outline=WARM, width=8); d.ellipse([SW / 2 - 72, by - 72, SW / 2 + 72, by + 72], fill=WARM)
    th = sky_crop(110, 110, 0.4, 0.7, 2.0); th.putalpha(rrmask(110, 110, 22)); im.alpha_composite(th, (150, by - 55))
    d.ellipse([SW - 260, by - 55, SW - 150, by + 55], fill=(40, 40, 40, 220)); d.arc([SW - 240, by - 35, SW - 170, by + 35], 30, 330, fill=WARM, width=5)
    return scr_mask(im)


def charge(k):
    """charging screen, ring filled k/10 (percent drawn live in Fusion)"""
    s = 2; im = fill((SW * s, SH * s), (8, 7, 6)); d = ImageDraw.Draw(im)
    cx, cy, r = SW * s / 2, 900 * s, 330 * s
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(48, 44, 40), width=26 * s)
    if k: d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 36 * k, fill=AMBER, width=26 * s)
    d.polygon([(cx + 30 * s, cy - 520 * s), (cx - 50 * s, cy - 420 * s), (cx + 0, cy - 420 * s), (cx - 30 * s, cy - 340 * s), (cx + 50 * s, cy - 450 * s), (cx + 0, cy - 450 * s)], fill=AMBER)
    d.text((cx, cy + 520 * s), 'Mengisi daya cepat', font=F(CG, 44 * s), fill=(220, 212, 200), anchor='mm')
    return scr_mask(im.resize((SW, SH), Image.LANCZOS))


def black():
    return scr_mask(fill((SW, SH), (0, 0, 0)))


# ------------------------------------------------------------------ extender lens (tube faces are shaded in gaya)
def tube_tex(kind):
    w, h = 64, 512
    if kind == 'ring':        # adapter ring: gunmetal with knurling
        a = lin(w, h, [(0, (70, 70, 74)), (1, (52, 52, 56))], ang=90); im = arr2img(a); d = ImageDraw.Draw(im)
        for x in (10, 30, 50): d.line([(x, 0), (x, h)], fill=(30, 30, 33), width=6)
        d.rectangle([0, 0, w, 18], fill=(150, 148, 144)); return im
    a = lin(w, h, [(0, (26, 26, 28)), (1, (16, 16, 18))], ang=90); a[..., :3] += noise_img(w, h, 1.5, 9); im = arr2img(a); d = ImageDraw.Draw(im)
    if kind == 'tube':        # body: matte black, blue T* ring band, thin silver line
        d.rectangle([0, int(h * 0.70), w, int(h * 0.76)], fill=BLUE); d.rectangle([0, int(h * 0.30), w, int(h * 0.305)], fill=(120, 118, 114))
    else:                     # front barrel: ribbed grip, silver front edge
        for k in range(22): y = int(h * 0.12 + k * h * 0.032); d.rectangle([0, y, w, y + 6], fill=(8, 8, 9))
        d.rectangle([0, h - 26, w, h], fill=(168, 166, 160))
    return im


def ext_front():
    S = 1000; s = 1; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
    d.ellipse([0, 0, S - 1, S - 1], fill=(20, 20, 22)); d.ellipse([40, 40, S - 41, S - 41], fill=(36, 36, 40))
    d.ellipse([70, 70, S - 71, S - 71], fill=(6, 6, 10))
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(xx - c, yy - c) / (S / 2 - 70)
    a = np.zeros((S, S, 4), np.float32); ang = np.arctan2(yy - c, xx - c)
    coat = np.clip(np.cos(ang * 2 + 0.8), 0, 1) ** 4
    a[..., 0] = 60 * coat + 30 * np.exp(-((r - 0.55) / 0.08) ** 2); a[..., 1] = 30 * coat + 60 * np.exp(-((r - 0.3) / 0.06) ** 2)
    a[..., 2] = 150 * coat + 80 * np.exp(-((r - 0.55) / 0.12) ** 2); a[..., 3] = np.where(r < 1, 200 * (0.4 + 0.6 * coat), 0)
    im.alpha_composite(arr2img(a))
    for rr in (0.92, 0.7, 0.42): q = (S / 2 - 70) * rr; d.ellipse([c - q, c - q, c + q, c + q], outline=(70, 70, 90, 140), width=3)
    d.ellipse([c - 260, c - 300, c - 120, c - 190], fill=(210, 220, 255, 110))
    return im


def disc(col, S=512, hole=0.0):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([0, 0, S - 1, S - 1], fill=col + (255,))
    if hole: q = S / 2 * hole; d.ellipse([S / 2 - q, S / 2 - q, S / 2 + q, S / 2 + q], fill=(0, 0, 0, 0))
    return im


def ring_face():
    """adapter ring face (annulus) over the module, seen from behind"""
    S = 1000; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=(64, 64, 68)); d.ellipse([18, 18, S - 19, S - 19], outline=(150, 148, 144), width=6)
    q = S / 2 * 0.86; d.ellipse([S / 2 - q, S / 2 - q, S / 2 + q, S / 2 + q], fill=(0, 0, 0, 0))
    return im


# ------------------------------------------------------------------ grip (camera handle, landscape on the phone's bottom end)
GW_MM, GH_MM, GT_MM, GR_MM = 78.0, 42.0, 36.0, 9.0
GK = 10.0                                    # px per mm on grip textures
GUN = (74, 74, 78); GUN_L = (118, 118, 124)


def grip_face(kind):
    w, h = int(GW_MM * GK), int(GH_MM * GK); s = 2; m = rrmask(w * s, h * s, GR_MM * GK * s)
    if kind == 'back':      # subject side: pebbled leather with a metal rim
        a = lin(w * s, h * s, [(0, (36, 32, 30)), (1, (22, 20, 19))], ang=90); a[..., :3] += noise_img(w * s, h * s, 5, 4)
        im = arr2img(a).filter(ImageFilter.GaussianBlur(1.2)); im = edge_hl(im, m, s, 0.9, GUN_L)
    else:                   # user side: brushed gunmetal, small Fn button
        a = lin(w * s, h * s, [(0, GUN_L), (0.5, GUN), (1, (58, 58, 62))], ang=90); a[..., :3] += noise_img(w * s, h * s, 2, 5)
        im = arr2img(a); d = ImageDraw.Draw(im)
        d.ellipse([w * s * 0.78, h * s * 0.36, w * s * 0.88, h * s * 0.36 + w * s * 0.1], fill=(50, 50, 54), outline=(150, 150, 156), width=3 * s)
        im = edge_hl(im, m, s, 0.7)
    im.putalpha(m); return im.resize((w, h), Image.LANCZOS)


def grip_frame():
    w, h = int(GW_MM * GK), int(GH_MM * GK); im = fill((w, h), GUN); im.putalpha(rrmask(w, h, GR_MM * GK)); return im


def grip_strip(kind):
    """strips: 'top' = +X face (up in landscape): shutter seat, red REC, dial; 'bottom' = -X face: tripod thread;
    'end' = outer -Y end; 'plain'"""
    w, h = int(GT_MM * GK), int((GH_MM - 2 * GR_MM) * GK * 0.985)
    if kind == 'end': w, h = int((GW_MM - 2 * GR_MM) * GK), int(GT_MM * GK)
    a = lin(w, h, [(0, GUN), (0.5, GUN_L), (1, (56, 56, 60))], ang=0 if kind != 'end' else 90); im = arr2img(a); d = ImageDraw.Draw(im)
    if kind == 'top':
        d.ellipse([w * 0.12, h * 0.22, w * 0.12 + h * 0.56, h * 0.78], fill=RED, outline=(40, 40, 44), width=3)
        d.rounded_rectangle([w * 0.72, h * 0.1, w * 0.92, h * 0.9], 8, fill=(48, 48, 52))
        for k in range(8): y = h * (0.16 + k * 0.095); d.line([(w * 0.72, y), (w * 0.92, y)], fill=(90, 90, 96), width=3)
    elif kind == 'bottom':
        c = (w * 0.5, h * 0.5); r = min(w, h) * 0.3
        d.ellipse([c[0] - r * 1.5, c[1] - r * 1.5, c[0] + r * 1.5, c[1] + r * 1.5], fill=(64, 64, 68), outline=(140, 140, 146), width=3)
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(14, 14, 16))
        for k in range(3): q = r * (0.3 + k * 0.22); d.ellipse([c[0] - q, c[1] - q, c[0] + q, c[1] + q], outline=(60, 60, 66), width=2)
    elif kind == 'end':
        d.rounded_rectangle([w * 0.38, h * 0.3, w * 0.62, h * 0.7], 10, fill=(30, 30, 33))
    return im


def shutter_cap():
    S = 400; s = 2; im = Image.new('RGBA', (S * s, S * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    yy, xx = np.mgrid[0:S * s, 0:S * s].astype(np.float32); c = S * s / 2; r = np.hypot(xx - c, yy - c) / c
    a = np.zeros((S * s, S * s, 4), np.float32); v = 150 + 70 * (1 - r) + 25 * np.cos(np.arctan2(yy - c, xx - c) + 2.3)
    for ch in range(3): a[..., ch] = v
    a[..., 3] = np.where(r <= 1, 255, 0); im = arr2img(a); d = ImageDraw.Draw(im)
    for k in range(5): q = c * (0.2 + k * 0.16); d.ellipse([c - q, c - q, c + q, c + q], outline=(120, 120, 124, 255), width=2 * s)
    return im.resize((S, S), Image.LANCZOS)


if __name__ == '__main__':
    a = sys.argv[1:] or ['body', 'scr', 'ext', 'grip']
    if 'body' in a:
        save(front(), 'vx_front.png'); save(front_glass(), 'vx_front_glass.png')
        save(back(False), 'vx_back.png'); save(back(True), 'vx_back_logo.png')
        save(cam_cap(False), 'vx_cam_cap.png'); save(cam_cap(True), 'vx_cam_cap_logo.png'); save(cam_rim(), 'vx_cam_rim.png')
        save(frame_tex(), 'vx_frame.png')
        save(strip(60, 1900, FRAME_L, [('btn', 0.26, 230), ('btn', 0.40, 120)]), 'vx_side_btn.png')
        save(strip(60, 1900, FRAME_L, []), 'vx_side.png')
        save(strip(860, 60, FRAME_L, [('dot', 0.3, 12), ('dot', 0.62, 12)], horiz=True), 'vx_top.png')
        save(strip(860, 60, FRAME_L, [('holes', 0.14, 0), ('usb', 0.5, 110), ('dot', 0.8, 14)], horiz=True), 'vx_bottom.png')
    if 'scr' in a:
        save(home(), 'scr_home.png'); save(cam_ui(), 'scr_cam.png'); save(cam_ui('FOTO', '200', tele=True, zoomsky=2.4, sky=(0.56, 0.74)), 'scr_cam_tele.png')
        save(cam_ui('VIDEO', '1', rec=True), 'scr_rec.png'); save(cam_ui('VIDEO', '3.7', rec=True, zoomsky=2.2, sky=(0.5, 0.74)), 'scr_rec_zoom.png')
        for k in range(11): save(charge(k), 'scr_charge%02d.png' % k)
        save(black(), 'scr_black.png')
    if 'ext' in a:
        for k in ('ring', 'tube', 'barrel'): save(tube_tex(k), 'ext_%s.png' % k)
        save(ext_front(), 'ext_front.png'); save(disc((18, 18, 20)), 'ext_cap.png'); save(ring_face(), 'ext_ring_face.png')
    if 'grip' in a:
        save(grip_face('back'), 'grip_back.png'); save(grip_face('front'), 'grip_front.png'); save(grip_frame(), 'grip_frame.png')
        for k in ('top', 'bottom', 'end', 'plain'): save(grip_strip(k), 'grip_%s.png' % k)
        save(shutter_cap(), 'grip_shutter.png'); save(disc((96, 96, 100), 256), 'grip_shutter_rim.png')
    print('ok')
