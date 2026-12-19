# prep_hp.py - procedural Nothing Phone (4a) Pro textures (body 163.66 x 76.62 x 7.95 mm, official support page).
# Design read from the reference photos in 03_Aset/referensi (reference only, not in the video): aluminium unibody, wide
# camera island with a clear window over a machined plate: main camera top-left, flash + sensor, periscope pill bottom-left,
# round Glyph Matrix (137 LEDs = 13x13 grid inside radius 6.5) on the right, red square, slot. Front: flat 6.83" screen,
# thin bezel, centre punch-hole.
# *_anon = no name text on the back (identity hidden until "Namanya Nothing Phone (4a) Pro").
# Outputs (04_Edit/tex): np_front.png 1000x2136, np_glass.png (punch hole + sheen overlay), np_back[_anon].png,
# np_island.png 880x632 (raised island cap), np_island_rim.png, np_frame.png, np_side_l/r.png, np_top/bottom.png,
# mx_<pattern>.png 380x380 lit LEDs, screens scr_*.png 948x2084 (rounded).
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *

TW, TH = 1000, 2136
R = 144                                   # 11 mm corner
BZ = 26                                   # bezel -> screen box
SCR = (BZ, BZ, TW - BZ, TH - BZ); SW, SH = SCR[2] - SCR[0], SCR[3] - SCR[1]     # 948 x 2084
SR = 118
ALU = (222, 224, 227); ALU_D = (196, 199, 204)
RED = (215, 25, 33); WHITE = (242, 242, 238); BLACK = (8, 8, 9)
IS_X, IS_Y, IS_W, IS_H = 60, 36, 880, 632  # island box on the back texture (as seen from behind)
MX_C = (657, 236); MX_R = 172             # matrix centre/radius inside the island texture
S2 = 2


def alu_base(w, h, r, col=ALU, dark=ALU_D, seed=1, ang=60):
    rng = np.random.default_rng(seed)
    a = lin(w, h, [(0, tuple(min(255, v + 12) for v in col)), (0.55, col), (1, dark)], ang=ang)
    n = rng.normal(0, 1, (h, w)).astype(np.float32)
    n = np.array(Image.fromarray(((n * 20) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)), np.float32) - 128
    a[..., :3] += n[..., None] * 0.25
    im = arr2img(a); m = rrmask(w, h, r)
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(9)))
    hl = fill(im.size, (255, 255, 255)); hl.putalpha(edge.point(lambda v: int(v * 0.5)))
    im = Image.alpha_composite(im, hl); im.putalpha(m)
    return im


# ------------------------------------------------------------------ matrix (13x13, radius 6.5 -> 137 LEDs)
LEDS = [(r, c) for r in range(13) for c in range(13) if math.hypot(r - 6, c - 6) <= 6.5]
assert len(LEDS) == 137
PITCH = 2 * MX_R * 0.9 / 13.0


def led_xy(r, c, cx, cy):
    return cx + (c - 6) * PITCH, cy + (r - 6) * PITCH


def pat(rows):
    """13 strings ('#' = lit) -> set of (r, c) inside the circle"""
    rows = [x.ljust(13, '.') for x in rows] + ['.' * 13] * (13 - len(rows))
    return {(r, c) for r in range(13) for c in range(13) if rows[r][c] == '#' and (r, c) in set(LEDS)}


D35 = {'0': ['###', '#.#', '#.#', '#.#', '###'], '1': ['.#.', '##.', '.#.', '.#.', '###'], '2': ['###', '..#', '###', '#..', '###'],
       '3': ['###', '..#', '###', '..#', '###'], '4': ['#.#', '#.#', '###', '..#', '..#'], '5': ['###', '#..', '###', '..#', '###'],
       '6': ['###', '#..', '###', '#.#', '###'], '7': ['###', '..#', '.#.', '.#.', '.#.'], '8': ['###', '#.#', '###', '#.#', '###'],
       '9': ['###', '#.#', '###', '..#', '###'], 'A': ['.#.', '#.#', '###', '#.#', '#.#'], ':': ['.', '#', '.', '#', '.']}


def digits(s, r0, c0, gap=1):
    out = set(); c = c0
    for ch in s:
        g = D35[ch]
        for r, row in enumerate(g):
            for k, v in enumerate(row):
                if v == '#': out.add((r0 + r, c + k))
        c += len(g[0]) + gap
    return {p for p in out if p in set(LEDS)}


def disc(cx, cy, rad):
    return {(r, c) for r, c in LEDS if math.hypot(r - cy, c - cx) <= rad}


def ring_order():
    """outer ring LEDs clockwise from 12 o'clock"""
    ring = [(r, c) for r, c in LEDS if math.hypot(r - 6, c - 6) > 5.2]
    return sorted(ring, key=lambda p: (math.atan2(p[1] - 6, -(p[0] - 6)) % (2 * math.pi)))


def spiral_order():
    return sorted(LEDS, key=lambda p: (round(math.hypot(p[0] - 6, p[1] - 6) * 1.2), math.atan2(p[1] - 6, -(p[0] - 6)) % (2 * math.pi)))


HEART = pat(['', '', '...##...##', '..####.####', '..#########', '..#########', '...#######', '....#####', '.....###', '......#'])
HEART_S = pat(['', '', '', '....##.##', '...#######', '...#######', '....#####', '.....###', '......#'])
SMILE = pat(['', '', '', '....#...#', '....#...#', '', '', '..#.......#', '...#.....#', '....#####'])
ENVELOPE = pat(['', '', '', '.###########', '.##.......##', '.#.#.....#.#', '.#..#...#..#', '.#...#.#...#', '.#....#....#', '.###########'])
MAGNIFY = pat(['', '..#####', '.##...##', '.#.....#', '.#.....#', '.#.....#', '.##...##', '..#####.#', '........#', '.........#', '..........#'])
DROP = pat(['', '......#', '.....###', '.....###', '....#####', '...#######', '...#######', '...#######', '....#####', '.....###'])
SUN = pat(['', '......#', '..#.......#', '.....###', '....#####', '.#..#####..#', '....#####', '.....###', '..#.......#', '......#'])
BELL_X = pat(['', '......#', '.....###', '....#####', '....#####', '....#####', '...#######', '...#######', '', '......#'])
WAVE = pat(['', '', '......#', '....#.#.#', '..#.#.#.#.#', '#.#.#.#.#.#.#', '..#.#.#.#.#', '....#.#.#', '......#'])
DOLLAR = pat(['', '......#', '....####', '...#.#', '...#.#', '....###', '......#.#', '......#.#', '...####', '......#'])
CROSS = pat(['', '', '..#.......#', '...#.....#', '....#...#', '.....#.#', '......#', '.....#.#', '....#...#', '...#.....#', '..#.......#'])
BATTERY = lambda k: ({(r, c) for r in (4, 8) for c in range(2, 11)} | {(r, c) for r in range(4, 9) for c in (2, 10)} |
                     {(r, 11) for r in (5, 6, 7)} | {(r, c) for r in (5, 6, 7) for c in range(4, 4 + k)})
CLOCK = digits('10', 1, 3) | digits('39', 7, 3)
N137 = digits('137', 4, 1)
FOUR_A = digits('4A', 4, 3)


def moon(phase):
    """phase 0..1: lit part of a disc of radius 4.6 (0.25 crescent, 0.5 half, 0.75 gibbous, 1 full)"""
    d = disc(6, 6, 4.6)
    if phase >= 1: return d
    off = phase * 9.2
    return {p for p in d if math.hypot(p[0] - 6, p[1] - (6 - off)) > 4.6}


def timer(frac):
    ro = ring_order(); n = int(round(len(ro) * frac))
    return set(ro[:n]) | digits('25', 4, 4)


def dots(k):
    return {(6, c) for c in (3, 6, 9)[:k]} | {(7, c) for c in (3, 6, 9)[:k]}


def matrix_png(lit, name, color=WHITE, size=380, glow_r=9):
    """lit LEDs only (transparent elsewhere) with a soft LED glow, centred: drawn at the island pixel scale"""
    im = Image.new('RGBA', (size * S2, size * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = cy = size * S2 / 2.0; q = 7.5 * S2
    for r, c in lit:
        x, y = led_xy(r, c, cx / S2, cy / S2); x *= S2; y *= S2
        d.rounded_rectangle([x - q, y - q, x + q, y + q], 3 * S2, fill=tuple(color) + (255,))
    im = im.resize((size, size), Image.LANCZOS)
    im = glow(im, glow_r, 1.25)
    save(im, 'mx_%s.png' % name)


# ------------------------------------------------------------------ island
def island(anon=True):
    s = S2; w, h = IS_W * s, IS_H * s
    im = alu_base(w, h, 150 * s, col=(214, 216, 220), dark=(176, 179, 186), seed=4, ang=110)
    d = ImageDraw.Draw(im)
    # inner clear window over a machined plate
    ix0, iy0, ix1, iy1 = 22 * s, 22 * s, w - 22 * s, h - 22 * s
    plate = lin(ix1 - ix0, iy1 - iy0, [(0, (238, 239, 241)), (1, (214, 216, 220))], ang=70)
    P_ = arr2img(plate); m = rrmask(ix1 - ix0, iy1 - iy0, 128 * s)
    im.paste(P_, (ix0, iy0), m)
    d.rounded_rectangle([ix0, iy0, ix1, iy1], 128 * s, outline=(150, 152, 158), width=3 * s)
    # machined grooves + screws
    for (x0, y0, x1, y1) in ((330, 300, 560, 300), (560, 300, 600, 340), (500, 470, 560, 470), (90, 300, 140, 300)):
        d.line([x0 * s, y0 * s, x1 * s, y1 * s], fill=(176, 178, 184), width=3 * s)
    for (x, y) in ((70, 70), (810, 70), (70, 562), (810, 562), (560, 590), (470, 300)):
        d.ellipse([(x - 13) * s, (y - 13) * s, (x + 13) * s, (y + 13) * s], fill=(160, 162, 168))
        d.ellipse([(x - 9) * s, (y - 9) * s, (x + 9) * s, (y + 9) * s], fill=(120, 122, 128))
        d.line([(x - 6) * s, y * s, (x + 6) * s, y * s], fill=(70, 70, 74), width=2 * s); d.line([x * s, (y - 6) * s, x * s, (y + 6) * s], fill=(70, 70, 74), width=2 * s)

    def lens(cx, cy, r_out, r_in, glass):
        d.ellipse([(cx - r_out) * s, (cy - r_out) * s, (cx + r_out) * s, (cy + r_out) * s], fill=(120, 124, 132))
        d.ellipse([(cx - r_out + 6) * s, (cy - r_out + 6) * s, (cx + r_out - 6) * s, (cy + r_out - 6) * s], fill=(196, 199, 205))
        d.ellipse([(cx - r_in - 12) * s, (cy - r_in - 12) * s, (cx + r_in + 12) * s, (cy + r_in + 12) * s], fill=(14, 14, 16))
        L = arr2img(radial_arr(2 * r_in * s, 2 * r_in * s, [(0, (52, 60, 98)), (0.3, (20, 22, 38)), (0.75, (6, 6, 8)), (1, (26, 26, 30))]))
        mk = Image.new('L', L.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, L.size[0] - 1, L.size[1] - 1], fill=255)
        im.paste(L, (int((cx - r_in) * s), int((cy - r_in) * s)), mk)
        g = r_in * 0.28
        d.ellipse([(cx - r_in * 0.45 - g / 2) * s, (cy - r_in * 0.45 - g / 2) * s, (cx - r_in * 0.45 + g / 2) * s, (cy - r_in * 0.45 + g / 2) * s], fill=(210, 220, 255))
    lens(206, 176, 108, 64, True)
    # flash + sensor
    d.ellipse([(377 - 24) * s, (117 - 24) * s, (377 + 24) * s, (117 + 24) * s], fill=(150, 152, 158))
    d.ellipse([(377 - 17) * s, (117 - 17) * s, (377 + 17) * s, (117 + 17) * s], fill=(246, 236, 200))
    d.ellipse([(377 - 18) * s, (231 - 18) * s, (377 + 18) * s, (231 + 18) * s], fill=(150, 152, 158))
    d.ellipse([(377 - 11) * s, (231 - 11) * s, (377 + 11) * s, (231 + 11) * s], fill=(20, 20, 24))
    # periscope pill
    d.rounded_rectangle([85 * s, 345 * s, 463 * s, 534 * s], 95 * s, fill=(120, 124, 132))
    d.rounded_rectangle([92 * s, 352 * s, 456 * s, 527 * s], 88 * s, fill=(196, 199, 205))
    d.rounded_rectangle([104 * s, 364 * s, 444 * s, 515 * s], 76 * s, fill=(14, 14, 16))
    for cx in (176, 352):
        d.ellipse([(cx - 40) * s, (440 - 40) * s, (cx + 40) * s, (440 + 40) * s], fill=(40, 42, 48))
        L = arr2img(radial_arr(56 * s, 56 * s, [(0, (60, 66, 110)), (0.4, (18, 20, 34)), (1, (6, 6, 8))]))
        mk = Image.new('L', L.size, 0); ImageDraw.Draw(mk).ellipse([0, 0, L.size[0] - 1, L.size[1] - 1], fill=255)
        im.paste(L, ((cx - 28) * s, (440 - 28) * s), mk)
        d.ellipse([(cx - 14) * s, (440 - 14) * s, (cx - 6) * s, (440 - 6) * s], fill=(200, 210, 255))
    # matrix: metal ring, black glass, unlit LEDs
    cx, cy = MX_C
    d.ellipse([(cx - MX_R - 10) * s, (cy - MX_R - 10) * s, (cx + MX_R + 10) * s, (cy + MX_R + 10) * s], fill=(130, 133, 140))
    d.ellipse([(cx - MX_R) * s, (cy - MX_R) * s, (cx + MX_R) * s, (cy + MX_R) * s], fill=(10, 10, 12))
    for r, c in LEDS:
        x, y = led_xy(r, c, cx, cy); q = 7.5
        d.rounded_rectangle([(x - q) * s, (y - q) * s, (x + q) * s, (y + q) * s], 3 * s, fill=(40, 40, 44))
    # red square + slot
    d.rectangle([(800 - 21) * s, (431 - 21) * s, (800 + 21) * s, (431 + 21) * s], fill=RED)
    d.rounded_rectangle([571 * s, 523 * s, 738 * s, 561 * s], 19 * s, fill=(176, 178, 184))
    d.rounded_rectangle([579 * s, 530 * s, 730 * s, 554 * s], 12 * s, fill=(236, 237, 240))
    # glass sheen over the window
    sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).polygon([(0.15 * w, 0), (0.42 * w, 0), (0.22 * w, h), (-0.05 * w, h)], fill=38)
    sh = ImageChops.multiply(sh, rrmask(w, h, 150 * s)); g = fill((w, h), (255, 255, 255)); g.putalpha(sh)
    im = Image.alpha_composite(im, g)
    return im.resize((IS_W, IS_H), Image.LANCZOS)


def island_rim():
    im = fill((IS_W, IS_H), (168, 171, 178)); im.putalpha(rrmask(IS_W, IS_H, 150)); return im


# ------------------------------------------------------------------ body faces
def back(anon=True, col=ALU, dark=ALU_D):
    im = alu_base(TW * S2, TH * S2, R * S2, col=col, dark=dark, seed=3)
    d = ImageDraw.Draw(im); s = S2
    isl = island(anon).resize((IS_W * s, IS_H * s))
    sh = shadow(rrmask(IS_W * s, IS_H * s, 150 * s), 14 * s, (0, 10 * s), 0.35)
    im.alpha_composite(sh, (IS_X * s, IS_Y * s)); im.alpha_composite(isl, (IS_X * s, IS_Y * s))
    # engraved charging circle bottom-left, small lines (regulatory area, illegible)
    d.ellipse([(110 - 46) * s, (1990 - 46) * s, (110 + 46) * s, (1990 + 46) * s], outline=tuple(v - 22 for v in dark), width=3 * s)
    rg = Image.new('RGBA', (360 * s, 90 * s), (0, 0, 0, 0)); dr = ImageDraw.Draw(rg)
    for k in range(4): dr.rounded_rectangle([0, k * 22 * s, (300 - k * 50) * s, (k * 22 + 8) * s], 4 * s, fill=tuple(v - 40 for v in dark) + (150,))
    rg = rg.rotate(90, expand=True); im.alpha_composite(rg, (820 * s, 1500 * s))
    if not anon:
        t = dot_text('NOTHING', dot=7 * s, gap=3 * s, color=tuple(v - 70 for v in dark)).rotate(90, expand=True)
        im.alpha_composite(t, (118 * s, 1560 * s))
    return im.resize((TW, TH), Image.LANCZOS)


def front():
    s = S2
    im = alu_base(TW * s, TH * s, R * s, col=(200, 203, 208), dark=(160, 164, 170), seed=5)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([7 * s, 7 * s, (TW - 7) * s, (TH - 7) * s], (R - 7) * s, fill=(6, 6, 7))
    d.rounded_rectangle([SCR[0] * s, SCR[1] * s, SCR[2] * s, SCR[3] * s], SR * s, fill=(2, 2, 3))
    return im.resize((TW, TH), Image.LANCZOS)


def glass():
    """front overlay: punch-hole camera + faint diagonal sheen (merged over the screen content)"""
    s = S2; im = Image.new('RGBA', (TW * s, TH * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = 500, 76
    d.ellipse([(cx - 21) * s, (cy - 21) * s, (cx + 21) * s, (cy + 21) * s], fill=(0, 0, 0, 255))
    d.ellipse([(cx - 9) * s, (cy - 9) * s, (cx + 9) * s, (cy + 9) * s], fill=(26, 30, 52, 255))
    d.ellipse([(cx - 5) * s, (cy - 7) * s, (cx - 1) * s, (cy - 3) * s], fill=(120, 130, 190, 255))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).polygon([(0.55 * TW * s, 0), (0.85 * TW * s, 0), (0.25 * TW * s, TH * s), (-0.05 * TW * s, TH * s)], fill=16)
    sh = ImageChops.multiply(sh, rrmask(TW * s, TH * s, R * s, box=[SCR[0] * s, SCR[1] * s, SCR[2] * s, SCR[3] * s]))
    g = fill(im.size, (255, 255, 255)); g.putalpha(sh)
    im = Image.alpha_composite(im, g)
    return im.resize((TW, TH), Image.LANCZOS)


def frame_tex():
    im = fill((TW, TH), (190, 193, 199)); im.putalpha(rrmask(TW, TH, R)); return im


def strip(w, h, col, items, horiz=False):
    a = lin(w, h, [(0, tuple(max(0, v - 30) for v in col)), (0.5, tuple(min(255, v + 22) for v in col)), (1, tuple(max(0, v - 34) for v in col))],
            ang=0 if not horiz else 90)
    im = arr2img(a); d = ImageDraw.Draw(im); L = h if not horiz else w
    for kind, pf, sz in items:
        c = pf * L
        if not horiz: x0, x1, y0, y1 = w * 0.2, w * 0.8, c - sz / 2, c + sz / 2
        else: x0, x1, y0, y1 = c - sz / 2, c + sz / 2, h * 0.25, h * 0.75
        if kind == 'btn':
            d.rounded_rectangle([x0, y0, x1, y1], 18, fill=tuple(min(255, v + 18) for v in col), outline=tuple(v - 40 for v in col), width=3)
        elif kind == 'usb':
            d.rounded_rectangle([x0, y0 + 4, x1, y1 - 4], 20, fill=(14, 14, 16))
        elif kind == 'grill':
            for k in range(7):
                cx_ = c - sz / 2 + k * sz / 6.0; d.ellipse([cx_ - 7, h / 2 - 7, cx_ + 7, h / 2 + 7], fill=(18, 18, 20))
        elif kind == 'hole':
            d.ellipse([c - 6, h / 2 - 6, c + 6, h / 2 + 6], fill=(18, 18, 20))
        elif kind == 'line':      # antenna break
            if not horiz: d.rectangle([0, c - 4, w, c + 4], fill=(150, 152, 158))
            else: d.rectangle([c - 4, 0, c + 4, h], fill=(150, 152, 158))
    return im


# ------------------------------------------------------------------ screens 948 x 2084 (Nothing-OS-like, own design)
def scr_canvas(col=(0, 0, 0)):
    return fill((SW, SH), col)


def rounded(im):
    im = im.convert('RGBA'); im.putalpha(ImageChops.multiply(im.getchannel('A'), rrmask(SW, SH, SR))); return im


def status(d, col=(230, 230, 230)):
    d.text((70, 52), '10:39', font=F('bahn', 40, 'SemiBold'), fill=col)
    for k in range(4): d.rectangle([760 + k * 14, 80 - k * 7, 768 + k * 14, 88], fill=col)
    d.rounded_rectangle([830, 58, 884, 86], 6, outline=col, width=3); d.rectangle([834, 62, 870, 82], fill=col)


def home(dim=0.0):
    im = scr_canvas(); d = ImageDraw.Draw(im); status(d)
    t = dot_text('10:39', dot=22, gap=7, color=WHITE); im.alpha_composite(t, ((SW - t.size[0]) // 2, 300))
    d.text((SW // 2, 640), 'KAM, 4 DES', font=F('bahn', 52, 'SemiLight'), fill=(170, 170, 170), anchor='mm')
    # widgets
    d.rounded_rectangle([70, 760, 454, 1144], 70, fill=(28, 28, 30))
    d.text((262, 900), '28°', font=F('bahn', 130, 'SemiBold'), fill=WHITE, anchor='mm')
    d.text((262, 1040), 'BERAWAN', font=F('bahn', 40, 'SemiLight'), fill=(160, 160, 160), anchor='mm')
    d.rounded_rectangle([494, 760, 878, 1144], 70, fill=(28, 28, 30))
    d.arc([574, 820, 798, 1044], 0, 360, fill=(70, 70, 72), width=22); d.arc([574, 820, 798, 1044], -90, 205, fill=RED, width=22)
    d.text((686, 932), '82%', font=F('bahn', 64, 'SemiBold'), fill=WHITE, anchor='mm')
    d.rounded_rectangle([70, 1184, 878, 1420], 70, fill=(28, 28, 30))
    for k in range(13):
        h_ = [40, 90, 60, 130, 80, 150, 100, 60, 120, 70, 140, 90, 50][k]
        d.rounded_rectangle([140 + k * 52, 1302 - h_ / 2, 166 + k * 52, 1302 + h_ / 2], 13, fill=WHITE if k != 5 else RED)
    # dock: monochrome round icons
    for k in range(4):
        cx = 170 + k * 203; cy = 1820
        d.ellipse([cx - 78, cy - 78, cx + 78, cy + 78], fill=(36, 36, 38))
    d.ellipse([170 - 30, 1790, 170 + 30, 1850], outline=WHITE, width=8)
    d.rounded_rectangle([373 - 34, 1790, 373 + 34, 1850], 12, outline=WHITE, width=8)
    d.polygon([(576 - 30, 1850), (576, 1786), (576 + 30, 1850)], outline=WHITE, width=8)
    d.ellipse([779 - 14, 1806, 779 + 14, 1834], fill=WHITE)
    d.rounded_rectangle([SW / 2 - 110, SH - 40, SW / 2 + 110, SH - 30], 5, fill=(200, 200, 200))
    if dim: im = Image.blend(im, scr_canvas(), dim)
    return rounded(im)


def editor(k, total=6):
    """13x13 lamp editor with the heart drawn row by row (k of total steps)"""
    im = scr_canvas(); d = ImageDraw.Draw(im); status(d)
    d.text((70, 170), 'EDITOR LAMPU', font=F('bahn', 64, 'Bold'), fill=WHITE)
    d.text((70, 250), 'Gambar sendiri untuk notifikasi', font=F('bahn', 40, 'SemiLight'), fill=(150, 150, 150))
    cx, cy, p = SW / 2, 820, 58
    d.ellipse([cx - 6.9 * p, cy - 6.9 * p, cx + 6.9 * p, cy + 6.9 * p], fill=(18, 18, 20))
    rows = sorted({r for r, c in HEART}); upto = rows[:int(round(len(rows) * k / float(total)))]
    for r, c in LEDS:
        x, y = cx + (c - 6) * p, cy + (r - 6) * p; q = 21
        on_ = (r, c) in HEART and r in upto
        d.rounded_rectangle([x - q, y - q, x + q, y + q], 8, fill=WHITE if on_ else (52, 52, 56))
    if 0 < k < total:          # cursor on the next cell
        r = rows[min(len(rows) - 1, len(upto))]; cs = [c for rr, c in HEART if rr == r]
        x, y = cx + (max(cs) - 6) * p, cy + (r - 6) * p
        d.rounded_rectangle([x - 27, y - 27, x + 27, y + 27], 10, outline=RED, width=6)
    d.rounded_rectangle([70, 1380, 878, 1560], 50, fill=(28, 28, 30))
    d.text((120, 1440), 'Tampilkan saat ada pesan dari', font=F('bahn', 38, 'SemiLight'), fill=(160, 160, 160))
    d.text((120, 1490), 'Pacar', font=F('bahn', 52, 'Bold'), fill=WHITE)
    d.ellipse([790, 1440, 830, 1480], fill=RED if k >= total else (60, 60, 60))
    d.rounded_rectangle([70, 1640, 878, 1790], 75, fill=RED if k >= total else (50, 50, 52))
    d.text((SW / 2, 1715), 'SIMPAN', font=F('bahn', 56, 'Bold'), fill=WHITE, anchor='mm')
    return rounded(im)


def chat_notif():
    im = home(0.55).convert('RGBA'); d = ImageDraw.Draw(im)
    d.rounded_rectangle([50, 150, 898, 420], 60, fill=(36, 36, 38))
    d.ellipse([90, 205, 250, 365], fill=(60, 60, 62))
    hx, hy = 170, 290
    d.polygon([(hx - 40, hy - 10), (hx, hy + 40), (hx + 40, hy - 10)], fill=RED)
    d.ellipse([hx - 42, hy - 38, hx + 2, hy + 4], fill=RED); d.ellipse([hx - 2, hy - 38, hx + 42, hy + 4], fill=RED)
    d.text((290, 215), 'Pacar', font=F('bahn', 56, 'Bold'), fill=WHITE)
    d.text((290, 290), 'Kangen. Nanti telpon ya', font=F('bahn', 44, 'SemiLight'), fill=(190, 190, 190))
    d.text((840, 215), 'baru', font=F('bahn', 34, 'SemiLight'), fill=(140, 140, 140), anchor='ra')
    return rounded(im)


def camera_ui(photo, zoom_lbl, active):
    """camera viewfinder with a zoom selector"""
    im = scr_canvas(); ph = Image.open(photo).convert('RGBA')
    ph = ph.resize((SW, int(ph.size[1] * SW / ph.size[0])))
    im.alpha_composite(ph.crop((0, 0, SW, min(ph.size[1], 1640))), (0, 160)); d = ImageDraw.Draw(im)
    labels = ['0.6', '1x', '3.5', '10', '140']
    for k, l in enumerate(labels):
        cx = 194 + k * 140; cy = 1700
        on_ = (l == active)
        d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(240, 240, 236) if on_ else (30, 30, 32))
        d.text((cx, cy), zoom_lbl if on_ else l, font=F('bahn', 36, 'Bold'), fill=(10, 10, 10) if on_ else WHITE, anchor='mm')
    d.ellipse([SW / 2 - 92, 1830, SW / 2 + 92, 2014], outline=WHITE, width=10); d.ellipse([SW / 2 - 74, 1848, SW / 2 + 74, 1996], fill=WHITE)
    return rounded(im)


def make_patterns():
    P = {'heart': HEART, 'heart_s': HEART_S, 'smile': SMILE, 'env': ENVELOPE, 'zoom': MAGNIFY, 'drop': DROP, 'sun': SUN,
         'wave': WAVE, 'dollar': DOLLAR, 'cross': CROSS, 'clock': CLOCK, 'n137': N137, 'fourA': FOUR_A, 'all': set(LEDS),
         'bat': BATTERY(5), 'bat_lo': BATTERY(1), 'bell': BELL_X}
    for k, v in P.items(): matrix_png(v, k)
    for k, ph in enumerate((0.25, 0.5, 0.75, 1.0)): matrix_png(moon(ph), 'moon%d' % k)
    for k, fr in enumerate((0.15, 0.4, 0.65, 0.9)): matrix_png(timer(fr), 'timer%d' % k)
    for k in range(1, 4): matrix_png(dots(k), 'dots%d' % k)
    so = spiral_order()
    for k in range(15): matrix_png(set(so[:int(round(137 * k / 14.0))]), 'spiral%02d' % k)
    matrix_png(HEART, 'heart_red', color=(255, 60, 66))


if __name__ == '__main__':
    import sys
    a = sys.argv[1:] or ['body', 'mx', 'scr']
    if 'body' in a:
        save(island(), 'np_island.png'); save(island_rim(), 'np_island_rim.png')
        save(back(True), 'np_back_anon.png'); save(back(False), 'np_back.png')
        save(front(), 'np_front.png'); save(glass(), 'np_glass.png'); save(frame_tex(), 'np_frame.png')
        C = (186, 189, 195)
        save(strip(110, 1880, C, [('btn', 0.30, 190), ('btn', 0.42, 110), ('line', 0.08, 0), ('line', 0.92, 0)]), 'np_side_r.png')
        save(strip(110, 1880, C, [('btn', 0.36, 120), ('line', 0.08, 0), ('line', 0.92, 0)]), 'np_side_l.png')
        save(strip(740, 110, C, [('hole', 0.3, 0), ('line', 0.1, 0), ('line', 0.9, 0)], horiz=True), 'np_top.png')
        save(strip(740, 110, C, [('grill', 0.22, 120), ('usb', 0.5, 120), ('hole', 0.7, 0), ('line', 0.1, 0), ('line', 0.9, 0)], horiz=True), 'np_bottom.png')
    if 'mx' in a: make_patterns()
    if 'scr' in a:
        save(home(), 'scr_home.png'); save(home(0.6), 'scr_home_dim.png'); save(rounded(scr_canvas()), 'scr_black.png')
        for k in range(7): save(editor(k), 'scr_edit_%d.png' % k)
        save(chat_notif(), 'scr_chat.png')
    print('ok')
