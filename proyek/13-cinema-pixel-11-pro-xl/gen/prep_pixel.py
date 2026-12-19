# prep_pixel.py - procedural Google Pixel 11 Pro textures for the Pixel 11 Pro Short (body 152.7 x 71.9 x 8.4 mm).
# No freely licensed photo of the Pixel 11 Pro exists yet (launched Aug 2026), so the phone is drawn here, following the
# official Google Store photos viewed only as reference (not in the video): satin matte glass back in Canyon / Olive / Fog /
# Matte Obsidian with a soft vertical gradient, a polished metal frame in the matching metal, a raised horizontal pill
# camera bar (black glass + thin polished border; ultrawide, main, tele, then the flash with the HiLight LED ring at the
# right end) and the monochrome metal "G" (public-domain Google "G" logo, 03_Aset/logo) at the centre of the back.
# *_anon = no G (brand hidden until "Ini Google Pixel 11 Pro", scene 13).
# Outputs (04_Edit/tex): pv_back_<w>[_anon].png 1000x2124, pv_front_<w>.png, pv_glass.png, pv_frame_<w>.png,
# pv_side_l/r_<w>.png, pv_top/bottom_<w>.png, bar cap/rim (raised camera bar), HiLight glows, screens scr_*.png, stage.
#   python prep_pixel.py [body] [scr] [stage]
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *

TW, TH = 1000, 2124
MM = TW / 71.9                                   # 13.91 px per mm
R = int(round(9.5 * MM))                         # corner radius 132 px
BEZ = int(round(2.0 * MM))                       # frame + black bezel around the screen
SCR = (BEZ, BEZ, TW - BEZ, TH - BEZ); SW, SH = SCR[2] - SCR[0], SCR[3] - SCR[1]     # 944 x 2068 screen
SR = R - BEZ
PUNCH = (500, BEZ + int(3.0 * MM), int(1.65 * MM))                                 # centred punch hole (x, y, r)
# camera bar (mm): 64 x 22, 3.95 mm from the sides, 8.5 mm from the top edge; raised 2.4 mm
BAR_W, BAR_H, BAR_Y0, BAR_Z = 64.0, 22.0, 8.5, 2.4
BAR_X0 = (71.9 - BAR_W) / 2
BAR_BORDER = 1.25
LENS = [('uw', 9.1, 3.9), ('main', 24.6, 6.4), ('tele', 39.3, 4.7)]                  # (kind, x from bar left, outer r) mm
FLASH = (52.8, 3.1)                                                                 # flash centre x, r (mm); HiLight ring around it
MIC = (46.8, -7.0, 0.45)
G_C = (500, int(0.50 * TH)); G_W = 120                                              # metal G on the back
# name: (back top, back bottom, metal mid, metal light, metal dark)
WARNA = {'canyon': ((240, 152, 132), (204, 114, 98), (226, 168, 142), (252, 224, 206), (168, 104, 84)),
         'olive': ((162, 167, 134), (114, 120, 95), (206, 190, 152), (240, 230, 202), (138, 122, 92)),
         'fog': ((214, 226, 218), (182, 197, 189), (206, 210, 212), (246, 247, 248), (136, 142, 146)),
         'obsidian': ((52, 54, 56), (30, 31, 33), (46, 46, 50), (104, 104, 110), (18, 18, 20))}
# colours sampled from adez's GSMArena reference photo (2026-12-13, Pixel 11 Pro XL)
HILIGHT = {'biru': (76, 141, 255), 'pink': (255, 95, 162), 'hijau': (61, 220, 132), 'kuning': (255, 201, 60), 'ungu': (167, 123, 255)}


def mm(v): return v * MM


def satin(w, h, seed=1, amt=1.6):
    """very fine satin-glass noise (h, w) float offsets"""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, w)).astype(np.float32)
    im = Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    return (np.asarray(im, np.float32) - 128) / 30.0 * amt


def edge_shade(w, h, r, width=22, strength=0.20):
    m = rrmask(w, h, r)
    inner = m.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(width))
    return ImageChops.subtract(m, inner).point(lambda v: int(v * strength))


def metal_ring(w, h, r, width, mid, light, dark, ang=35):
    """polished metal ring along the outline (w x h canvas, ring `width` px wide), light from the top left"""
    a = lin(w, h, [(0, light), (0.30, mid), (0.55, dark), (0.80, mid), (1, light)], ang=ang)
    im = arr2img(a)
    outer = rrmask(w, h, r); inner = rrmask(w, h, max(1, r - width), box=[width, width, w - 1 - width, h - 1 - width])
    im.putalpha(ImageChops.subtract(outer, inner)); return im


def g_mask(size):
    """monochrome Google G (public domain logo) as an L mask, size x size"""
    lg = Image.open(P_ROOT + '03_Aset/logo/google_g_logo_pd.png').convert('RGBA')
    lg = lg.crop(lg.getbbox()); lg = lg.resize((size, int(round(size * lg.height / lg.width))), Image.LANCZOS)
    return lg.getchannel('A')


def metal_g(size, mid, light, dark):
    m = g_mask(size)
    g = arr2img(lin(m.width, m.height, [(0, light), (0.45, mid), (1, dark)], ang=60)); g.putalpha(m)
    hi = Image.new('L', m.size, 0); hi.paste(m, (-1, -1)); hi = ImageChops.subtract(m, hi).point(lambda v: int(v * 0.5))
    w_ = fill(m.size, (255, 255, 255)); w_.putalpha(hi); return Image.alpha_composite(g, w_)


# ------------------------------------------------------------------ back
def back(warna='canyon', anon=True):
    top, bot, mid, light, dark = WARNA[warna]
    a = lin(TW, TH, [(0, tuple(min(255, v + 6) for v in top)), (0.18, top), (1, bot)], ang=90)
    a[..., :3] += satin(TW, TH, {'canyon': 3, 'olive': 4, 'fog': 5, 'obsidian': 6}[warna])[..., None]
    im = arr2img(a)
    sh = Image.new('L', (TW, TH), 0)                      # soft studio sheen (diagonal band) - satin, so faint
    ImageDraw.Draw(sh).polygon([(0.58 * TW, 0), (0.95 * TW, 0), (0.25 * TW, TH), (-0.12 * TW, TH)], fill=22)
    sh = sh.filter(ImageFilter.GaussianBlur(80))
    w_ = fill((TW, TH), (255, 255, 255)); w_.putalpha(sh); im = Image.alpha_composite(im, w_)
    k = fill((TW, TH), (0, 0, 0)); k.putalpha(edge_shade(TW, TH, R)); im = Image.alpha_composite(im, k)
    im.alpha_composite(metal_ring(TW, TH, R, 7, mid, light, dark))
    # contact shadow of the raised camera bar (the bar itself is a 3D module)
    x0, y0 = mm(BAR_X0), mm(BAR_Y0); x1, y1 = x0 + mm(BAR_W), y0 + mm(BAR_H)
    bm = Image.new('L', (TW, TH), 0); ImageDraw.Draw(bm).rounded_rectangle([x0, y0, x1, y1], mm(BAR_H / 2), fill=255)
    im.alpha_composite(shadow(bm, 14, (0, 10), 0.42))
    im.alpha_composite(shadow(bm, 4, (0, 3), 0.35))
    if not anon:
        g = metal_g(G_W, mid, light, dark); im.alpha_composite(g, (G_C[0] - g.width // 2, G_C[1] - g.height // 2))
    im.putalpha(rrmask(TW, TH, R))
    return im


# ------------------------------------------------------------------ camera bar (raised module)
BS = 3                                            # supersampling for the bar art


def lens_art(d, im, cx, cy, ro, s, kind):
    def e(r, col): d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=col)
    e(ro, (24, 24, 28)); e(ro * 0.93, (58, 58, 64)); e(ro * 0.88, (14, 14, 16)); e(ro * 0.80, (32, 32, 38))
    rg = ro * 0.70
    L = arr2img(radial_arr(int(2 * rg * s), int(2 * rg * s), [(0, (52, 46, 98)), (0.35, (18, 16, 40)), (0.75, (5, 5, 9)), (1, (16, 16, 22))],
                           cx=0.40, cy=0.40))
    mk = Image.new('L', L.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, L.size[0] - 1, L.size[1] - 1], fill=255)
    im.paste(L, (int((cx - rg) * s), int((cy - rg) * s)), mk)
    e(rg * 0.34, (6, 6, 10))
    g = rg * 0.20; d.ellipse([(cx - rg * 0.45 - g / 2) * s, (cy - rg * 0.45 - g / 2) * s, (cx - rg * 0.45 + g / 2) * s, (cy - rg * 0.45 + g / 2) * s], fill=(150, 150, 230))
    g = rg * 0.09; d.ellipse([(cx + rg * 0.32 - g / 2) * s, (cy + rg * 0.34 - g / 2) * s, (cx + rg * 0.32 + g / 2) * s, (cy + rg * 0.34 + g / 2) * s], fill=(90, 80, 170))


def flash_art(d, im, cx, cy, r, s):
    F_ = arr2img(radial_arr(int(2 * r * s), int(2 * r * s), [(0, (246, 246, 248)), (0.6, (214, 216, 222)), (1, (168, 170, 178))], cx=0.42, cy=0.40))
    mk = Image.new('L', F_.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, F_.size[0] - 1, F_.size[1] - 1], fill=255)
    im.paste(F_, (int((cx - r) * s), int((cy - r) * s)), mk)
    rng = np.random.default_rng(7)                    # frosted dots
    for _ in range(140):
        a = rng.uniform(0, 2 * math.pi); q = r * math.sqrt(rng.uniform(0, 0.8))
        x, y = cx + q * math.cos(a), cy + q * math.sin(a)
        d.ellipse([(x - 0.35) * s, (y - 0.35) * s, (x + 0.35) * s, (y + 0.35) * s], fill=(196, 198, 204))


def bar_cap(warna='canyon'):
    """top surface of the raised bar: polished border ring + black glass with lenses and flash. Size BAR_W x BAR_H mm."""
    top, bot, mid, light, dark = WARNA[warna]
    w, h = int(mm(BAR_W)), int(mm(BAR_H)); s = BS; W2, H2 = w * s, h * s
    im = metal_ring(W2, H2, H2 // 2, int(mm(BAR_BORDER) * s), mid, light, dark, ang=20)
    gx = int(mm(BAR_BORDER) * s)
    glass = arr2img(lin(W2 - 2 * gx, H2 - 2 * gx, [(0, (22, 22, 26)), (0.35, (7, 7, 9)), (1, (12, 12, 15))], ang=75))
    gm = rrmask(W2 - 2 * gx, H2 - 2 * gx, (H2 - 2 * gx) // 2)
    sh = Image.new('L', glass.size, 0)                # glass reflection band
    ImageDraw.Draw(sh).polygon([(0.08 * glass.width, 0), (0.30 * glass.width, 0), (0.18 * glass.width, glass.height), (-0.04 * glass.width, glass.height)], fill=34)
    sh = ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(10 * s)), gm)
    w_ = fill(glass.size, (255, 255, 255)); w_.putalpha(sh); glass = Image.alpha_composite(glass, w_)
    glass.putalpha(gm); im.alpha_composite(glass, (gx, gx))
    d = ImageDraw.Draw(im); cy = h / 2.0
    pm = MM
    for kind, x, ro in LENS: lens_art(d, im, x * pm, cy, ro * pm, s, kind)
    flash_art(d, im, FLASH[0] * pm, cy, FLASH[1] * pm, s)
    # HiLight ring (off: a barely visible smoked ring of LEDs around the flash)
    cx = FLASH[0] * pm; r0, r1 = (FLASH[1] + 0.45) * pm, (FLASH[1] + 1.25) * pm
    d.ellipse([(cx - r1) * s, (cy - r1) * s, (cx + r1) * s, (cy + r1) * s], outline=(30, 30, 34), width=int((r1 - r0) * s))
    mx, my, mr = MIC; d.ellipse([((mx - mr) * pm) * s, ((cy + my * pm) - mr * pm) * s, ((mx + mr) * pm) * s, ((cy + my * pm) + mr * pm) * s], fill=(2, 2, 3))
    return im.resize((w, h), Image.LANCZOS)


def bar_cap_lama(warna='fog'):
    """previous-generation bar (for scene 5, no brand): polished metal pill, black glass pill with the 3 lenses,
    flash + temperature sensor stacked on the metal at the right, mic hole. Same size as bar_cap, so it swaps in place."""
    top, bot, mid, light, dark = WARNA[warna]
    w, h = int(mm(BAR_W)), int(mm(BAR_H)); s = BS; W2, H2 = w * s, h * s
    im = arr2img(lin(W2, H2, [(0, light), (0.42, mid), (0.75, dark), (1, mid)], ang=80)); im.putalpha(rrmask(W2, H2, H2 // 2))
    rng = np.random.default_rng(11)                  # faint brushed streaks
    st = Image.new('L', (W2, H2), 0); sd = ImageDraw.Draw(st)
    for _ in range(260):
        y = rng.uniform(0, H2); x = rng.uniform(-0.2, 1.0) * W2; L = rng.uniform(0.1, 0.5) * W2
        sd.line([(x, y), (x + L, y)], fill=int(rng.uniform(8, 26)), width=1)
    st = ImageChops.multiply(st.filter(ImageFilter.GaussianBlur(1.2)), rrmask(W2, H2, H2 // 2))
    wl = fill((W2, H2), (255, 255, 255)); wl.putalpha(st); im = Image.alpha_composite(im, wl)
    pm = MM; cy = h / 2.0
    gx0, gx1, gy = mm(2.3) * s, mm(45.8) * s, mm(2.7) * s
    gw, gh = int(gx1 - gx0), int(H2 - 2 * gy)
    glass = arr2img(lin(gw, gh, [(0, (24, 24, 28)), (0.35, (7, 7, 9)), (1, (13, 13, 16))], ang=75))
    gm = rrmask(gw, gh, gh // 2)
    sh = Image.new('L', glass.size, 0)
    ImageDraw.Draw(sh).polygon([(0.10 * gw, 0), (0.30 * gw, 0), (0.20 * gw, gh), (0.0, gh)], fill=30)
    sh = ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(10 * s)), gm)
    w_ = fill(glass.size, (255, 255, 255)); w_.putalpha(sh); glass = Image.alpha_composite(glass, w_); glass.putalpha(gm)
    dk = Image.new('L', (W2, H2), 0); ImageDraw.Draw(dk).rounded_rectangle([gx0 - 3 * s, gy - 3 * s, gx1 + 3 * s, H2 - gy + 3 * s], gh // 2 + 3 * s, fill=150)
    dsh = fill((W2, H2), (0, 0, 0)); dsh.putalpha(dk.filter(ImageFilter.GaussianBlur(4 * s))); im.alpha_composite(dsh)   # recess shadow
    im.alpha_composite(glass, (int(gx0), int(gy)))
    d = ImageDraw.Draw(im)
    for kind, x, ro in LENS: lens_art(d, im, x * pm, cy, ro * pm, s, kind)
    fx = 53.0
    flash_art(d, im, fx * pm, cy - 3.7 * pm, 2.5 * pm, s)
    tx_, ty, tr = fx * pm, cy + 3.9 * pm, 1.75 * pm            # temperature sensor: dark window in a thin ring
    d.ellipse([(tx_ - tr) * s, (ty - tr) * s, (tx_ + tr) * s, (ty + tr) * s], fill=tuple(int(v * 0.55) for v in dark))
    d.ellipse([(tx_ - tr * 0.78) * s, (ty - tr * 0.78) * s, (tx_ + tr * 0.78) * s, (ty + tr * 0.78) * s], fill=(20, 20, 24))
    d.ellipse([(tx_ - tr * 0.30) * s, (ty - tr * 0.42) * s, (tx_ - tr * 0.02) * s, (ty - tr * 0.14) * s], fill=(70, 70, 82))
    mx, mr = 59.6, 0.42; d.ellipse([(mx - mr) * pm * s, (cy - mr * pm) * s, (mx + mr) * pm * s, (cy + mr * pm) * s], fill=(10, 10, 12))
    return im.resize((w, h), Image.LANCZOS)


def bar_rim(warna='canyon'):
    top, bot, mid, light, dark = WARNA[warna]
    w, h = int(mm(BAR_W)), int(mm(BAR_H))
    a = arr2img(lin(w, h, [(0, light), (0.5, mid), (1, dark)], ang=90)); a.putalpha(rrmask(w, h, h // 2)); return a


def glow_led(col, size=300, span_mm=16.0):
    """HiLight glow for the plane on the bar: the flash window lit in the contact colour + LED ring + soft falloff.
    Canvas size x size px covers span_mm x span_mm around the flash centre."""
    k = size / span_mm; c = size / 2.0
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32); rr = np.hypot(xx - c, yy - c) / k        # mm from centre
    r0 = FLASH[1]
    ring = np.exp(-((rr - (r0 + 0.85)) / 0.45) ** 2)                 # LED ring
    disc = np.clip((r0 - rr) / 0.4, 0, 1) * 0.75                      # flash window lit
    halo = np.exp(-(np.maximum(rr - r0, 0) / 2.2) ** 1.4) * 0.55
    a = np.clip(np.maximum.reduce([ring, disc, halo]), 0, 1)
    core = np.clip(ring * 1.2 + disc * 0.9, 0, 1)                     # white-hot core where the LEDs are
    rgb = np.array(col, np.float32)[None, None, :] * (1 - 0.55 * core[..., None]) + 255 * 0.55 * core[..., None]
    out = np.dstack([rgb, a * 255]); return arr2img(out)


def glow_soft(col, size=512, gamma=1.6):
    """2D bloom sprite (screen-blended over the render): radial falloff in the colour"""
    a = radial_arr(size, size, [(0, col + (255,)), (0.25, col + (150,)), (0.6, col + (40,)), (1, col + (0,))])
    return arr2img(a)


def pool(col, w=1400, h=900):
    """coloured light pool spilled on the table (ellipse, soft)"""
    return arr2img(radial_arr(w, h, [(0, col + (150,)), (0.35, col + (70,)), (0.75, col + (14,)), (1, col + (0,))]))


# ------------------------------------------------------------------ front, glass, frame, sides
def front(warna='canyon'):
    top, bot, mid, light, dark = WARNA[warna]
    im = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    im.alpha_composite(metal_ring(TW, TH, R, 9, mid, light, dark))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, TW - 9, TH - 9], R - 8, fill=(6, 6, 7))
    d.rounded_rectangle(list(SCR), SR, fill=(1, 1, 2))
    d.rounded_rectangle([456, 15, 544, 20], 3, fill=(30, 30, 33))          # earpiece slit in the frame edge
    return im


def glass():
    s = 4; im = Image.new('RGBA', (TW * s, TH * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, r = PUNCH
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=(0, 0, 0, 255))
    d.ellipse([(cx - r * 0.55) * s, (cy - r * 0.55) * s, (cx + r * 0.55) * s, (cy + r * 0.55) * s], fill=(18, 20, 34, 255))
    d.ellipse([(cx - r * 0.45) * s, (cy - r * 0.6) * s, (cx - r * 0.05) * s, (cy - r * 0.2) * s], fill=(110, 120, 190, 255))
    im = im.resize((TW, TH), Image.LANCZOS)
    sh = Image.new('L', (TW, TH), 0); ImageDraw.Draw(sh).polygon([(0.55 * TW, 0), (0.85 * TW, 0), (0.25 * TW, TH), (-0.05 * TW, TH)], fill=14)
    sh = ImageChops.multiply(sh, rrmask(TW, TH, SR, box=list(SCR)))
    g = fill((TW, TH), (255, 255, 255)); g.putalpha(sh)
    return Image.alpha_composite(im, g)


def frame_tex(warna='canyon'):
    top, bot, mid, light, dark = WARNA[warna]
    im = fill((TW, TH), mid); im.putalpha(rrmask(TW, TH, R)); return im


def strip(w, h, warna, items, horiz=False):
    top, bot, mid, light, dark = WARNA[warna]
    a = lin(w, h, [(0, dark), (0.35, light), (0.5, mid), (0.75, light), (1, dark)], ang=0 if not horiz else 90)
    im = arr2img(a); d = ImageDraw.Draw(im); L = h if not horiz else w
    for f in (0.08, 0.92):                                   # antenna lines
        c = f * L
        if not horiz: d.rectangle([0, c - 4, w, c + 4], fill=tuple(int(v * 0.8) for v in mid))
        else: d.rectangle([c - 4, 0, c + 4, h], fill=tuple(int(v * 0.8) for v in mid))
    for kind, pf, sz in items:
        c = pf * L
        if not horiz: x0, x1, y0, y1 = w * 0.24, w * 0.76, c - sz / 2, c + sz / 2
        else: x0, x1, y0, y1 = c - sz / 2, c + sz / 2, h * 0.30, h * 0.70
        if kind == 'btn':
            d.rounded_rectangle([x0, y0, x1, y1], 16, fill=light, outline=dark, width=3)
            d.line([(x0 + 6, y0 + 10), (x0 + 6, y1 - 10)], fill=(255, 255, 255), width=3)
        elif kind == 'usb':
            d.rounded_rectangle([x0, y0 + 4, x1, y1 - 4], 18, fill=(14, 14, 16)); d.rounded_rectangle([x0 + 16, h / 2 - 4, x1 - 16, h / 2 + 4], 4, fill=(64, 64, 70))
        elif kind == 'grill':
            n = 7
            for k_ in range(n):
                cx_ = c - sz / 2 + k_ * sz / (n - 1.0); d.ellipse([cx_ - 6, h / 2 - 6, cx_ + 6, h / 2 + 6], fill=(16, 16, 18))
        elif kind == 'hole':
            d.ellipse([c - 6, h / 2 - 6, c + 6, h / 2 + 6], fill=(16, 16, 18))
    return im


# ------------------------------------------------------------------ screens 944 x 2068 (own design, no Google artwork)
def rounded(im):
    im = im.convert('RGBA'); im.putalpha(ImageChops.multiply(im.getchannel('A'), rrmask(SW, SH, SR))); return im


def status(d, col=(240, 240, 240), jam='10:39', batt=0.82):
    d.text((70, 34), jam, font=F('poppins_m', 36), fill=col)
    for k in range(4): d.rectangle([706 + k * 14, 70 - k * 8, 715 + k * 14, 78], fill=col)
    d.rounded_rectangle([786, 46, 852, 78], 9, outline=col, width=3); d.rectangle([854, 56, 859, 68], fill=col)
    d.rounded_rectangle([791, 51, 791 + int(56 * batt), 73], 5, fill=col)


def wallpaper(c1=(255, 186, 150), c2=(232, 108, 92), c3=(60, 26, 40), seed=2):
    a = lin(SW, SH, [(0, c1), (0.5, c2), (1, c3)], ang=100); im = arr2img(a)
    for (x, y, r, col, al) in ((780, 380, 460, (255, 230, 200), 90), (120, 1180, 560, (255, 130, 110), 70), (700, 1700, 420, (120, 60, 140), 80)):
        b = Image.new('L', (SW, SH), 0); ImageDraw.Draw(b).ellipse([x - r, y - r, x + r, y + r], fill=al)
        k = fill((SW, SH), col); k.putalpha(b.filter(ImageFilter.GaussianBlur(110))); im = Image.alpha_composite(im, k)
    return im


APPS = [((88, 140, 255), 'tel'), ((60, 190, 120), 'msg'), ((250, 250, 250), 'cam'), ((255, 140, 90), 'gal'),
        ((120, 124, 134), 'set'), ((255, 90, 130), 'mus'), ((160, 110, 255), 'game'), ((40, 170, 230), 'web'),
        ((255, 196, 60), 'note'), ((54, 56, 66), 'clock'), ((80, 200, 190), 'map'), ((236, 92, 92), 'vid')]


def app_icon(col, kind, sz=150):
    im = Image.new('RGBA', (sz * 2, sz * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = 2
    d.ellipse([0, 0, sz * s - 1, sz * s - 1], fill=col)                     # round icons (Pixel launcher feel)
    w = (255, 255, 255) if sum(col) < 600 else (40, 40, 44); c = sz
    if kind == 'tel': d.rounded_rectangle([c - 24 * s, c - 40 * s, c + 24 * s, c + 40 * s], 12 * s, outline=w, width=8 * s)
    elif kind == 'msg': d.rounded_rectangle([c - 46 * s, c - 34 * s, c + 46 * s, c + 28 * s], 20 * s, fill=w); d.polygon([(c - 28 * s, c + 24 * s), (c - 38 * s, c + 48 * s), (c - 6 * s, c + 26 * s)], fill=w)
    elif kind == 'cam': d.ellipse([c - 38 * s, c - 38 * s, c + 38 * s, c + 38 * s], outline=w, width=12 * s); d.ellipse([c - 13 * s, c - 13 * s, c + 13 * s, c + 13 * s], fill=w)
    elif kind == 'gal': d.polygon([(c - 46 * s, c + 34 * s), (c - 10 * s, c - 18 * s), (c + 18 * s, c + 18 * s), (c + 32 * s, c), (c + 50 * s, c + 34 * s)], fill=w); d.ellipse([c + 12 * s, c - 44 * s, c + 36 * s, c - 20 * s], fill=w)
    elif kind == 'set': d.ellipse([c - 40 * s, c - 40 * s, c + 40 * s, c + 40 * s], outline=w, width=14 * s); d.ellipse([c - 11 * s, c - 11 * s, c + 11 * s, c + 11 * s], fill=w)
    elif kind == 'mus': d.ellipse([c - 40 * s, c + 8 * s, c - 8 * s, c + 40 * s], fill=w); d.rectangle([c - 15 * s, c - 42 * s, c - 6 * s, c + 24 * s], fill=w); d.polygon([(c - 6 * s, c - 42 * s), (c + 36 * s, c - 28 * s), (c + 36 * s, c - 13 * s), (c - 6 * s, c - 26 * s)], fill=w)
    elif kind == 'game': d.rounded_rectangle([c - 52 * s, c - 26 * s, c + 52 * s, c + 30 * s], 28 * s, fill=w); d.rectangle([c - 34 * s, c - 4 * s, c - 12 * s, c + 6 * s], fill=col); d.rectangle([c - 28 * s, c - 11 * s, c - 18 * s, c + 13 * s], fill=col); d.ellipse([c + 18 * s, c - 8 * s, c + 31 * s, c + 5 * s], fill=col)
    elif kind == 'web': d.ellipse([c - 40 * s, c - 40 * s, c + 40 * s, c + 40 * s], outline=w, width=9 * s); d.line([c - 40 * s, c, c + 40 * s, c], fill=w, width=7 * s); d.ellipse([c - 16 * s, c - 40 * s, c + 16 * s, c + 40 * s], outline=w, width=7 * s)
    elif kind == 'note': d.rounded_rectangle([c - 32 * s, c - 42 * s, c + 32 * s, c + 42 * s], 10 * s, fill=w); [d.line([c - 20 * s, c + k * s, c + 20 * s, c + k * s], fill=col, width=6 * s) for k in (-20, -2, 16)]
    elif kind == 'clock': d.ellipse([c - 40 * s, c - 40 * s, c + 40 * s, c + 40 * s], outline=w, width=9 * s); d.line([c, c, c, c - 26 * s], fill=w, width=8 * s); d.line([c, c, c + 20 * s, c + 8 * s], fill=w, width=8 * s)
    elif kind == 'map': d.polygon([(c, c + 46 * s), (c - 33 * s, c - 6 * s), (c + 33 * s, c - 6 * s)], fill=w); d.ellipse([c - 33 * s, c - 42 * s, c + 33 * s, c + 24 * s], fill=w); d.ellipse([c - 12 * s, c - 21 * s, c + 12 * s, c + 3 * s], fill=col)
    elif kind == 'vid': d.polygon([(c - 24 * s, c - 38 * s), (c - 24 * s, c + 38 * s), (c + 40 * s, c)], fill=w)
    return im.resize((sz, sz), Image.LANCZOS)


def home(dim=0.0, wp=None):
    im = wp or wallpaper(); d = ImageDraw.Draw(im)
    status(d)
    d.text((80, 300), '10:39', font=F('poppins_r', 190), fill=(255, 255, 255), anchor='lm')
    d.text((88, 450), 'Sab, 6 Des  ·  28°C', font=F('poppins_m', 42), fill=(255, 255, 255), anchor='lm')
    sz, gx, gy = 150, 76, 1080
    for i, (col, kind) in enumerate(APPS):
        x = gx + (i % 4) * ((SW - 2 * gx - sz) / 3.0); y = gy + (i // 4) * 230
        im.alpha_composite(app_icon(col, kind, sz), (int(x), int(y)))
    bar = Image.new('RGBA', (SW - 120, 140), (255, 255, 255, 210)); im.paste(bar, (60, SH - 230), rrmask(SW - 120, 140, 70))
    d = ImageDraw.Draw(im)
    d.ellipse([110, SH - 196, 182, SH - 124], outline=(90, 90, 100), width=8)                      # search glass
    d.line([(172, SH - 134), (196, SH - 110)], fill=(90, 90, 100), width=9)
    d.rounded_rectangle([SW - 160, SH - 200, SW - 128, SH - 140], 16, fill=(90, 90, 100))       # mic
    d.arc([SW - 176, SH - 176, SW - 112, SH - 124], 0, 180, fill=(90, 90, 100), width=6)
    if dim: k = fill((SW, SH), (0, 0, 0)); k.putalpha(int(255 * dim)); im = Image.alpha_composite(im, k)
    return rounded(im)


def tile(d, x, y, w, h, on, label, sub, icon):
    col = (255, 214, 196) if on else (58, 52, 56); tc = (40, 22, 18) if on else (232, 228, 230)
    d.rounded_rectangle([x, y, x + w, y + h], 56, fill=col)
    icon(d, x + 70, y + h / 2, tc)
    d.text((x + 128, y + h / 2 - 20), label, font=F('poppins_sb', 38), fill=tc, anchor='lm')
    d.text((x + 128, y + h / 2 + 26), sub, font=F('poppins_r', 30), fill=tc, anchor='lm')


def ic_bell_off(d, cx, cy, col):
    d.pieslice([cx - 26, cy - 30, cx + 26, cy + 22], 180, 360, fill=col); d.rectangle([cx - 26, cy - 4, cx + 26, cy + 18], fill=col)
    d.rectangle([cx - 32, cy + 16, cx + 32, cy + 22], fill=col); d.ellipse([cx - 8, cy + 24, cx + 8, cy + 36], fill=col)
    d.line([(cx - 34, cy - 34), (cx + 34, cy + 34)], fill=col, width=9)


def ic_wifi(d, cx, cy, col):
    for r in (34, 22): d.arc([cx - r, cy - r + 10, cx + r, cy + r + 10], 225, 315, fill=col, width=8)
    d.ellipse([cx - 6, cy + 4, cx + 6, cy + 16], fill=col)


def ic_bt(d, cx, cy, col):
    d.line([(cx - 14, cy - 16), (cx + 14, cy + 12), (cx, cy + 28), (cx, cy - 28), (cx + 14, cy - 12), (cx - 14, cy + 16)], fill=col, width=7)


def ic_torch(d, cx, cy, col):
    d.polygon([(cx - 20, cy - 30), (cx + 20, cy - 30), (cx + 10, cy - 6), (cx - 10, cy - 6)], fill=col); d.rectangle([cx - 10, cy - 6, cx + 10, cy + 30], fill=col)


def ic_rot(d, cx, cy, col):
    d.arc([cx - 28, cy - 28, cx + 28, cy + 28], 30, 300, fill=col, width=8); d.polygon([(cx + 18, cy - 34), (cx + 34, cy - 18), (cx + 12, cy - 12)], fill=col)


def ic_moon(d, cx, cy, col):
    d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=col); d.ellipse([cx - 14, cy - 36, cx + 38, cy + 16], fill=(58, 52, 56))


def scr_senyap():
    """quick settings with the 'Mode senyap' tile switched on (own design)"""
    im = fill((SW, SH), (22, 18, 20)); d = ImageDraw.Draw(im)
    status(d)
    d.text((70, 190), '10:39', font=F('poppins_r', 96), fill=(240, 236, 238), anchor='lm')
    d.text((74, 268), 'Sabtu, 6 Desember', font=F('poppins_m', 36), fill=(200, 196, 198), anchor='lm')
    w, h = 400, 150; xs = (52, SW - 52 - w); y0 = 360
    tiles = [(True, 'Mode senyap', 'Aktif', ic_bell_off), (False, 'Wi-Fi', 'Rumah', ic_wifi), (False, 'Bluetooth', 'Mati', ic_bt),
             (False, 'Senter', 'Mati', ic_torch), (False, 'Putar otomatis', 'Mati', ic_rot), (False, 'Mode gelap', 'Mati', ic_moon)]
    for i, (on, lab, sub, ic) in enumerate(tiles):
        tile(d, xs[i % 2], y0 + (i // 2) * (h + 26), w, h, on, lab, sub, ic)
    d.rounded_rectangle([52, 930, SW - 52, 1010], 40, fill=(58, 52, 56)); d.rounded_rectangle([52, 930, 560, 1010], 40, fill=(255, 214, 196))
    d.text((SW / 2, 1100), 'Notifikasi tidak berbunyi', font=F('poppins_m', 34), fill=(170, 166, 168), anchor='mm')
    return rounded(im)


def scr_terang():
    a = lin(SW, SH, [(0, (255, 252, 246)), (0.5, (255, 236, 222)), (1, (255, 214, 200))], ang=110); im = arr2img(a)
    d = ImageDraw.Draw(im); status(d, col=(60, 40, 40))
    d.text((80, 300), '12:00', font=F('poppins_r', 190), fill=(70, 46, 44), anchor='lm')
    return rounded(im)


def scr_cas():
    """lock screen while charging: ring outline + 'Mengisi daya'; the % is live text in Fusion"""
    im = fill((SW, SH), (6, 6, 8)); d = ImageDraw.Draw(im)
    d.text((SW / 2, 260), '10:39', font=F('poppins_r', 130), fill=(220, 220, 224), anchor='mm')
    d.ellipse([SW / 2 - 300, 680, SW / 2 + 300, 1280], outline=(44, 44, 50), width=26)
    d.text((SW / 2, 1420), 'Mengisi daya  ·  30 W', font=F('poppins_m', 44), fill=(170, 170, 176), anchor='mm')
    return rounded(im)


def scr_black():
    return rounded(fill((SW, SH), (0, 0, 0)))


# ------------------------------------------------------------------ stage (1080 x 1920 unless noted)
def stage_bg(c0=(30, 26, 27), c1=(5, 5, 6), name='bg_gelap.png', cy=0.42):
    a = radial_arr(1080, 1920, [(0, c0), (0.55, tuple((a_ + b_) // 2 for a_, b_ in zip(c0, c1))), (1, c1)], cx=0.5, cy=cy, rx=0.75, ry=0.62)
    save(arr2img(a), name)


def table_tex(size=2048):
    """dark glossy table top: near-black stone with faint long reflections"""
    rng = np.random.default_rng(11)
    a = lin(size, size, [(0, (20, 19, 21)), (0.5, (11, 11, 12)), (1, (17, 16, 18))], ang=60)
    n = rng.normal(0, 1, (size // 8, size // 8)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((size, size), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)), np.float32) - 128
    a[..., :3] += (n * 0.06)[..., None]
    im = arr2img(a)
    sh = Image.new('L', (size, size), 0); ImageDraw.Draw(sh).polygon([(0.30 * size, 0), (0.42 * size, 0), (0.22 * size, size), (0.10 * size, size)], fill=26)
    sh = sh.filter(ImageFilter.GaussianBlur(70)); w_ = fill((size, size), (255, 240, 230)); w_.putalpha(sh)
    save(Image.alpha_composite(im, w_), 'meja.png')


def vignette():
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    r = np.hypot((xx - 540) / 620.0, (yy - 900) / 1060.0)
    a = np.clip((r - 0.62) / 0.55, 0, 1) ** 1.6 * 230
    save(arr2img(np.dstack([np.zeros_like(a), np.zeros_like(a), np.zeros_like(a), a])), 'vig.png')


def spot(col=(255, 236, 220), name='sorot.png', w=1080, h=1300):
    save(arr2img(radial_arr(w, h, [(0, col + (120,)), (0.4, col + (50,)), (1, col + (0,))])), name)


def rim_streak(col=(255, 200, 170), name='rim_garis.png'):
    """thin horizontal light streak (lens flare line) for the rim light passes"""
    w, h = 1400, 120
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.exp(-((yy - h / 2) / 6.0) ** 2) * np.exp(-((xx - w / 2) / (w * 0.28)) ** 2) * 255
    save(arr2img(np.dstack([np.full_like(a, col[0]), np.full_like(a, col[1]), np.full_like(a, col[2]), a])), name)


def table_fade(fn='meja_pudar.png'):
    """table texture with a radial alpha falloff: the 3D table plane melts into the dark stage (no hard far edge)"""
    im = Image.open(TEX + 'meja.png').convert('RGBA'); n = im.size[0]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / (n - 1) - 0.5
    r = np.sqrt(xx * xx + yy * yy) / 0.5
    a = np.clip((1.0 - r) / 0.55, 0, 1); a = a * a * (3 - 2 * a)
    al = (np.asarray(im.getchannel('A'), np.float32) * a).astype(np.uint8)
    im.putalpha(Image.fromarray(al, 'L')); save(im, fn)


if __name__ == '__main__':
    a = sys.argv[1:] or ['body', 'scr', 'stage']
    if 'meja' in a:
        table_fade()
    if 'lama' in a:
        for wn in WARNA: save(bar_cap_lama(wn), 'pv_bar_lama_%s.png' % wn)
    if 'body' in a:
        save(glass(), 'pv_glass.png')
        for wn in WARNA:
            save(back(wn, True), 'pv_back_%s_anon.png' % wn); save(back(wn, False), 'pv_back_%s.png' % wn)
            save(front(wn), 'pv_front_%s.png' % wn); save(frame_tex(wn), 'pv_frame_%s.png' % wn)
            save(bar_cap(wn), 'pv_bar_%s.png' % wn); save(bar_rim(wn), 'pv_bar_rim_%s.png' % wn)
            save(bar_cap_lama(wn), 'pv_bar_lama_%s.png' % wn)
            L = int(round(mm(152.7 - 2 * 9.5))); T = int(round(mm(8.4)))
            save(strip(T, L, wn, [('btn', 0.25, mm(13)), ('btn', 0.42, mm(24))]), 'pv_side_r_%s.png' % wn)
            save(strip(T, L, wn, []), 'pv_side_l_%s.png' % wn)
            Lw = int(round(mm(71.9 - 2 * 9.5)))
            save(strip(Lw, T, wn, [('hole', 0.62, 0)], horiz=True), 'pv_top_%s.png' % wn)
            save(strip(Lw, T, wn, [('grill', 0.22, mm(9)), ('usb', 0.5, mm(8.6)), ('hole', 0.66, 0), ('grill', 0.80, mm(7))], horiz=True), 'pv_bottom_%s.png' % wn)
        for nm, col in HILIGHT.items():
            save(glow_led(col), 'hl_led_%s.png' % nm); save(glow_soft(col), 'hl_soft_%s.png' % nm); save(pool(col), 'hl_pool_%s.png' % nm)
        save(glow_led((255, 255, 255)), 'hl_led_putih.png'); save(glow_soft((255, 236, 220)), 'hl_soft_putih.png')
    if 'scr' in a:
        save(home(), 'scr_home.png'); save(home(0.55), 'scr_home_dim.png'); save(scr_senyap(), 'scr_senyap.png')
        save(scr_terang(), 'scr_terang.png'); save(scr_cas(), 'scr_cas.png'); save(scr_black(), 'scr_black.png')
        save(home(wp=wallpaper((210, 228, 196), (120, 150, 110), (30, 40, 30))), 'scr_home_olive.png')
        save(home(wp=wallpaper((226, 236, 246), (140, 164, 196), (30, 36, 52))), 'scr_home_fog.png')
        save(home(wp=wallpaper((120, 120, 140), (50, 50, 64), (10, 10, 14))), 'scr_home_obsidian.png')
    if 'stage' in a:
        stage_bg(); stage_bg((40, 14, 16), (6, 3, 4), 'bg_merah.png'); stage_bg((44, 34, 30), (8, 7, 7), 'bg_hangat.png', cy=0.38)
        table_tex(); table_fade(); vignette(); spot(); spot((255, 120, 110), 'sorot_merah.png'); rim_streak()
    print('ok')
