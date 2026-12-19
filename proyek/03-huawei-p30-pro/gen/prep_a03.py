# prep_a03.py - textures for adegan 3 ("Rahasianya kamera periskop, lensanya tidur menyamping di dalam badan HP.")
# x-ray blueprint of the (anonymous) phone back + glass periscope parts (prism, lenses, sensor) + light beam.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from gfx import *

CY_ = (90, 200, 255)          # x-ray cyan
NAVY = (8, 22, 52)


def glow_lines(size, draw_fn, blur=6, boost=1.0):
    """draw_fn(ImageDraw) on a transparent canvas -> crisp lines + blurred glow"""
    im = Image.new('RGBA', size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(im))
    g = im.filter(ImageFilter.GaussianBlur(blur))
    if boost != 1.0:
        a = np.array(g).astype(np.float32); a[..., 3] = np.clip(a[..., 3] * boost, 0, 255); g = Image.fromarray(a.astype(np.uint8), 'RGBA')
    return Image.alpha_composite(g, im)


def dashed_rect(d, box, col, w=4, dash=22, gap=14):
    x0, y0, x1, y1 = box
    for (ax, ay, bx, by) in [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]:
        L = math.hypot(bx - ax, by - ay); n = int(L // (dash + gap)) + 1
        for k in range(n):
            s = k * (dash + gap) / L; e = min(1, (k * (dash + gap) + dash) / L)
            d.line([(ax + (bx - ax) * s, ay + (by - ay) * s), (ax + (bx - ax) * e, ay + (by - ay) * e)], fill=col, width=w)


# ---------- x-ray phone back (same size/silhouette as phone_back_anon.png, 1000x2127) ----------
src = Image.open(T + 'phone_back_anon.png').convert('RGBA'); Wp, Hp = src.size
alpha = np.array(src)[..., 3].astype(np.float32) / 255
body = np.zeros((Hp, Wp, 4), np.float32)
yy, xx = np.mgrid[0:Hp, 0:Wp]
shade = 0.75 + 0.25 * (1 - np.hypot((xx - Wp / 2) / Wp, (yy - Hp * 0.35) / Hp) * 1.6).clip(0, 1)   # soft inner light
for k in range(3): body[..., k] = NAVY[k] * shade
grid = ((xx % 50 < 2) | (yy % 50 < 2)).astype(np.float32) * 0.10 + ((xx % 250 < 3) | (yy % 250 < 3)).astype(np.float32) * 0.12
for k in range(3): body[..., k] = body[..., k] * (1 - grid) + CY_[k] * grid
body[..., 3] = alpha * 0.96 * 255
xr = Image.fromarray(body.clip(0, 255).astype(np.uint8), 'RGBA')
# silhouette outline
edge = cv2.morphologyEx((alpha > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((7, 7), np.uint8)).astype(np.float32)
ol = np.zeros((Hp, Wp, 4), np.float32); ol[..., :3] = CY_; ol[..., 3] = edge * 255
ol = Image.fromarray(ol.astype(np.uint8), 'RGBA'); xr = Image.alpha_composite(xr, Image.alpha_composite(ol.filter(ImageFilter.GaussianBlur(8)), ol))
C1 = CY_ + (230,); C2 = CY_ + (120,); YL = YEL + (255,)


def parts(d):
    d.rounded_rectangle([90, 60, 910, 780], 40, outline=C2, width=3)                 # main board
    for b in [(450, 610, 620, 740), (660, 630, 860, 760), (420, 120, 560, 230), (620, 110, 860, 220), (640, 300, 780, 380)]:
        d.rectangle(b, outline=C1, width=3)
    d.rounded_rectangle([130, 70, 290, 600], 80, outline=C1, width=5)               # camera island
    for cy_ in (144, 304):
        d.ellipse([210 - 55, cy_ - 55, 210 + 55, cy_ + 55], outline=C1, width=5)
        d.ellipse([210 - 28, cy_ - 28, 210 + 28, cy_ + 28], outline=C2, width=3)
    d.rounded_rectangle([350, 95, 390, 255], 20, outline=C1, width=4)               # flash
    d.ellipse([358, 292, 382, 316], outline=C1, width=4)
    d.rounded_rectangle([110, 850, 890, 1880], 40, outline=C1, width=5)             # battery
    d.rectangle([450, 830, 550, 850], outline=C1, width=4)
    for r in (260, 240, 220, 200, 180):                                              # wireless charging coil
        d.ellipse([500 - r, 1250 - r, 500 + r, 1250 + r], outline=C2, width=2)
    for k in range(14): d.ellipse([300 + k * 30, 1960, 312 + k * 30, 1972], outline=C2, width=2)   # speaker
    d.rounded_rectangle([430, 2050, 570, 2095], 20, outline=C1, width=4)            # USB-C


xr = Image.alpha_composite(xr, glow_lines((Wp, Hp), parts, blur=7))


def peri(d):
    dashed_rect(d, (150, 430, 760, 550), YL, w=4)                                    # periscope housing (inside, sideways)
    d.rectangle([210 - 48, 490 - 48, 210 + 48, 490 + 48], outline=YL, width=6)      # periscope window


pr = glow_lines((Wp, Hp), peri, blur=8, boost=1.4)
xr = Image.alpha_composite(xr, pr)
a = np.array(xr); a[..., 3] = (a[..., 3].astype(np.float32) * alpha).astype(np.uint8)    # keep inside the silhouette
Image.fromarray(a, 'RGBA').save(T + 'a03_xray.png')

# vertical scan line for the left -> right x-ray sweep (texture space)
sl = np.zeros((Hp, 120, 4), np.float32); x = np.arange(120) - 59.5
prof = np.exp(-(x / 7) ** 2) + 0.45 * np.exp(-(x / 26) ** 2)
sl[..., 0] = 170 + 85 * np.exp(-(x / 7) ** 2); sl[..., 1] = 230 + 25 * np.exp(-(x / 7) ** 2); sl[..., 2] = 255
sl[..., 3] = np.clip(prof, 0, 1) * 255 * alpha[:, :1].repeat(1, 1)[:, :1].clip(0, 1).repeat(120, 1) ** 0  # full height
Image.fromarray(sl.clip(0, 255).astype(np.uint8), 'RGBA').save(T + 'a03_scan.png')

# ---------- glass parts ----------
S = 512
def glass_disc(name, tint=(150, 220, 255)):
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(xx - S / 2 + .5, yy - S / 2 + .5) / (S / 2 - 6)
    img = np.zeros((S, S, 4), np.float32)
    inside = (r <= 1).astype(np.float32)
    rimv = np.exp(-((r - 0.96) / 0.035) ** 2)
    body_a = 0.30 + 0.25 * r ** 2
    hl = np.exp(-(((xx - S * 0.36) / (S * 0.10)) ** 2 + ((yy - S * 0.33) / (S * 0.06)) ** 2))   # specular streak
    for k in range(3): img[..., k] = tint[k] * (1 - rimv) + 255 * rimv
    img[..., :3] = img[..., :3] * (1 - hl[..., None]) + 255 * hl[..., None]
    img[..., 3] = np.clip(inside * (body_a + 0.9 * hl) + rimv, 0, 1) * 255
    Image.fromarray(img.clip(0, 255).astype(np.uint8), 'RGBA').save(T + name)


glass_disc('a03_lens.png')
radial('a03_lens_glow.png', 256, (255, 225, 120), alpha=1.0, power=1.2)


def glass_poly(name, pts, size=(S, S), tint=(150, 220, 255), fill_a=95, edge_w=10):
    im = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon(pts, fill=tint + (fill_a,))
    e = Image.new('RGBA', size, (0, 0, 0, 0)); ImageDraw.Draw(e).line(pts + [pts[0]], fill=(225, 245, 255, 255), width=edge_w, joint='curve')
    out = Image.alpha_composite(im, Image.alpha_composite(e.filter(ImageFilter.GaussianBlur(6)), e))
    out.save(T + name)


m = 8
glass_poly('a03_prism_tri.png', [(m, m), (S - m, m), (S - m, S - m)])                       # right angle at top-right (see a03.py)
glass_poly('a03_glass_face.png', [(m, m), (S - m, m), (S - m, S - m), (m, S - m)], fill_a=60, edge_w=8)
glass_poly('a03_mirror.png', [(m, m), (S - m, m), (S - m, S - m), (m, S - m)], tint=(205, 215, 230), fill_a=170, edge_w=8)
glass_poly('a03_housing.png', [(m, m), (1160 - m, m), (1160 - m, 400 - m), (m, 400 - m)], size=(1160, 400), tint=(60, 150, 230), fill_a=38, edge_w=6)

# sensor chip
sn = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(sn)
d.rounded_rectangle([10, 10, S - 10, S - 10], 30, fill=(30, 34, 44, 255), outline=(230, 180, 60, 255), width=12)
d.rectangle([96, 96, S - 96, S - 96], fill=(40, 60, 110, 255))
for i in range(16):
    for j in range(16):
        col = [(200, 60, 60), (230, 200, 60), (230, 200, 60), (60, 90, 220)][(i % 2) * 2 + (j % 2)]   # RYYB hint
        x0 = 100 + i * 20; y0 = 100 + j * 20; d.rectangle([x0 + 2, y0 + 2, x0 + 17, y0 + 17], fill=col + (255,))
sn.save(T + 'a03_sensor.png')
radial('a03_sensor_glow.png', 256, (255, 240, 200), alpha=1.0, power=1.0)

# light beam (long axis = x): white-hot core with warm halo
bw, bh = 1024, 96
yy = np.arange(bh) - bh / 2 + 0.5
core = np.exp(-(yy / 5) ** 2); halo = np.exp(-(yy / 20) ** 2)
img = np.zeros((bh, bw, 4), np.float32)
img[..., 0] = 255; img[..., 1] = (220 + 35 * core)[:, None]; img[..., 2] = (120 + 135 * core)[:, None]
img[..., 3] = np.clip(core + 0.55 * halo, 0, 1)[:, None] * 255
Image.fromarray(img.astype(np.uint8), 'RGBA').save(T + 'a03_beam.png')

# 90 degree marker: quarter arc centred on the bottom-left corner + label
mk = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(mk)
d.arc([-300, S - 300, 300, S + 300], 270, 360, fill=YEL + (255,), width=14)
d.text((150, 120), '90°', font=font(120), fill=YEL + (255,), stroke_width=6, stroke_fill=(0, 0, 0, 220))
mk.save(T + 'a03_90.png')

# chip "KAMERA PERISKOP" (white chip, dark text) + captions
f = font(70); tw = int(ImageDraw.Draw(Image.new('RGBA', (4, 4))).textlength('KAMERA PERISKOP', font=f))
cw, ch = tw + 110, 140
chip = Image.new('RGBA', (cw + 60, ch + 60), (0, 0, 0, 0)); sh = chip.copy()
ImageDraw.Draw(sh).rounded_rectangle([34, 42, cw + 34, ch + 42], 70, fill=(0, 0, 0, 170)); sh = sh.filter(ImageFilter.GaussianBlur(12))
d = ImageDraw.Draw(chip); d.rounded_rectangle([30, 30, cw + 30, ch + 30], 70, fill=(255, 255, 255, 255))
d.text((30 + cw / 2, 30 + ch / 2 + 4), 'KAMERA PERISKOP', font=f, fill=(20, 22, 30, 255), anchor='mm')
Image.alpha_composite(sh, chip).save(T + 'a03_chip.png')
print(caption([('rahasianya', 1)], 'a03_cap1.png'))
print(caption([('lensanya', 0), ('tidur menyamping', 1)], 'a03_cap2.png'))
print(caption([('di dalam', 0), ('badan HP', 1)], 'a03_cap3.png'))
