# prep_phone_x.py - procedural Xiaomi 17T Pro phone textures (1000 x 2093 px = phone outline, drawn at 2x).
# Design read from the CC0 photo "Xiaomi 17T series.jpg" (JGBlue1509): big rounded-square camera island top-left with
# 2x2 lenses and LEICA printed in the middle, pill flash right of the island, vertical "xiaomi" wordmark lower-left.
# anon = Deep Violet without any marks (identity hidden until "Kenalin, Xiaomi 17T Pro").
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from gfx import T, font, rim

S = 2
PWX, PHX = 1000, 2093                      # texture size (1x)
CR = 132                                   # body corner radius (1x)
ISL = (96, 88, 664, 652); ISR = 150        # camera island box + radius (1x)
LENS = [(244, 232), (516, 232), (244, 508), (516, 508)]   # main, ultrawide, periscope tele, sensor (1x)
FLASH = (722, 370, 36, 96)                 # cx, cy, w, h (1x)
VIOLET = (108, 70, 112); BLUE = (32, 42, 86); BLACK = (30, 30, 35); GREY = (150, 154, 163)


def s(v): return int(round(v * S))


def lin(w, h, c0, c1, ang=35):
    """diagonal gradient image c0 (top-left) -> c1 (bottom-right)"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(ang); t = (xx * math.cos(a) + yy * math.sin(a)); t = (t - t.min()) / (t.max() - t.min())
    arr = np.stack([c0[k] + (c1[k] - c0[k]) * t for k in range(3)], -1)
    return arr


def lt(c, k): return tuple(v + (255 - v) * k for v in c)
def dk(c, k): return tuple(v * (1 - k) for v in c)


def rr(w, h, box, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([int(v) for v in box], int(r), fill=255); return m


def circ(w, h, cx, cy, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255); return m


def comp(base, rgb, alpha):
    """alpha-composite a colour (tuple or HxWx3 array) through an L mask/float array onto float RGB array base"""
    a = (np.asarray(alpha, np.float32) / 255.0)[..., None] if not isinstance(alpha, np.ndarray) or alpha.dtype != np.float32 else alpha[..., None]
    col = np.asarray(rgb, np.float32)
    return base * (1 - a) + col * a


def blurL(m, r): return m.filter(ImageFilter.GaussianBlur(r))


def mulL(m, k): return m.point(lambda v: int(v * k))


def inner_band(mask, dx, dy, blur):
    """L band inside the mask on the side opposite to (dx, dy)"""
    w, h = mask.size; inv = Image.new('L', (w, h), 255); inv.paste(ImageChops.invert(mask), (dx, dy))
    return ImageChops.multiply(blurL(inv, blur), mask)


def lens(img, cx, cy, d, kind, body):
    """one camera lens at 2x: metallic bezel, black gap, multi-coated glass with element rings and highlights"""
    w, h = img.shape[1], img.shape[0]
    R0 = d / 2.0
    # drop shadow of the bezel
    sh = blurL(circ(w, h, cx + s(4), cy + s(8), R0 * 1.02), s(8)); img = comp(img, (0, 0, 0), mulL(sh, 0.55))
    ring = circ(w, h, cx, cy, R0)
    img = comp(img, lin(w, h, lt(body, 0.55), dk(body, 0.55), 60), ring)                            # bezel (anodised)
    img = comp(img, (255, 255, 255), mulL(inner_band(ring, s(3), s(5), s(3)), 0.55))             # top-left chamfer light
    img = comp(img, (0, 0, 0), mulL(inner_band(ring, -s(3), -s(5), s(4)), 0.5))
    Rk = R0 * 0.86; img = comp(img, (6, 6, 8), circ(w, h, cx, cy, Rk))                             # black gap
    Rg = R0 * (0.74 if kind != 'sensor' else 0.58)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); rr_ = np.hypot(xx - cx, yy - cy) / Rg
    gl = circ(w, h, cx, cy, Rg)
    base = np.stack([12 + 26 * np.clip(1 - rr_, 0, 1) ** 2, 14 + 22 * np.clip(1 - rr_, 0, 1) ** 2, 22 + 46 * np.clip(1 - rr_, 0, 1) ** 2], -1)
    img = comp(img, base, gl)
    # element rings + coating colours
    for k, (rf, col, a) in enumerate([(0.92, (90, 60, 160), 0.55), (0.70, (40, 140, 110), 0.35), (0.48, (120, 80, 200), 0.45), (0.30, (20, 20, 30), 0.9)]):
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).ellipse([cx - Rg * rf, cy - Rg * rf, cx + Rg * rf, cy + Rg * rf], outline=255, width=max(1, s(2.2)))
        img = comp(img, col, mulL(blurL(m, 1), a))
    img = comp(img, (3, 3, 6), circ(w, h, cx, cy, Rg * 0.26))                                      # pupil
    # coating sheen arc (lower right) and specular highlights (upper left)
    arc = Image.new('L', (w, h), 0); ImageDraw.Draw(arc).arc([cx - Rg * 0.8, cy - Rg * 0.8, cx + Rg * 0.8, cy + Rg * 0.8], 10, 80, fill=255, width=s(7))
    img = comp(img, (150, 110, 255), mulL(blurL(arc, s(3)), 0.45))
    hl = Image.new('L', (w, h), 0); ImageDraw.Draw(hl).ellipse([cx - Rg * 0.62, cy - Rg * 0.66, cx - Rg * 0.16, cy - Rg * 0.30], fill=255)
    img = comp(img, (255, 255, 255), mulL(blurL(hl, s(5)), 0.32))
    img = comp(img, (255, 255, 255), mulL(blurL(circ(w, h, cx - Rg * 0.42, cy - Rg * 0.46, Rg * 0.07), 1.5), 0.85))
    img = comp(img, (255, 255, 255), mulL(blurL(circ(w, h, cx + Rg * 0.28, cy + Rg * 0.34, Rg * 0.035), 1), 0.5))
    return img


def vtext(img_rgba, txt, size, col, alpha, cx, cy, letter=0):
    """vertical text (reads bottom -> top) centred at (cx, cy) on an RGBA image (2x)"""
    f = font(size); d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    b = d0.textbbox((0, 0), txt, font=f); tw, th = b[2] - b[0] + 20, b[3] - b[1] + 20
    t = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); ImageDraw.Draw(t).text((10 - b[0], 10 - b[1]), txt, font=f, fill=tuple(col) + (alpha,))
    t = t.rotate(90, expand=True, resample=Image.BICUBIC)
    img_rgba.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))


def back(body, marks, out, grey_module=False):
    w, h = s(PWX), s(PHX)
    m = rr(w, h, [0, 0, w - 1, h - 1], s(CR))
    img = lin(w, h, lt(body, 0.10), dk(body, 0.22), 62)                                          # frosted glass
    rng = np.random.default_rng(7); img += rng.normal(0, 1.6, img.shape[:2])[..., None]
    band = Image.new('L', (w, h), 0); ImageDraw.Draw(band).polygon([(0, s(900)), (w, s(300)), (w, s(760)), (0, s(1360))], fill=255)
    img = comp(img, (255, 255, 255), mulL(blurL(band, s(160)), 0.07))                               # broad soft reflection
    # side frame: thin metallic band + inner dark line
    fr = ImageChops.subtract(m, rr(w, h, [s(9), s(9), w - 1 - s(9), h - 1 - s(9)], s(CR - 9)))
    img = comp(img, lin(w, h, lt(body, 0.45), dk(body, 0.35), 80), fr)
    img = comp(img, (255, 255, 255), mulL(inner_band(m, s(2), s(3), s(2)), 0.45))
    ln = ImageChops.subtract(rr(w, h, [s(9), s(9), w - 1 - s(9), h - 1 - s(9)], s(CR - 9)), rr(w, h, [s(12), s(12), w - 1 - s(12), h - 1 - s(12)], s(CR - 12)))
    img = comp(img, dk(body, 0.6), mulL(ln, 0.6))
    if grey_module:                                                                                # generic "other phone": round module
        cx, cy, R = s(500), s(430), s(300)
        img = comp(img, (0, 0, 0), mulL(blurL(circ(w, h, cx + s(6), cy + s(12), R), s(16)), 0.5))
        mod = circ(w, h, cx, cy, R)
        img = comp(img, lin(w, h, (70, 72, 80), (24, 25, 30), 60), mod)
        img = comp(img, (255, 255, 255), mulL(inner_band(mod, s(4), s(6), s(4)), 0.5))
        for (lx, ly) in [(400, 330), (600, 330), (400, 530)]:
            img = lens(img, s(lx), s(ly), s(170), 'main', (80, 82, 90))
        img = comp(img, (255, 236, 200), circ(w, h, s(600), s(530), s(34)))
    else:
        x0, y0, x1, y1 = [s(v) for v in ISL]
        isl = rr(w, h, [x0, y0, x1, y1], s(ISR))
        img = comp(img, (0, 0, 0), mulL(blurL(rr(w, h, [x0 + s(8), y0 + s(16), x1 + s(8), y1 + s(16)], s(ISR)), s(22)), 0.55))
        img = comp(img, lin(w, h, lt(body, 0.22), dk(body, 0.12), 55), isl)
        img = comp(img, (255, 255, 255), mulL(inner_band(isl, s(5), s(7), s(6)), 0.6))           # raised bevel light
        img = comp(img, (0, 0, 0), mulL(inner_band(isl, -s(5), -s(8), s(8)), 0.45))
        ed = ImageChops.subtract(isl, rr(w, h, [x0 + s(3), y0 + s(3), x1 - s(3), y1 - s(3)], s(ISR - 3)))
        img = comp(img, lt(body, 0.6), mulL(ed, 0.7))                                              # polished chamfer
        for (lx, ly), kind in zip(LENS, ['main', 'wide', 'tele', 'sensor']):
            img = lens(img, s(lx), s(ly), s(236 if kind != 'sensor' else 200), kind, body)
        fx, fy, fw, fh = FLASH                                                                     # pill flash
        fm = rr(w, h, [s(fx - fw / 2), s(fy - fh / 2), s(fx + fw / 2), s(fy + fh / 2)], s(fw / 2))
        img = comp(img, (0, 0, 0), mulL(blurL(fm, s(3)), 0.5))
        img = comp(img, lin(w, h, (255, 248, 228), (196, 186, 160), 90), fm)
        st = Image.new('L', (w, h), 0); dd = ImageDraw.Draw(st)
        for yv in range(int(s(fy - fh / 2 + 10)), int(s(fy + fh / 2 - 8)), s(9)): dd.line([(s(fx - fw / 2 + 6), yv), (s(fx + fw / 2 - 6), yv)], fill=255, width=s(1.5))
        img = comp(img, (200, 170, 110), mulL(ImageChops.multiply(st, fm), 0.5))
    rgba = Image.fromarray(np.dstack([np.clip(img, 0, 255), np.array(m, np.float32)]).astype(np.uint8), 'RGBA')
    if marks:                                                                                       # reveal versions only
        ink = lt(body, 0.55) if sum(body) < 300 else dk(body, 0.5)
        cx = (ISL[0] + ISL[2]) / 2.0; cy = (LENS[0][1] + LENS[2][1]) / 2.0
        vtext(rgba, 'LEICA', s(27), (236, 236, 240), 225, s(cx), s(cy))
        try:                                                                                        # real wordmark (from the PD logo SVG)
            wm = np.array(Image.open(T + 'wordmark_xiaomi_w.png').convert('RGBA')).astype(np.float32)
            wm[..., :3] = [int(v) for v in ink]; wm[..., 3] *= 0.8
            wm = Image.fromarray(wm.astype(np.uint8), 'RGBA'); L_ = s(250)
            wm = wm.resize((L_, int(L_ * wm.height / wm.width)), Image.LANCZOS).rotate(90, expand=True, resample=Image.BICUBIC)
            rgba.alpha_composite(wm, (int(s(196) - wm.width / 2), int(s(1690) - wm.height / 2)))
        except FileNotFoundError:
            vtext(rgba, 'xiaomi', s(58), [int(v) for v in ink], 200, s(196), s(1690))
    out_im = rgba.resize((PWX, PHX), Image.LANCZOS)
    out_im.save(T + out); return out_im


def front(out):
    w, h = s(PWX), s(PHX)
    m = rr(w, h, [0, 0, w - 1, h - 1], s(CR))
    img = np.zeros((h, w, 3), np.float32) + 8
    fr = ImageChops.subtract(m, rr(w, h, [s(8), s(8), w - 1 - s(8), h - 1 - s(8)], s(CR - 8)))
    img = comp(img, lin(w, h, (150, 150, 160), (60, 60, 70), 80), fr)
    scr = rr(w, h, [s(30), s(30), w - 1 - s(30), h - 1 - s(30)], s(CR - 30))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    wall = np.stack([40 + 120 * v + 60 * np.sin(u * 3 + v * 5), 30 + 40 * np.sin(v * 4 - u * 2) ** 2, 110 + 110 * (1 - v) + 30 * np.cos(u * 4)], -1)
    for k, (a, b, col) in enumerate([(0.35, 7.0, (255, 120, 210)), (0.6, 5.0, (110, 160, 255)), (0.8, 6.5, (190, 110, 255))]):
        wave = np.exp(-((v - a - 0.08 * np.sin(u * b + k)) / 0.035) ** 2)
        wall = wall * (1 - 0.55 * wave[..., None]) + np.array(col, np.float32) * 0.55 * wave[..., None]
    img = comp(img, np.clip(wall, 0, 255), scr)
    rgba = Image.fromarray(np.dstack([np.clip(img, 0, 255), np.array(m, np.float32)]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(rgba)
    d.ellipse([s(500 - 24), s(74 - 24), s(500 + 24), s(74 + 24)], fill=(4, 4, 6, 255))           # punch hole
    d.text((s(500), s(380)), '08:25', font=font(s(190)), fill=(255, 255, 255, 235), anchor='mm')
    d.text((s(500), s(520)), 'Selasa, 2 Juni', font=font(s(50)), fill=(255, 255, 255, 200), anchor='mm')
    gl = Image.new('L', (w, h), 0); ImageDraw.Draw(gl).polygon([(0, 0), (w, 0), (w, s(500)), (0, s(1300))], fill=255)
    rgba = Image.alpha_composite(rgba, Image.merge('RGBA', [Image.new('L', (w, h), 255)] * 3 + [ImageChops.multiply(mulL(blurL(gl, s(60)), 0.08), m)]))
    out_im = rgba.resize((PWX, PHX), Image.LANCZOS); out_im.save(T + out); return out_im


def side(body, out):
    """edge-on profile, 8.25 mm thick (107 px of 2093) + camera island bump on the back (left) side; canvas 170 x 2093"""
    w, h = s(170), s(PHX); x0, x1 = s(36), s(36 + 107)
    img = np.zeros((h, w, 3), np.float32); a = Image.new('L', (w, h), 0); d = ImageDraw.Draw(a)
    d.rounded_rectangle([x0, 0, x1, h - 1], s(40), fill=255)
    d.rounded_rectangle([s(6), s(ISL[1]), x0 + s(20), s(ISL[3])], s(26), fill=255)                  # island bump
    d.rounded_rectangle([x1 - s(4), s(560), x1 + s(9), s(820)], s(5), fill=255)                      # volume rocker
    d.rounded_rectangle([x1 - s(4), s(900), x1 + s(9), s(1010)], s(5), fill=255)                     # power key
    xs = np.linspace(0, 1, w)[None, :, None]
    metal = np.array(lt(body, 0.25), np.float32) * (0.55 + 0.75 * np.exp(-((xs - 0.5) / 0.18) ** 2)) + 0 * xs
    img = np.broadcast_to(metal, (h, w, 3)).copy()
    img = comp(img, (255, 255, 255), mulL(inner_band(a, s(3), 0, s(3)), 0.4))
    rgba = Image.fromarray(np.dstack([np.clip(img, 0, 255), np.array(a, np.float32)]).astype(np.uint8), 'RGBA')
    out_im = rgba.resize((170, PHX), Image.LANCZOS); out_im.save(T + out); return out_im


if __name__ == '__main__':
    back(VIOLET, False, 'phone_back_anon.png')
    back(VIOLET, True, 'phone_back_violet.png')
    back(BLUE, True, 'phone_back_blue.png')
    back(BLACK, True, 'phone_back_black.png')
    back(GREY, False, 'phone_back_grey.png', grey_module=True)
    front('phone_front_lit.png')
    side(VIOLET, 'phone_side.png')
    rim('phone_rim.png', 'phone_back_anon.png', color=(170, 120, 255), grow=10, blur=14)
    for n in ['phone_back_anon', 'phone_back_violet', 'phone_back_grey', 'phone_front_lit']:
        Image.open(T + n + '.png').resize((300, 628), Image.LANCZOS).save(T + '../cek/prev_' + n + '.png')
    print('ok')
