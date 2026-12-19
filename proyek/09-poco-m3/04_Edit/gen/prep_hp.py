# prep_hp.py - procedural POCO M3 textures for the Poco M3 Short (body 162.3 x 77.3 x 9.6 mm).
# No freely licensed photo of the Poco M3 exists (Wikimedia Commons, Openverse, Unsplash, Pexels checked 2026-12-05), so
# the phone is drawn here, following press photos viewed only as reference (not in the video): leather-grain back in POCO
# Yellow / Cool Blue / Power Black, a large glossy black camera panel across the top with a raised inner island (three
# lenses in a column, LED flash, "SUPER TRIPLE CAMERA" printed vertically), and the POCO wordmark printed vertically on the
# panel (public-domain logo from 03_Aset/logo). Front: 6.53" screen with a waterdrop notch and a chin. Top edge: 3.5 mm
# jack, IR blaster, second speaker. Bottom: mic, USB-C, main speaker.
# *_anon = no POCO wordmark (brand hidden until "Ini POCO M3", scene 14).
# Outputs (04_Edit/tex): pm_front.png 1000x2100, pm_glass.png (notch + sheen overlay), pm_back_<warna>[_anon].png,
# pm_island.png + pm_island_rim.png (raised island cap, 480x480 canvas, island centred), pm_frame_<warna>.png,
# pm_side_l/r_<warna>.png 110x1880, pm_top/bottom_<warna>.png 740x110, screens scr_*.png 940x1960 (rounded).
#   python prep_hp.py [body] [scr]
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *
import tx

if os.name != 'nt':   # container test run: same look with local fonts
    I = '/usr/share/fonts/opentype/inter/'
    tx.FONTS.update({'poppins': '/tmp/fonts/Poppins-Bold.ttf', 'segoe': I + 'Inter-Regular.otf', 'segoe_sb': I + 'Inter-SemiBold.otf',
                     'segoe_b': I + 'Inter-Bold.otf', 'segoe_l': I + 'Inter-Light.otf', 'bahn': I + 'Inter-Medium.otf'})

TW, TH = 1000, 2100
MM = TW / 77.3                                   # 12.94 px per mm
R = 111                                          # 8.6 mm corner
S2 = 2
SCR = (30, 44, 970, 2004); SW, SH = SCR[2] - SCR[0], SCR[3] - SCR[1]     # 940 x 1960 screen
SR = 64
# name: (back base, back dark, back highlight, frame)
WARNA = {'kuning': ((250, 206, 22), (222, 166, 4), (255, 230, 96), (234, 184, 12)),
         'biru': ((46, 84, 182), (24, 48, 124), (96, 136, 226), (36, 68, 152)),
         'hitam': ((44, 45, 49), (17, 17, 19), (84, 86, 92), (30, 30, 33))}
PANEL = (71, 71, 929, 638); PR = 80                # glossy black camera panel on the back texture
ISL = (123, 116, 408, 593); IR = 60                # raised island (285 x 477) inside the panel
IW, IH = ISL[2] - ISL[0], ISL[3] - ISL[1]
CAN = 480                                        # square canvas for the raised cap (disc_stack)
LOGO_C = (792, 354); LOGO_LEN = 400              # POCO wordmark centre / length (vertical) on the back texture
BLACK = (8, 8, 9); WHITE = (244, 244, 240); YEL = (255, 212, 3)


def grain(w, h, seed=1, amt=1.0):
    """leather-like grain: blurred noise + light emboss, returned as (h, w) float offsets"""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, w)).astype(np.float32)
    im = Image.fromarray(((n * 34) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4))
    a = np.asarray(im, np.float32) - 128
    emb = a - np.roll(np.roll(a, 2, 0), 2, 1)
    return (emb * 0.22 + a * 0.10) * amt


def edge_shade(w, h, r, width=26, strength=0.20):
    """darkening towards the rounded edge (curved back) as an L mask"""
    m = rrmask(w, h, r)
    inner = m.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(width))
    return ImageChops.subtract(m, inner).point(lambda v: int(v * strength))


def body_base(col, dark, hi, seed=3, grain_amt=1.0, ang=58):
    a = lin(TW, TH, [(0, hi), (0.38, col), (1, dark)], ang=ang)
    g = grain(TW, TH, seed, grain_amt)
    a[..., :3] += g[..., None]
    im = arr2img(a)
    # soft studio sheen (diagonal band) + darker rounded edge
    sh = Image.new('L', (TW, TH), 0)
    ImageDraw.Draw(sh).polygon([(0.62 * TW, 0), (0.98 * TW, 0), (0.18 * TW, TH), (-0.18 * TW, TH)], fill=26)
    sh = sh.filter(ImageFilter.GaussianBlur(60))
    w_ = fill((TW, TH), (255, 255, 255)); w_.putalpha(sh); im = Image.alpha_composite(im, w_)
    k = fill((TW, TH), (0, 0, 0)); k.putalpha(edge_shade(TW, TH, R)); im = Image.alpha_composite(im, k)
    im.putalpha(rrmask(TW, TH, R))
    return im


def lens(d, im, cx, cy, ro, s):
    """camera lens at 'cx, cy' (unscaled px) with outer radius ro, drawn on a canvas scaled by s"""
    def e(r, col):
        d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=col)
    ring = arr2img(lin(int(2 * ro * s), int(2 * ro * s), [(0, (128, 130, 136)), (0.5, (60, 61, 66)), (1, (28, 28, 31))], ang=60))
    mk = Image.new('L', ring.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, ring.size[0] - 1, ring.size[1] - 1], fill=255)
    im.paste(ring, (int((cx - ro) * s), int((cy - ro) * s)), mk)
    e(ro - 5, (22, 22, 24)); e(ro - 10, (46, 47, 52)); e(ro - 14, (10, 10, 12))
    rg = ro - 22
    L = arr2img(radial_arr(int(2 * rg * s), int(2 * rg * s), [(0, (34, 84, 86)), (0.32, (14, 36, 42)), (0.7, (5, 8, 10)), (1, (20, 22, 26))], cx=0.42, cy=0.42))
    mk = Image.new('L', L.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, L.size[0] - 1, L.size[1] - 1], fill=255)
    im.paste(L, (int((cx - rg) * s), int((cy - rg) * s)), mk)
    e(rg * 0.33, (8, 10, 12))
    g = rg * 0.22; d.ellipse([(cx - rg * 0.48 - g / 2) * s, (cy - rg * 0.48 - g / 2) * s, (cx - rg * 0.48 + g / 2) * s, (cy - rg * 0.48 + g / 2) * s], fill=(190, 230, 228))
    g = rg * 0.10; d.ellipse([(cx + rg * 0.30 - g / 2) * s, (cy + rg * 0.36 - g / 2) * s, (cx + rg * 0.30 + g / 2) * s, (cy + rg * 0.36 + g / 2) * s], fill=(96, 150, 150))


def island_art():
    """raised camera island, IW x IH (lenses column, flash, vertical 'SUPER TRIPLE CAMERA')"""
    s = 3; w, h = IW * s, IH * s
    im = arr2img(lin(w, h, [(0, (26, 26, 28)), (0.45, (9, 9, 10)), (1, (16, 16, 18))], ang=75))
    im.putalpha(rrmask(w, h, IR * s))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([1 * s, 1 * s, w - 1 * s, h - 1 * s], IR * s, outline=(70, 71, 76), width=3 * s)
    d.rounded_rectangle([5 * s, 5 * s, w - 5 * s, h - 5 * s], (IR - 4) * s, outline=(30, 30, 33), width=2 * s)
    for cx, cy, ro in ((109, 98, 70), (109, 244, 63), (109, 387, 63)):
        lens(d, im, cx, cy, ro, s)
    # LED flash (vertical pill, warm) top right
    fx, fy, hw, hh = 222, 86, 19, 35
    d.rounded_rectangle([(fx - hw - 5) * s, (fy - hh - 5) * s, (fx + hw + 5) * s, (fy + hh + 5) * s], (hw + 5) * s, fill=(54, 54, 58))
    fl = arr2img(lin(2 * hw * s, 2 * hh * s, [(0, (255, 246, 214)), (0.5, (236, 214, 150)), (1, (206, 178, 108))], ang=90))
    im.paste(fl, ((fx - hw) * s, (fy - hh) * s), rrmask(2 * hw * s, 2 * hh * s, hw * s))
    for k in range(5):
        y = (fy - hh + 10 + k * 13) * s; d.line([(fx - hw + 6) * s, y, (fx + hw - 6) * s, y], fill=(214, 190, 128), width=1 * s)
    # vertical print, reads bottom -> top
    f = F('segoe_sb', 17 * s); txt = 'SUPER TRIPLE CAMERA'
    tw = int(text_size(txt, f, tracking=3 * s)) + 8 * s
    t = Image.new('RGBA', (tw, 26 * s), (0, 0, 0, 0)); draw_text(ImageDraw.Draw(t), (4 * s, 0), txt, f, (150, 150, 155), tracking=3 * s)
    t = t.rotate(90, expand=True)
    im.alpha_composite(t, (int(212 * s - t.width / 2), int(318 * s - t.height / 2)))
    # faint glass sheen
    sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).polygon([(0.55 * w, 0), (0.95 * w, 0), (0.25 * w, h), (-0.15 * w, h)], fill=20)
    sh = ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(10 * s)), rrmask(w, h, IR * s))
    g = fill((w, h), (255, 255, 255)); g.putalpha(sh); im = Image.alpha_composite(im, g)
    return im.resize((IW, IH), Image.LANCZOS)


def island_cap():
    im = Image.new('RGBA', (CAN, CAN), (0, 0, 0, 0)); im.alpha_composite(island_art(), ((CAN - IW) // 2, (CAN - IH) // 2)); return im


def island_rim():
    im = Image.new('RGBA', (CAN, CAN), (0, 0, 0, 0)); x0, y0 = (CAN - IW) // 2, (CAN - IH) // 2
    ImageDraw.Draw(im).rounded_rectangle([x0, y0, x0 + IW - 1, y0 + IH - 1], IR, fill=(20, 20, 22, 255)); return im


def logo_poco(length, col=(218, 218, 222)):
    """POCO wordmark (public domain, 03_Aset/logo) tinted, rotated to read bottom -> top"""
    lg = Image.open(P_ROOT + '03_Aset/logo/logo_poco_putih_pd.png').convert('RGBA')
    hgt = int(round(length * lg.height / lg.width)); lg = lg.resize((length, hgt), Image.LANCZOS)
    g = arr2img(lin(length, hgt, [(0, tuple(min(255, v + 22) for v in col)), (0.5, col), (1, tuple(v - 30 for v in col))], ang=20))
    g.putalpha(lg.getchannel('A'))
    return g.rotate(90, expand=True)


def panel():
    s = S2; x0, y0, x1, y1 = PANEL; w, h = (x1 - x0) * s, (y1 - y0) * s
    im = arr2img(lin(w, h, [(0, (34, 34, 37)), (0.30, (11, 11, 12)), (0.75, (6, 6, 7)), (1, (18, 18, 20))], ang=68))
    im.putalpha(rrmask(w, h, PR * s))
    sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).polygon([(0.30 * w, 0), (0.55 * w, 0), (0.18 * w, h), (-0.07 * w, h)], fill=30)
    sh = ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(16 * s)), rrmask(w, h, PR * s))
    g = fill((w, h), (255, 255, 255)); g.putalpha(sh); im = Image.alpha_composite(im, g)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], PR * s, outline=(58, 58, 62), width=3 * s)
    return im.resize((x1 - x0, y1 - y0), Image.LANCZOS)


def back(warna='kuning', anon=True):
    col, dark, hi, _ = WARNA[warna]
    im = body_base(col, dark, hi, seed={'kuning': 3, 'biru': 4, 'hitam': 5}[warna])
    pm = Image.new('L', (TW, TH), 0); ImageDraw.Draw(pm).rounded_rectangle(list(PANEL), PR, fill=255)
    im.alpha_composite(shadow(pm, 6, (0, 3), 0.30))
    im.alpha_composite(panel(), PANEL[:2])
    isl = island_art()
    m = Image.new('L', (TW, TH), 0); ImageDraw.Draw(m).rounded_rectangle(list(ISL), IR, fill=255)
    im.alpha_composite(shadow(m, 8, (2, 6), 0.55)); im.alpha_composite(isl, ISL[:2])
    if not anon:
        lg = logo_poco(LOGO_LEN); im.alpha_composite(lg, (LOGO_C[0] - lg.width // 2, LOGO_C[1] - lg.height // 2))
    return im


def front(warna='kuning'):
    fr = WARNA[warna][3]
    im = fill((TW, TH), fr); im.putalpha(rrmask(TW, TH, R))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([5, 5, TW - 6, TH - 6], R - 5, fill=(7, 7, 8))
    d.rounded_rectangle(list(SCR), SR, fill=(2, 2, 3))
    d.rounded_rectangle([436, 17, 564, 25], 4, fill=(36, 36, 39))           # earpiece slit
    return im


def notch_poly():
    pts = [(424, 38)]
    for k in range(1, 13):                      # left shoulder, cosine ease
        t = k / 12.0; pts.append((424 + 48 * t, 44 + 16 * (1 - math.cos(math.pi * t)) / 2))
    for a in range(200, -21, -6):               # drop circle around (500, 70) r 30
        r = math.radians(a); pts.append((500 + 30 * math.cos(r), 70 - 30 * math.sin(r) * -1))
    for k in range(0, 13):                      # right shoulder
        t = k / 12.0; pts.append((528 + 48 * t, 60 - 16 * (1 - math.cos(math.pi * t)) / 2))
    pts.append((576, 38))
    return pts


def glass():
    s = 4; im = Image.new('RGBA', (TW * s, TH * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(x * s, y * s) for x, y in notch_poly()], fill=(0, 0, 0, 255))
    cx, cy = 500, 72
    d.ellipse([(cx - 13) * s, (cy - 13) * s, (cx + 13) * s, (cy + 13) * s], fill=(16, 18, 30, 255))
    d.ellipse([(cx - 6) * s, (cy - 6) * s, (cx + 6) * s, (cy + 6) * s], fill=(30, 38, 70, 255))
    d.ellipse([(cx - 5) * s, (cy - 8) * s, (cx - 1) * s, (cy - 4) * s], fill=(130, 150, 210, 255))
    im = im.resize((TW, TH), Image.LANCZOS)
    sh = Image.new('L', (TW, TH), 0); ImageDraw.Draw(sh).polygon([(0.55 * TW, 0), (0.85 * TW, 0), (0.25 * TW, TH), (-0.05 * TW, TH)], fill=15)
    sh = ImageChops.multiply(sh, rrmask(TW, TH, SR, box=list(SCR)))
    g = fill((TW, TH), (255, 255, 255)); g.putalpha(sh)
    return Image.alpha_composite(im, g)


def frame_tex(warna='kuning'):
    im = fill((TW, TH), WARNA[warna][3]); im.putalpha(rrmask(TW, TH, R)); return im


def strip(w, h, col, items, horiz=False):
    a = lin(w, h, [(0, tuple(max(0, v - 34) for v in col)), (0.5, tuple(min(255, v + 20) for v in col)), (1, tuple(max(0, v - 38) for v in col))],
            ang=0 if not horiz else 90)
    im = arr2img(a); d = ImageDraw.Draw(im); L = h if not horiz else w
    dk = tuple(max(0, v - 46) for v in col)
    for kind, pf, sz in items:
        c = pf * L
        if not horiz: x0, x1, y0, y1 = w * 0.22, w * 0.78, c - sz / 2, c + sz / 2
        else: x0, x1, y0, y1 = c - sz / 2, c + sz / 2, h * 0.28, h * 0.72
        if kind == 'btn':
            d.rounded_rectangle([x0, y0, x1, y1], 16, fill=tuple(min(255, v + 14) for v in col), outline=dk, width=3)
        elif kind == 'fp':          # power key with fingerprint reader: flat, darker, thin chrome edge
            d.rounded_rectangle([x0, y0, x1, y1], 14, fill=tuple(max(0, v - 60) for v in col), outline=(200, 200, 204), width=2)
        elif kind == 'sim':
            d.rounded_rectangle([x0 + 6, y0, x1 - 6, y1], 10, outline=dk, width=3)
            d.ellipse([w / 2 - 6, y1 - 26, w / 2 + 6, y1 - 14], fill=(30, 30, 32))
        elif kind == 'usb':
            d.rounded_rectangle([x0, y0 + 6, x1, y1 - 6], 18, fill=(16, 16, 18)); d.rounded_rectangle([x0 + 16, h / 2 - 4, x1 - 16, h / 2 + 4], 4, fill=(70, 70, 74))
        elif kind == 'jack':
            d.ellipse([c - sz / 2, h / 2 - sz / 2, c + sz / 2, h / 2 + sz / 2], fill=(18, 18, 20)); d.ellipse([c - sz / 2 + 7, h / 2 - sz / 2 + 7, c + sz / 2 - 7, h / 2 + sz / 2 - 7], fill=(6, 6, 7))
        elif kind == 'ir':
            d.rounded_rectangle([c - sz / 2, h / 2 - 11, c + sz / 2, h / 2 + 11], 11, fill=(26, 8, 10)); d.rounded_rectangle([c - sz / 2 + 6, h / 2 - 5, c + sz / 2 - 6, h / 2 + 3], 4, fill=(70, 22, 26))
        elif kind == 'grill':
            n = 6
            for k in range(n):
                cx_ = c - sz / 2 + k * sz / (n - 1.0); d.ellipse([cx_ - 7, h / 2 - 7, cx_ + 7, h / 2 + 7], fill=(18, 18, 20))
        elif kind == 'hole':
            d.ellipse([c - 6, h / 2 - 6, c + 6, h / 2 + 6], fill=(18, 18, 20))
    return im


# ------------------------------------------------------------------ screens 940 x 1960 (own design, no MIUI artwork)
def scr_canvas(col=(0, 0, 0)):
    return fill((SW, SH), col)


def rounded(im):
    im = im.convert('RGBA'); im.putalpha(ImageChops.multiply(im.getchannel('A'), rrmask(SW, SH, SR))); return im


def status(d, col=(240, 240, 240), batt=0.9, jam='10:39'):
    d.text((64, 30), jam, font=F('segoe_sb', 38), fill=col)
    for k in range(4): d.rectangle([700 + k * 14, 66 - k * 8, 709 + k * 14, 74], fill=col)
    d.rounded_rectangle([780, 42, 850, 76], 8, outline=col, width=3); d.rectangle([852, 52, 857, 66], fill=col)
    bc = col if batt > 0.2 else (255, 70, 60)
    d.rounded_rectangle([785, 47, 785 + int(60 * batt), 71], 4, fill=bc)


def wallpaper(dim=0.0):
    a = lin(SW, SH, [(0, (255, 214, 40)), (0.45, (238, 160, 10)), (1, (24, 22, 20))], ang=100)
    im = arr2img(a); d = ImageDraw.Draw(im)
    for (x, y, r, al) in ((760, 420, 420, 60), (140, 1160, 520, 46), (620, 1600, 360, 40)):
        b = Image.new('L', (SW, SH), 0); ImageDraw.Draw(b).ellipse([x - r, y - r, x + r, y + r], fill=al)
        k = fill((SW, SH), (20, 18, 16)); k.putalpha(b.filter(ImageFilter.GaussianBlur(90))); im = Image.alpha_composite(im, k)
    if dim: k = fill((SW, SH), (0, 0, 0)); k.putalpha(int(255 * dim)); im = Image.alpha_composite(im, k)
    return im


APPS = [((66, 160, 255), 'tel'), ((80, 200, 120), 'msg'), ((250, 250, 250), 'cam'), ((255, 120, 80), 'gal'),
        ((120, 120, 130), 'set'), ((255, 80, 120), 'mus'), ((150, 100, 255), 'game'), ((40, 180, 230), 'web'),
        ((255, 190, 40), 'note'), ((60, 60, 70), 'clock'), ((90, 210, 200), 'map'), ((240, 90, 90), 'vid')]


def app_icon(col, kind, sz=150):
    im = Image.new('RGBA', (sz * 2, sz * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = 2
    d.rounded_rectangle([0, 0, sz * s - 1, sz * s - 1], 40 * s, fill=col)
    w = (255, 255, 255) if sum(col) < 600 else (40, 40, 44); c = sz  # centre (scaled)
    if kind == 'tel': d.rounded_rectangle([c - 26 * s, c - 44 * s, c + 26 * s, c + 44 * s], 12 * s, outline=w, width=8 * s)
    elif kind == 'msg': d.rounded_rectangle([c - 50 * s, c - 36 * s, c + 50 * s, c + 30 * s], 20 * s, fill=w); d.polygon([(c - 30 * s, c + 26 * s), (c - 40 * s, c + 52 * s), (c - 6 * s, c + 28 * s)], fill=w)
    elif kind == 'cam': d.ellipse([c - 40 * s, c - 40 * s, c + 40 * s, c + 40 * s], outline=w, width=12 * s); d.ellipse([c - 14 * s, c - 14 * s, c + 14 * s, c + 14 * s], fill=w)
    elif kind == 'gal': d.polygon([(c - 50 * s, c + 36 * s), (c - 10 * s, c - 20 * s), (c + 20 * s, c + 20 * s), (c + 34 * s, c), (c + 54 * s, c + 36 * s)], fill=w); d.ellipse([c + 14 * s, c - 46 * s, c + 40 * s, c - 20 * s], fill=w)
    elif kind == 'set':
        d.ellipse([c - 44 * s, c - 44 * s, c + 44 * s, c + 44 * s], outline=w, width=14 * s); d.ellipse([c - 12 * s, c - 12 * s, c + 12 * s, c + 12 * s], fill=w)
    elif kind == 'mus': d.ellipse([c - 44 * s, c + 8 * s, c - 8 * s, c + 44 * s], fill=w); d.rectangle([c - 16 * s, c - 46 * s, c - 6 * s, c + 26 * s], fill=w); d.polygon([(c - 6 * s, c - 46 * s), (c + 40 * s, c - 30 * s), (c + 40 * s, c - 14 * s), (c - 6 * s, c - 28 * s)], fill=w)
    elif kind == 'game': d.rounded_rectangle([c - 58 * s, c - 28 * s, c + 58 * s, c + 32 * s], 30 * s, fill=w); d.rectangle([c - 38 * s, c - 4 * s, c - 14 * s, c + 6 * s], fill=col); d.rectangle([c - 31 * s, c - 12 * s, c - 21 * s, c + 14 * s], fill=col); d.ellipse([c + 20 * s, c - 8 * s, c + 34 * s, c + 6 * s], fill=col)
    elif kind == 'web': d.ellipse([c - 44 * s, c - 44 * s, c + 44 * s, c + 44 * s], outline=w, width=9 * s); d.line([c - 44 * s, c, c + 44 * s, c], fill=w, width=7 * s); d.ellipse([c - 18 * s, c - 44 * s, c + 18 * s, c + 44 * s], outline=w, width=7 * s)
    elif kind == 'note': d.rounded_rectangle([c - 36 * s, c - 46 * s, c + 36 * s, c + 46 * s], 10 * s, fill=w); [d.line([c - 22 * s, c + k * s, c + 22 * s, c + k * s], fill=col, width=6 * s) for k in (-22, -2, 18)]
    elif kind == 'clock': d.ellipse([c - 44 * s, c - 44 * s, c + 44 * s, c + 44 * s], outline=w, width=9 * s); d.line([c, c, c, c - 28 * s], fill=w, width=8 * s); d.line([c, c, c + 22 * s, c + 8 * s], fill=w, width=8 * s)
    elif kind == 'map': d.polygon([(c, c + 50 * s), (c - 36 * s, c - 6 * s), (c + 36 * s, c - 6 * s)], fill=w); d.ellipse([c - 36 * s, c - 46 * s, c + 36 * s, c + 26 * s], fill=w); d.ellipse([c - 13 * s, c - 23 * s, c + 13 * s, c + 3 * s], fill=col)
    elif kind == 'vid': d.polygon([(c - 26 * s, c - 40 * s), (c - 26 * s, c + 40 * s), (c + 42 * s, c)], fill=w)
    return im.resize((sz, sz), Image.LANCZOS)


def home(dim=0.0):
    im = wallpaper(); d = ImageDraw.Draw(im)
    status(d)
    d.text((SW / 2, 300), '10:39', font=F('poppins', 210), fill=WHITE, anchor='mm')
    d.text((SW / 2, 440), 'Sabtu, 5 Desember', font=F('segoe_sb', 46), fill=(255, 255, 255), anchor='mm')
    sz, gx, gy = 150, 70, 1010
    for i, (col, kind) in enumerate(APPS):
        x = gx + (i % 4) * ((SW - 2 * gx - sz) / 3.0); y = gy + (i // 4) * 220
        ic = app_icon(col, kind, sz); im.alpha_composite(shadow(ic.getchannel('A').copy(), 10, (0, 6), 0.35).crop((0, 0, sz, sz)) if False else ic, (int(x), int(y)))
    dock = Image.new('RGBA', (SW - 80, 220), (255, 255, 255, 60)); dm = rrmask(SW - 80, 220, 70)
    im.paste(dock, (40, SH - 300), dm)
    for i, (col, kind) in enumerate(APPS[:4]):
        im.alpha_composite(app_icon(col, kind, 140), (int(84 + i * 210), SH - 260))
    if dim: k = fill((SW, SH), (0, 0, 0)); k.putalpha(int(255 * dim)); im = Image.alpha_composite(im, k)
    return rounded(im)


if __name__ == '__main__':
    import sys
    a = sys.argv[1:] or ['body', 'scr']
    if 'body' in a:
        save(island_cap(), 'pm_island.png'); save(island_rim(), 'pm_island_rim.png')
        save(glass(), 'pm_glass.png')
        for wn in WARNA:
            save(back(wn, True), 'pm_back_%s_anon.png' % wn); save(back(wn, False), 'pm_back_%s.png' % wn)
            save(front(wn), 'pm_front_%s.png' % wn); save(frame_tex(wn), 'pm_frame_%s.png' % wn)
            C = WARNA[wn][3]
            save(strip(110, 1880, C, [('btn', 0.27, 230), ('fp', 0.44, 150)]), 'pm_side_r_%s.png' % wn)
            save(strip(110, 1880, C, [('sim', 0.26, 200)]), 'pm_side_l_%s.png' % wn)
            save(strip(740, 110, C, [('jack', 0.22, 50), ('ir', 0.42, 40), ('hole', 0.56, 0), ('grill', 0.76, 110)], horiz=True), 'pm_top_%s.png' % wn)
            save(strip(740, 110, C, [('hole', 0.24, 0), ('usb', 0.5, 112), ('grill', 0.76, 120)], horiz=True), 'pm_bottom_%s.png' % wn)
    if 'scr' in a:
        save(home(), 'scr_home.png'); save(home(0.6), 'scr_home_dim.png'); save(rounded(scr_canvas()), 'scr_black.png')
    print('ok')
