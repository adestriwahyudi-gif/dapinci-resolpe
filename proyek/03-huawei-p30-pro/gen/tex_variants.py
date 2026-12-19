# tex_variants.py - extra phones for the reveal (adez 2026-12-04: "di adegan 13 tambahkan gambar yang berbeda warna dan
# tampak depannya juga agar terlihat meriah"). Same recolour method as tex_phone_crystal.py (shading from phone_back_anon.png),
# colours = the official P30 Pro finishes (approximations, no photo of them is used): Aurora, Amber Sunrise, Black, Pearl White.
# Front view = phone_front.png with a self-made abstract wallpaper on the screen.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gfx import T, R, font

src = np.array(Image.open(T + 'phone_back_anon.png').convert('RGBA')).astype(np.float32) / 255
H, W = src.shape[:2]
Y = 0.2126 * src[..., 0] + 0.7152 * src[..., 1] + 0.0722 * src[..., 2]
k = (Y / 0.25)[..., None]
hi = np.clip((k - 1) / 2.0, 0, 1)
v = np.linspace(0, 1, H)[:, None, None]


def grad(stops):
    out = np.zeros((H, 1, 3), np.float32)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        m = ((v >= a) & (v <= b)).astype(np.float32)
        t = np.clip((v - a) / max(b - a, 1e-6), 0, 1); t = t * t * (3 - 2 * t)
        out = out * (1 - m) + (np.array(ca) / 255 * (1 - t) + np.array(cb) / 255 * t) * m
    return out


def marks(im, col):
    wm = Image.open(R + 'aset/logo/huawei_wordmark_2019_pd.png').convert('RGBA')
    wa = np.array(wm); wa[..., :3] = col; wa[..., 3] = (wa[..., 3] * 0.85).astype(np.uint8)
    im.alpha_composite(Image.fromarray(wa, 'RGBA').resize((400, 69), Image.LANCZOS).rotate(90, expand=True), (115, 1500))
    lt = Image.new('RGBA', (260, 50), (0, 0, 0, 0)); ImageDraw.Draw(lt).text((130, 25), 'LEICA', font=font(34), fill=col + (215,), anchor='mm')
    im.alpha_composite(lt.rotate(90, expand=True), (318, 340))
    return im


VAR = {'aurora': ([(0, (40, 175, 175)), (0.5, (35, 115, 195)), (1, (30, 55, 160))], (215, 225, 235)),
       'amber': ([(0, (238, 120, 45)), (0.55, (220, 72, 38)), (1, (168, 32, 30))], (245, 225, 210)),
       'black': ([(0, (34, 36, 44)), (1, (16, 17, 22))], (175, 180, 190)),
       'pearl': ([(0, (244, 240, 236)), (0.5, (232, 236, 244)), (1, (240, 230, 238))], (60, 65, 85))}
for name, (stops, mcol) in VAR.items():
    col = grad(stops)
    rgb = col * np.clip(k, 0, 1)
    rgb = rgb * (1 - hi) + np.clip(col * 0.6 + 0.45, 0, 1) * hi
    if name == 'black': rgb = rgb * 1.0 + hi * 0.15                 # keep some glossy highlight on the dark glass
    im = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), src[..., 3:4]]) * 255).astype(np.uint8), 'RGBA')
    marks(im, mcol).save(T + 'phone_back_%s.png' % name)

# ---------- front view with a lit screen ----------
fr = Image.open(T + 'phone_front.png').convert('RGBA'); FW, FH = fr.size
yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
u, w = xx / FW, yy / FH
c1, c2, c3 = np.array([90, 60, 220]), np.array([40, 150, 240]), np.array([120, 230, 235])
t = np.clip(w * 0.8 + u * 0.3, 0, 1)[..., None]
wp = np.where(t < 0.5, c1 * (1 - t / 0.5) + c2 * (t / 0.5), c2 * (1 - (t - 0.5) / 0.5) + c3 * ((t - 0.5) / 0.5))
wave = np.exp(-((w - 0.62 - 0.08 * np.sin(u * 6.0)) / 0.06) ** 2)[..., None]      # glossy ribbon
wp = np.clip(wp + wave * 90, 0, 255)
wall = Image.fromarray(wp.astype(np.uint8), 'RGB').convert('RGBA')
d = ImageDraw.Draw(wall)
d.text((110, 430), '08:00', font=font(170), fill=(255, 255, 255, 235), anchor='lm')                 # left-aligned: stays visible
d.text((118, 560), 'Selasa, 2 April', font=font(48), fill=(255, 255, 255, 210), anchor='lm')          # when the hero covers the right half
m = Image.new('L', (FW, FH), 0); ImageDraw.Draw(m).rounded_rectangle([30, 30, FW - 31, FH - 31], 70, fill=255)
m = m.filter(ImageFilter.GaussianBlur(2))
out = fr.copy(); out.paste(wall, (0, 0), m)
ImageDraw.Draw(out).ellipse([500 - 22, 70 - 22, 500 + 22, 70 + 22], fill=(8, 8, 12, 255))              # front camera dot
edge = np.array(out).astype(np.float32); sh = np.clip(np.abs(u - 0.5) * 2 - 0.86, 0, 1)[..., None] / 0.14
edge[..., :3] *= (1 - 0.45 * sh)                                                                   # curved-edge falloff
Image.fromarray(np.clip(edge, 0, 255).astype(np.uint8), 'RGBA').save(T + 'phone_front_lit.png')

sheet = Image.new('RGB', (6 * 260, 560), (40, 40, 50))
for i, f in enumerate(['phone_back_reveal', 'phone_back_aurora', 'phone_back_amber', 'phone_back_black', 'phone_back_pearl', 'phone_front_lit']):
    im = Image.open(T + f + '.png').convert('RGBA'); im.thumbnail((250, 540)); sheet.paste(im, (i * 260 + 5, 10), im)
sheet.save('C:/Users/NAMA/AppData/Local/Temp/scratchpad/variants.jpg')
print('ok')
