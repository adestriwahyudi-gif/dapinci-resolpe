# ref_mock.py - reference-frame mock-up for the Pixel 11 Pro XL shot (no image generator connected).
# Tiny perspective renderer: phones as textured planes (front/back/raised bar/sides) projected by a pinhole camera,
# painter's sort, floor reflection, warm living backdrop (bokeh, haze, beams, dust), title. Not the final look:
# the Fusion build follows this layout and light.
#   python ref_mock.py out.png [frame_key]
import math, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

TEX = '/home/user/px11xl/04_Edit/tex/'
FONT = '/home/user/px11xl/03_Aset/font/'
SS = 2
W, H = 1080 * SS, 1920 * SS
PW, PH, PT = 7.62, 16.26, 0.80              # Pixel 11 Pro XL body, cm (162.6 x 76.2 x 7.6-8 mm)
MMX = PW / 71.9                              # texture mm -> cm (textures are drawn on a 71.9 mm wide body)
BAR = dict(x0=(71.9 - 64) / 2 * MMX, y0=8.5 * MMX, w=64 * MMX, h=22 * MMX, z=0.20)

_tc = {}


def tex(name):
    if name not in _tc:
        _tc[name] = Image.open(TEX + name).convert('RGBA')
    return _tc[name]


def norm(v): return v / np.linalg.norm(v)


class Cam:
    def __init__(s, pos, tgt, f):
        s.c = np.array(pos, float); fw = norm(np.array(tgt, float) - s.c)
        s.r = norm(np.cross(fw, [0, 1, 0])); s.u = np.cross(s.r, fw); s.fw = fw; s.f = f * SS

    def proj(s, p):
        d = np.asarray(p, float) - s.c
        z = d @ s.fw
        return np.array([W / 2 + s.f * (d @ s.r) / z, H / 2 - s.f * (d @ s.u) / z]), z


def persp_coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def warp(img, quad, canvas_size):
    w, h = img.size
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    xs = [p[0] for p in quad]; ys = [p[1] for p in quad]
    x0, y0 = int(max(0, min(xs) - 2)), int(max(0, min(ys) - 2))
    x1, y1 = int(min(canvas_size[0], max(xs) + 2)), int(min(canvas_size[1], max(ys) + 2))
    if x1 <= x0 or y1 <= y0:
        return None, (0, 0)
    q = [(px - x0, py - y0) for px, py in quad]
    co = persp_coeffs(q, src)
    out = img.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, co, Image.BICUBIC)
    return out, (x0, y0)


def shade(img, k, add=None):
    a = np.asarray(img, np.float32).copy()
    a[..., :3] *= k
    if add is not None:
        a[..., :3] += add
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


KEY = norm(np.array([-0.55, 0.65, 0.55]))     # key from the front top left
RIM = norm(np.array([0.85, 0.35, -0.45]))     # warm rim from the back right


class Phone:
    def __init__(s, colour, pos, yaw, screen=None, mirror=False, roll=0.0, pivot=-6.0):
        s.col, s.pos, s.yaw, s.screen, s.mirror = colour, np.array(pos, float), math.radians(yaw), screen, mirror
        s.roll, s.pivot = math.radians(roll), pivot

    def _rot(s, x, y, z, piv):
        c, sn = math.cos(s.yaw), math.sin(s.yaw)
        x, z = c * x + sn * z, -sn * x + c * z
        cr, sr = math.cos(s.roll), math.sin(s.roll)
        y = y - piv
        x, y = cr * x - sr * y, sr * x + cr * y
        return np.array([x, y + piv, z])

    def w(s, p):
        q = s._rot(*p, s.pivot) + s.pos
        if s.mirror:
            q[1] = -q[1]
        return q

    def n(s, v):
        q = s._rot(*v, 0.0)
        if s.mirror:
            q[1] = -q[1]
        return q

    def faces(s):
        w2, t2 = PW / 2, PT / 2
        F = []
        # front (screen side, +z)
        fr = tex('pv_front_%s.png' % s.col).copy()
        if s.screen:
            sc = tex(s.screen); bz = int(round(2.0 * 1000 / 71.9))
            fr.alpha_composite(sc.resize((1000 - 2 * bz, 2124 - 2 * bz)), (bz, bz))
            ph = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
            px, py, pr = 500, bz + int(3.0 * 1000 / 71.9), int(1.65 * 1000 / 71.9)
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(6, 6, 8, 255)); fr.alpha_composite(ph)
        F.append(('front', fr, [(-w2, PH, t2), (w2, PH, t2), (w2, 0, t2), (-w2, 0, t2)], (0, 0, 1)))
        # back (-z), seen from behind
        F.append(('back', tex('pv_back_%s.png' % s.col), [(w2, PH, -t2), (-w2, PH, -t2), (-w2, 0, -t2), (w2, 0, -t2)], (0, 0, -1)))
        # raised camera bar cap
        bx0 = w2 - BAR['x0']; bx1 = bx0 - BAR['w']; by0 = PH - BAR['y0']; by1 = by0 - BAR['h']; bz = -t2 - BAR['z']
        F.append(('bar', tex('pv_bar_%s.png' % s.col), [(bx0, by0, bz), (bx1, by0, bz), (bx1, by1, bz), (bx0, by1, bz)], (0, 0, -1)))
        # sides
        F.append(('side_r', tex('pv_side_r_%s.png' % s.col), [(w2, PH - 1.0, t2), (w2, PH - 1.0, -t2), (w2, 1.0, -t2), (w2, 1.0, t2)], (1, 0, 0)))
        F.append(('side_l', tex('pv_side_l_%s.png' % s.col), [(-w2, PH - 1.0, -t2), (-w2, PH - 1.0, t2), (-w2, 1.0, t2), (-w2, 1.0, -t2)], (-1, 0, 0)))
        F.append(('top', tex('pv_top_%s.png' % s.col), [(-w2 + 1.0, PH, -t2), (w2 - 1.0, PH, -t2), (w2 - 1.0, PH, t2), (-w2 + 1.0, PH, t2)], (0, 1, 0)))
        return F


def render_phones(cam, phones, size):
    layer = Image.new('RGBA', size, (0, 0, 0, 0))
    items = []
    for ph in phones:
        for name, img, corners, nrm in ph.faces():
            wc = [ph.w(c) for c in corners]; nw = ph.n(nrm)
            ctr = np.mean(wc, axis=0)
            if nw @ (cam.c - ctr) <= 0:
                continue
            pts = [cam.proj(p)[0] for p in wc]
            dep = cam.proj(ctr)[1] - (0.3 if name == 'bar' else 0)
            items.append((dep, name, img, pts, nw))
    items.sort(key=lambda t: -t[0])
    for dep, name, img, pts, nw in items:
        lam = max(0.0, float(nw @ KEY)); rim = max(0.0, float(nw @ RIM))
        k = 0.62 + 0.48 * lam
        add = np.array([255, 190, 150]) * 0.22 * rim ** 2
        if name in ('side_r', 'side_l', 'top'):
            k = 0.7 + 0.5 * lam; add = np.array([255, 200, 160]) * 0.45 * rim
        sim = shade(img, k, add)
        out, off = warp(sim, [tuple(p) for p in pts], size)
        if out is not None:
            layer.alpha_composite(out, off)
    return layer


def soft_disc(size, r, col, alpha):
    im = Image.new('L', (r * 4, r * 4), 0); ImageDraw.Draw(im).ellipse([r, r, 3 * r, 3 * r], fill=alpha)
    return im


def backdrop(cam, seed=3):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    # warm wall: dark plum-brown to peach glow behind the phones
    base = np.array((22, 14, 16), np.float32)
    glow = np.exp(-(((u - 0.52) / 0.55) ** 2 + ((v - 0.50) / 0.34) ** 2))
    col = base + np.array((170, 92, 70), np.float32) * glow[..., None] * 0.85
    top = np.exp(-((v - 0.0) / 0.25) ** 2)
    col = col * (1 - 0.35 * top[..., None])
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    # bokeh plate (stand-in for a dimmed Pustaka Footage bokeh clip)
    bk = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i in range(34):
        r = int(rng.uniform(18, 70) * SS); x = rng.uniform(-0.05, 1.05) * W; y = rng.uniform(0.26, 0.66) * H
        c = [(255, 190, 140), (255, 150, 110), (255, 214, 170), (230, 120, 110)][rng.integers(0, 4)]
        a = int(rng.uniform(22, 60))
        d = Image.new('RGBA', (2 * r + 8, 2 * r + 8), (0, 0, 0, 0)); dd = ImageDraw.Draw(d)
        dd.ellipse([4, 4, 2 * r + 4, 2 * r + 4], fill=c + (a,), outline=c + (min(255, a + 40),), width=max(2, r // 12))
        bk.alpha_composite(d, (int(x - r), int(y - r)))
    bk = bk.filter(ImageFilter.GaussianBlur(9 * SS))
    im = Image.alpha_composite(im, bk)
    # light beams from the top left, through haze
    beams = Image.new('L', (W, H), 0); d = ImageDraw.Draw(beams)
    for x0, wdt, a in ((0.10, 0.10, 60), (0.30, 0.06, 40), (0.48, 0.12, 34)):
        d.polygon([(x0 * W, -10), ((x0 + wdt) * W, -10), ((x0 + wdt + 0.42) * W, 0.75 * H), ((x0 + 0.30) * W, 0.75 * H)], fill=a)
    beams = beams.filter(ImageFilter.GaussianBlur(40 * SS))
    k = Image.new('RGBA', (W, H), (255, 214, 180, 0)); k.putalpha(beams); im = Image.alpha_composite(im, k)
    return im


def floor(cam, im):
    # glossy dark floor plane y=0 with a warm sheen falling off into the distance
    hz = cam.proj(cam.c + cam.fw * 1e4 * np.array([1, 0, 1]) / np.linalg.norm(cam.fw * np.array([1, 0, 1])))[0][1]
    pts = [cam.proj(p)[0] for p in [(-200, 0, -300), (200, 0, -300), (200, 0, 60), (-200, 0, 60)]]
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = (yy - hz) / (H - hz + 1e-6)
    sheen = np.exp(-(((xx / W - 0.5) / 0.45) ** 2)) * np.exp(-(np.clip(v, 0, 9) / 0.35) ** 2)
    fadein = np.clip(v / 0.10, 0, 1) ** 1.5
    col = np.dstack([18 + 120 * sheen, 12 + 66 * sheen, 12 + 52 * sheen, np.asarray(m, np.float32) * fadein])
    fl = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), 'RGBA')
    return Image.alpha_composite(im, fl), hz


def text_layer(lines):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for (txt, font, size, y, col, track) in lines:
        f = ImageFont.truetype(FONT + font, size * SS)
        if track:
            widths = [d.textlength(ch, font=f) for ch in txt]; tot = sum(widths) + track * SS * (len(txt) - 1)
            x = W / 2 - tot / 2
            for ch, wd in zip(txt, widths):
                d.text((x, y * SS), ch, font=f, fill=col, anchor='lm'); x += wd + track * SS
        else:
            d.text((W / 2, y * SS), txt, font=f, fill=col, anchor='mm')
    return L


def chips_row(y, items):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = ImageFont.truetype(FONT + 'Poppins-Medium.ttf', 34 * SS)
    gap = 26 * SS; dot = 26 * SS; pad = 14 * SS
    widths = [dot + pad + d.textlength(n, font=f) for n, c in items]
    tot = sum(widths) + gap * (len(items) - 1); x = W / 2 - tot / 2
    for (n, c), wd in zip(items, widths):
        d.ellipse([x, y * SS - dot / 2, x + dot, y * SS + dot / 2], fill=c, outline=(255, 255, 255, 200), width=2 * SS)
        d.text((x + dot + pad, y * SS), n, font=f, fill=(255, 246, 240, 235), anchor='lm'); x += wd + gap
    return L


def main(out, key='hero'):
    LIFT = 2.2
    if key == 'start':
        cam = Cam(pos=(-3.0, 17.4, 17.0), tgt=(0.4, 15.6, 1.6), f=1420)
        phones = [Phone('canyon', (0.0, LIFT, 1.6), 180 + 22, screen='scr_kunci_xl.png')]
    elif key == 'mid':
        cam = Cam(pos=(-1.0, 13.0, 30.0), tgt=(0.0, 11.4, 0.0), f=1420)
        phones = [Phone('canyon', (0.0, LIFT, 1.6), 36, screen='scr_kunci_xl.png')]
    else:
        cam = Cam(pos=(2.4, 12.0, 39.0), tgt=(0.0, 12.6, 0.0), f=1420)
        phones = [Phone('obsidian', (0.0, LIFT + 4.8, -2.4), 180 + 8),
                  Phone('fog', (-0.6, LIFT, -1.0), 180 + 16, roll=21, pivot=-4.0),
                  Phone('olive', (0.6, LIFT, -0.6), 180 - 16, roll=-21, pivot=-4.0),
                  Phone('canyon', (0.0, LIFT, 1.6), 12, screen='scr_kunci_xl.png')]
    im = backdrop(cam)
    im, hz = floor(cam, im)
    # reflection
    refl = render_phones(cam, [Phone(p.col, p.pos, math.degrees(p.yaw), p.screen, mirror=True, roll=math.degrees(p.roll), pivot=p.pivot) for p in phones], (W, H))
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
    fade = np.clip(1 - (yy - (hz + 0.02 * H)) / (0.34 * H), 0, 1) ** 1.4 * 0.34
    a = np.asarray(refl.getchannel('A'), np.float32) * fade
    refl.putalpha(Image.fromarray(a.astype(np.uint8), 'L')); refl = refl.filter(ImageFilter.GaussianBlur(3 * SS))
    im = Image.alpha_composite(im, refl)
    # contact shadows
    sh = Image.new('L', (W, H), 0); d = ImageDraw.Draw(sh)
    c, _ = cam.proj((0, 0, 0)); s = 1420 * SS / 44.0
    d.ellipse([c[0] - 9 * s, c[1] - 1.2 * s, c[0] + 9 * s, c[1] + 1.2 * s], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(26 * SS)); k = Image.new('RGBA', (W, H), (0, 0, 0, 0)); k.putalpha(sh)
    im = Image.alpha_composite(im, k)
    # warm backlight halo behind the group so the dark phone separates
    yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
    hc, _ = cam.proj((0, 2.2 + 16, -3))
    halo = np.exp(-(((xx2 - hc[0]) / (0.36 * W)) ** 2 + ((yy2 - hc[1]) / (0.20 * H)) ** 2))
    hk = Image.new('RGBA', (W, H), (255, 170, 120, 0)); hk.putalpha(Image.fromarray((halo * 120).astype(np.uint8), 'L'))
    im = Image.alpha_composite(im, hk)
    ph = render_phones(cam, phones, (W, H))
    # rim light: thin warm edge on the top/right silhouette edges, layered falloff
    al = ph.getchannel('A')
    sh_al = ImageChops.offset(al, -3 * SS, 3 * SS)
    edge = ImageChops.subtract(al, sh_al)
    rimL = Image.new('RGBA', (W, H), (255, 214, 180, 0)); rimL.putalpha(edge.point(lambda v: int(v * 0.85)))
    rimG = Image.new('RGBA', (W, H), (255, 170, 120, 0)); rimG.putalpha(edge.filter(ImageFilter.GaussianBlur(8 * SS)).point(lambda v: min(255, int(v * 1.6))))
    # depth of field on the back row: render the rear phones softer
    im = Image.alpha_composite(im, rimG)
    im = Image.alpha_composite(im, ph)
    im = Image.alpha_composite(im, rimL)
    # haze over everything, lighter at top, dust specks
    rng = np.random.default_rng(11)
    dust = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(dust)
    for i in range(90):
        x, y, r = rng.uniform(0, W), rng.uniform(0, 0.85 * H), rng.uniform(0.8, 2.4) * SS
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 226, 200, int(rng.uniform(60, 170))))
    im = Image.alpha_composite(im, dust.filter(ImageFilter.GaussianBlur(1.2 * SS)))
    # bloom on bright parts
    rgb = np.asarray(im.convert('RGB'), np.float32)
    br = np.clip((rgb.max(axis=2) - 200) / 55, 0, 1)[..., None] * rgb
    bl = Image.fromarray(br.astype(np.uint8), 'RGB').filter(ImageFilter.GaussianBlur(24 * SS))
    im = Image.fromarray(np.clip(rgb + np.asarray(bl, np.float32) * 0.5, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    # title
    if key == 'hero':
      im = Image.alpha_composite(im, text_layer([('Google', 'Poppins-Regular.ttf', 46, 268, (255, 236, 226, 235), 6),
                                              ('Pixel 11 Pro XL', 'Poppins-SemiBold.ttf', 112, 352, (255, 255, 255, 255), 0)]))
      im = Image.alpha_composite(im, chips_row(448, [('Canyon', (232, 140, 120)), ('Fog', (204, 216, 208)),
                                                   ('Olive', (132, 138, 108)), ('Obsidian', (46, 48, 50))]))
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vg = 1 - 0.38 * np.clip(((xx / W - 0.5) / 0.62) ** 2 + ((yy / H - 0.48) / 0.62) ** 2, 0, 1)
    a = np.asarray(im.convert('RGB'), np.float32) * vg[..., None]
    out_im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').resize((1080, 1920), Image.LANCZOS)
    out_im.save(out)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/ref.png', sys.argv[2] if len(sys.argv) > 2 else 'hero')
