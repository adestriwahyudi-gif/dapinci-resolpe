# prep_px11xl.py - extra textures for the Pixel 11 Pro XL cinematic shot (2026-12-13): lock screen with a dune-style
# wallpaper (own drawing, inspired by the look of adez's GSMArena reference, no copy), colour-name chips.
#   python prep_px11xl.py   -> 04_Edit/tex
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from tx import *
import prep_pixel as pp

SW, SH = pp.SW, pp.SH


def dune_wallpaper(seed=7):
    """abstract peach sand dunes: layered soft ridges, light from the top right, a deep rose shadow at the bottom left"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    u, v = xx / SW, yy / SH
    base = np.dstack([np.full_like(u, c) for c in (0, 0, 0)])
    top, mid, low, deep = np.array((255, 214, 192)), np.array((238, 160, 138)), np.array((196, 108, 96)), np.array((70, 34, 40))
    t = np.clip(v * 1.05 - 0.05 * u, 0, 1)[..., None]
    col = np.where(t < 0.5, top + (mid - top) * (t / 0.5), mid + (low - mid) * ((t - 0.5) / 0.5))
    # dune ridges: each ridge = a curve; below it a shadowed slope that fades out
    shade = np.zeros_like(u)
    for k in range(7):
        y0 = 0.12 + k * 0.13 + rng.uniform(-0.02, 0.02)
        a1, f1, p1 = rng.uniform(0.04, 0.09), rng.uniform(1.0, 2.2), rng.uniform(0, 6.3)
        a2, f2, p2 = rng.uniform(0.01, 0.03), rng.uniform(3, 6), rng.uniform(0, 6.3)
        ridge = y0 + a1 * np.sin(u * f1 * math.pi + p1) + a2 * np.sin(u * f2 * math.pi + p2) + (u - 0.5) * 0.18
        d = v - ridge
        s = np.where(d > 0, np.exp(-d / 0.045), 0) * 0.55            # shadow side just below the crest
        hi = np.exp(-(d / 0.004) ** 2) * 0.35                        # thin lit crest line
        shade += s; shade -= hi
    shade = np.clip(shade, -0.4, 1.0)
    col = col * (1 - 0.32 * shade[..., None]) + 255 * np.clip(-shade, 0, 1)[..., None] * 0.35
    # deep shadow pool bottom left (like the photo's dark dune)
    pool = np.exp(-(((u - 0.15) / 0.45) ** 2 + ((v - 0.92) / 0.30) ** 2))
    col = col * (1 - 0.75 * pool[..., None]) + deep * 0.75 * pool[..., None]
    # fine wind ripples
    rip = np.sin((v * 260 + np.sin(u * 9 + v * 14) * 6) * 1.0) * 0.5 + 0.5
    col *= (1 - 0.035 * rip[..., None])
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), 'RGB').filter(ImageFilter.GaussianBlur(1.2))
    return im.convert('RGBA')


def lock_screen_xl(fn='scr_kunci_xl.png'):
    im = dune_wallpaper(); d = ImageDraw.Draw(im)
    pp.status(d, col=(255, 255, 255))
    cx = SW / 2
    f = F('poppins_m', 330)
    d.text((cx, 470), '10', font=f, fill=(255, 248, 242), anchor='mm')
    d.text((cx, 780), '39', font=f, fill=(255, 236, 226), anchor='mm')
    d.text((cx, 1000), 'Min, 13 Des  ·  29°C', font=F('poppins_m', 44), fill=(255, 255, 255), anchor='mm')
    fy = SH - 330
    for r in (22, 40, 58):
        d.arc([cx - r, fy - r, cx + r, fy + r], 200, 500, fill=(255, 255, 255, 220), width=6)
    save(pp.rounded(im), fn)


if __name__ == '__main__' and len(sys.argv) == 1:
    lock_screen_xl()


def light_textures():
    """warm peach halo behind the group, glossy floor sheen, soft top beams (Screen layers in the comp)"""
    from PIL import Image
    # halo 1080x1500: radial peach glow, brightest in the middle
    w, h = 1080, 1500; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w * 0.52)) ** 2 + ((yy - h / 2) / (h * 0.40)) ** 2)
    a = np.exp(-r * r * 2.2)
    col = np.array((255, 168, 120), np.float32)
    im = np.dstack([np.full_like(a, col[0]), np.full_like(a, col[1]), np.full_like(a, col[2]), a * 255])
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), 'RGBA').save(TEX + 'halo_peach.png')
    # floor sheen 1080x700: flat ellipse, warm
    w, h = 1080, 700; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w * 0.55)) ** 2 + ((yy - h * 0.30) / (h * 0.30)) ** 2)
    a = np.exp(-r * r * 2.0)
    im = np.dstack([np.full_like(a, 255), np.full_like(a, 176), np.full_like(a, 136), a * 255])
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), 'RGBA').save(TEX + 'lantai_kilap.png')
    # beams 1080x1920 from the top left
    from PIL import ImageDraw, ImageFilter
    m = Image.new('L', (1080, 1920), 0); d = ImageDraw.Draw(m)
    for x0, wd, al in ((0.06, 0.10, 120), (0.27, 0.06, 80), (0.46, 0.12, 70)):
        d.polygon([(x0 * 1080, -10), ((x0 + wd) * 1080, -10), ((x0 + wd + 0.42) * 1080, 1440), ((x0 + 0.30) * 1080, 1440)], fill=al)
    m = m.filter(ImageFilter.GaussianBlur(70))
    fade = Image.linear_gradient('L').resize((1080, 1920)).point(lambda v: int(255 - v * 0.85))
    from PIL import ImageChops
    m = ImageChops.multiply(m, fade)
    b = Image.new('RGBA', (1080, 1920), (255, 214, 180, 0)); b.putalpha(m); b.save(TEX + 'sinar_atas.png')


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'cahaya':
    light_textures()
