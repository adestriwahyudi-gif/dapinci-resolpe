# gfx2.py - detailed small graphics (adez 2026-12-04: "untuk tag harga dan aset kecil perhatikan detailnya, buat lebih
# detail dan menarik"). Every asset: layered shape, subtle gradient, glossy top sheen, inner top highlight + inner bottom
# shade, thin rim, soft drop shadow (+ optional colour glow), icon next to the text. Drawn at 2x and downsampled.
# Canvas sizes match the old flat versions (pad 40 px), so the scene comps keep their layout.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from gfx import font, T, YEL, RED

SS = 2
WHITE = (255, 255, 255); DARK = (20, 22, 30); GREEN = (36, 184, 88); REDC = (214, 36, 44); INK = (28, 32, 46)


def lt(c, k): return tuple(int(round(v + (255 - v) * k)) for v in c)
def dk(c, k): return tuple(int(round(v * (1 - k))) for v in c)


def vgrad(w, h, stops):
    """vertical gradient RGBA, stops [(pos 0..1, (r,g,b))]"""
    v = np.linspace(0, 1, h); xs = [s[0] for s in stops]
    out = np.stack([np.interp(v, xs, [s[1][c] for s in stops]) for c in range(3)], -1).astype(np.float32)
    arr = np.repeat(out[:, None, :], w, axis=1)
    return Image.fromarray(np.dstack([arr, np.full((h, w, 1), 255.0)]).clip(0, 255).astype(np.uint8), 'RGBA')


def rrmask(w, h, r, box=None):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle(box or [0, 0, w - 1, h - 1], int(r), fill=255); return m


def masked(img, mask):
    img = img.copy(); img.putalpha(ImageChops.multiply(img.getchannel('A'), mask)); return img


def paint(base, color, alpha):
    lay = Image.new('RGBA', base.size, tuple(color) + (0,)); lay.putalpha(alpha); return Image.alpha_composite(base, lay)


def scaleL(m, k):
    return m.point(lambda v: int(v * k))


def inner(mask, off, blur, alpha):
    """edge band inside the shape on the side the offset points away from (0..alpha)"""
    w, h = mask.size; inv = Image.new('L', (w, h), 255); inv.paste(ImageChops.invert(mask), off)
    return scaleL(ImageChops.multiply(inv.filter(ImageFilter.GaussianBlur(max(blur, 0.1))), mask), alpha / 255.0)


def erode(mask, px):
    """MinFilter that also erodes at the image border (PIL replicates border pixels)"""
    from PIL import ImageOps
    b = px + 2; e = ImageOps.expand(mask, border=b, fill=0)
    while px > 0:
        k = min(px, 12); e = e.filter(ImageFilter.MinFilter(2 * k + 1)); px -= k
    return e.crop((b, b, b + mask.width, b + mask.height))


def edge(mask, px):
    return ImageChops.subtract(mask, erode(mask, px))


def body(mask, stops, base, gloss=0.42, rim=0.55, sheen_box=None):
    """glossy filled shape: gradient + top sheen + inner highlight/shade + thin darker rim"""
    w, h = mask.size; bb = mask.getbbox(); hh = bb[3] - bb[1]
    im = masked(vgrad(w, h, stops), mask)
    sb = sheen_box or [bb[0] + hh * 0.10, bb[1] + hh * 0.07, bb[2] - hh * 0.10, bb[1] + hh * 0.50]
    sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).rounded_rectangle([int(v) for v in sb], int(hh * 0.22), fill=255)
    fade = vgrad(w, h, [(0, (255, 255, 255)), ((sb[1] - 0) / h, (255, 255, 255)), (min(sb[3] / h, 1), (30, 30, 30)), (1, (0, 0, 0))]).getchannel('R')
    sh = ImageChops.multiply(sh, fade).filter(ImageFilter.GaussianBlur(hh * 0.02))
    im = paint(im, WHITE, ImageChops.multiply(scaleL(sh, gloss), mask))
    im = paint(im, dk(base, 0.55), inner(mask, (0, -int(hh * 0.07)), hh * 0.06, 120))
    im = paint(im, WHITE, inner(mask, (0, int(hh * 0.035)), hh * 0.02, 150))
    if rim: im = paint(im, dk(base, 0.45), scaleL(edge(mask, SS), rim))
    return im


def finish(im, pad=40, shadow=(0, 14, 16, 150), glow=None, glow_a=110, out=None):
    """im is drawn at SS scale: add padding, drop shadow, optional colour glow, downsample, save"""
    P = pad * SS; w, h = im.size
    can = Image.new('RGBA', (w + 2 * P, h + 2 * P), (0, 0, 0, 0)); a = im.getchannel('A')
    if glow:
        g = Image.new('L', can.size, 0); g.paste(a, (P, P))
        can = paint(can, glow, scaleL(g.filter(ImageFilter.GaussianBlur(20 * SS)), glow_a / 255.0))
    if shadow:
        dx, dy, bl, al = shadow; s = Image.new('L', can.size, 0); s.paste(a, (P + dx * SS, P + dy * SS))
        can = paint(can, (0, 0, 0), scaleL(s.filter(ImageFilter.GaussianBlur(bl * SS)), al / 255.0))
    can.alpha_composite(im, (P, P))
    res = can.resize((can.width // SS, can.height // SS), Image.LANCZOS)
    if out: res.save(T + out)
    return res


def text_size(txt, sz):
    f = font(sz); d = ImageDraw.Draw(Image.new('RGBA', (4, 4))); return d.textlength(txt, font=f), f


def press_text(im, xy, txt, sz, col, anchor='mm', dark_on_light=None):
    """bold text with a letterpress highlight (dark text) or a soft drop shadow (light text)"""
    f = font(sz); d = ImageDraw.Draw(im); x, y = xy
    lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
    if dark_on_light is None: dark_on_light = lum < 128
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    if dark_on_light: dl.text((x, y + 2.5 * SS), txt, font=f, fill=(255, 255, 255, 150), anchor=anchor)
    else: dl.text((x, y + 3 * SS), txt, font=f, fill=(0, 0, 0, 120), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(0.8 * SS)); im.alpha_composite(lay)
    ImageDraw.Draw(im).text((x, y), txt, font=f, fill=tuple(col) + (255,), anchor=anchor)
    return im


# ---------------- icons: draw an L mask of the glyph inside a box of side s at (x, y) ----------------
def glyph(kind, s):
    m = Image.new('L', (s, s), 0); d = ImageDraw.Draw(m); u = s / 100.0
    L = lambda pts, w: d.line([(p[0] * u, p[1] * u) for p in pts], fill=255, width=int(w * u), joint='curve')
    if kind == 'check': L([(22, 52), (42, 72), (78, 30)], 14)
    elif kind == 'cross': L([(28, 28), (72, 72)], 14); L([(72, 28), (28, 72)], 14)
    elif kind == 'bolt': d.polygon([(p[0] * u, p[1] * u) for p in [(58, 6), (22, 56), (46, 56), (38, 94), (78, 40), (54, 40)]], fill=255)
    elif kind == 'cal':
        d.rounded_rectangle([16 * u, 22 * u, 84 * u, 84 * u], 10 * u, fill=255)
        d.rectangle([22 * u, 42 * u, 78 * u, 78 * u], fill=0)
        for cx in (34, 50, 66):
            for cy in (52, 66): d.rectangle([(cx - 5) * u, (cy - 4) * u, (cx + 5) * u, (cy + 4) * u], fill=255)
        for cx in (34, 66): d.rounded_rectangle([(cx - 4) * u, 12 * u, (cx + 4) * u, 30 * u], 3 * u, fill=255)
    elif kind == 'tag':
        d.polygon([(p[0] * u, p[1] * u) for p in [(14, 50), (40, 18), (86, 18), (86, 82), (40, 82)]], fill=255)
        d.ellipse([30 * u, 42 * u, 46 * u, 58 * u], fill=0)
    elif kind == 'moon':
        d.ellipse([14 * u, 14 * u, 86 * u, 86 * u], fill=255); d.ellipse([36 * u, 4 * u, 100 * u, 68 * u], fill=0)
    elif kind == 'crown':
        d.polygon([(p[0] * u, p[1] * u) for p in [(12, 76), (16, 30), (36, 52), (50, 20), (64, 52), (84, 30), (88, 76)]], fill=255)
    elif kind == 'wifi':
        for r_, w_ in ((40, 11), (26, 11)): d.arc([(50 - r_) * u, (66 - r_) * u, (50 + r_) * u, (66 + r_) * u], 215, 325, fill=255, width=int(w_ * u))
        d.ellipse([42 * u, 58 * u, 58 * u, 74 * u], fill=255)
    elif kind == 'screen':
        d.rounded_rectangle([12 * u, 20 * u, 88 * u, 74 * u], 8 * u, fill=255); d.rectangle([20 * u, 28 * u, 80 * u, 66 * u], fill=0)
        L([(24, 56), (36, 40), (50, 54), (64, 36), (76, 50)], 7); d.rectangle([40 * u, 78 * u, 60 * u, 86 * u], fill=255)
    elif kind == 'card':
        d.polygon([(p[0] * u, p[1] * u) for p in [(24, 10), (66, 10), (80, 24), (80, 90), (24, 90)]], fill=255)
        for k in range(4): d.rectangle([(32 + k * 11) * u, 18 * u, (38 + k * 11) * u, 34 * u], fill=0)
    elif kind == 'phone':
        d.rounded_rectangle([28 * u, 8 * u, 72 * u, 92 * u], 10 * u, fill=255); d.rectangle([34 * u, 18 * u, 66 * u, 76 * u], fill=0)
        d.ellipse([45 * u, 80 * u, 55 * u, 88 * u], fill=0)
    elif kind == 'sun':
        d.ellipse([32 * u, 32 * u, 68 * u, 68 * u], fill=255)
        for k in range(8):
            a = k * math.pi / 4; L([(50 + 26 * math.cos(a), 50 + 26 * math.sin(a)), (50 + 40 * math.cos(a), 50 + 40 * math.sin(a))], 8)
    elif kind == 'star':
        pts = [(50 + (40 if k % 2 == 0 else 17) * math.cos(-math.pi / 2 + k * math.pi / 5), 50 + (40 if k % 2 == 0 else 17) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
        d.polygon([(p[0] * u, p[1] * u) for p in pts], fill=255)
    elif kind == 'flag':
        d.ellipse([0, 0, s - 1, s - 1], fill=255)
    return m


def icon_disc(im, cx, cy, dia, kind, disc, ink):
    """glossy round icon badge: gradient disc + rim + glyph (flag = red/white halves)"""
    dia = int(dia); x0, y0 = int(cx - dia / 2), int(cy - dia / 2)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([x0, y0, x0 + dia, y0 + dia], fill=255)
    if kind == 'flag':
        fl = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
        d.rectangle([x0, y0, x0 + dia, cy], fill=(224, 30, 40, 255)); d.rectangle([x0, cy, x0 + dia, y0 + dia], fill=(250, 250, 252, 255))
        fl = masked(fl, m); im.alpha_composite(fl)
        sh =Image.new('L', im.size, 0); ImageDraw.Draw(sh).ellipse([x0 + dia * 0.14, y0 + dia * 0.06, x0 + dia * 0.86, y0 + dia * 0.46], fill=255)
        im = paint(im, WHITE, scaleL(sh.filter(ImageFilter.GaussianBlur(dia * 0.04)), 0.35))
        return paint(im, (90, 90, 100), scaleL(edge(m, SS), 0.9))
    stops = [(0, lt(disc, 0.25)), (1, dk(disc, 0.18))] if disc != WHITE else [(0, (255, 255, 255)), (1, (220, 224, 232))]
    im.alpha_composite(body(m, stops, disc, gloss=0.35, rim=0.6))
    g = glyph(kind, int(dia * 0.66)); gm = Image.new('L', im.size, 0); gm.paste(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
    im = paint(im, (0, 0, 0), scaleL(ImageChops.offset(gm, 0, int(SS * 1.5)).filter(ImageFilter.GaussianBlur(SS)), 0.25))
    return paint(im, ink, gm)


# ---------------- pills / chips ----------------
def pill(text, size=64, fg=DARK, base=WHITE, icon=None, icon_disc_col=None, icon_ink=None, padx=50, h=None, glow=None, out=None):
    tw, f = text_size(text, size * SS); h = (h or int(size * 2.0)) * SS; padx *= SS
    lead = int(h * 0.96) if icon else padx
    w = int(lead + tw + padx)
    m = rrmask(w, h, h // 2)
    stops = [(0, (255, 255, 255)), (0.5, (250, 251, 253)), (1, (220, 225, 235))] if base == WHITE else \
            [(0, lt(base, 0.22)), (0.55, base), (1, dk(base, 0.16))]
    im = body(m, stops, base, gloss=0.30 if base == WHITE else 0.42, rim=0.35 if base == WHITE else 0.55)
    if icon:
        dc = icon_disc_col or (GREEN if icon == 'check' else (dk(base, 0.25) if base != WHITE else INK))
        ik = icon_ink or (WHITE if dc != WHITE else base)
        im = icon_disc(im, h / 2, h / 2, h * 0.70, icon, dc, ik)
    press_text(im, (lead + tw / 2, h / 2 + 3 * SS), text, size * SS, fg)
    return finish(im, glow=glow, out=out)


def button3d(text, base, icon, size=70, out=None):
    """chunky push button: darker slab underneath, glossy face, icon disc, white text"""
    tw, f = text_size(text, size * SS); fh = int(size * 1.83) * SS; th = 12 * SS; padx = 36 * SS
    lead = int(fh * 0.92); w = int(lead + tw + padx); h = fh + th
    slab = rrmask(w, h, fh // 2, [0, th, w - 1, h - 1])
    im = masked(vgrad(w, h, [(0, dk(base, 0.35)), (1, dk(base, 0.55))]), slab)
    face = rrmask(w, h, fh // 2, [0, 0, w - 1, fh - 1])
    im.alpha_composite(body(face, [(0, lt(base, 0.28)), (0.55, base), (1, dk(base, 0.12))], base, gloss=0.45, rim=0.5))
    im = icon_disc(im, fh / 2, fh / 2, fh * 0.62, icon, WHITE, base)
    press_text(im, (lead + tw / 2, fh / 2 + 3 * SS), text, size * SS, WHITE)
    return finish(im, glow=base, glow_a=90, out=out)


# ---------------- price hang tag ----------------
def hangtag(paper, ink, label, foot, out=None, dash_col=None, seed=1):
    """900x300 price tag (old canvas, pad 40 -> 980x380): pointed left end, metal eyelet + cord, perforation,
    dashed inner border, small print top/bottom; the live price text sits in the middle (Fusion)"""
    w, h = 900 * SS, 300 * SS
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([90 * SS, 0, w - 1, h - 1], 34 * SS, fill=255); d.polygon([(0, h / 2), (128 * SS, 0), (128 * SS, h - 1)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(9 * SS)).point(lambda v: 255 if v > 127 else 0)           # rounded tip
    ey, ex = h / 2, 96 * SS; ro, ri = 31 * SS, 15 * SS
    ImageDraw.Draw(m).ellipse([ex - ri, ey - ri, ex + ri, ey + ri], fill=0)                        # punched hole
    im = masked(vgrad(w, h, paper), m)
    rng = np.random.default_rng(seed)
    nz = rng.normal(0, 1, (h // 4, w // 4)).astype(np.float32)
    nz = np.array(Image.fromarray(((nz * 18) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32)
    fib = ((nz - 128) / 128.0 * 0.5 + 0.5)
    im = paint(im, (0, 0, 0), ImageChops.multiply(Image.fromarray((np.clip(0.5 - fib, 0, 1) * 60).astype(np.uint8)), m))
    im = paint(im, WHITE, ImageChops.multiply(Image.fromarray((np.clip(fib - 0.5, 0, 1) * 60).astype(np.uint8)), m))
    base = paper[len(paper) // 2][1]
    im = paint(im, dk(base, 0.5), inner(m, (0, -9 * SS), 8 * SS, 90))
    im = paint(im, WHITE, inner(m, (0, 5 * SS), 3 * SS, 170))
    dc = dash_col or dk(base, 0.5)
    inset = erode(m, 17 * SS); e = edge(inset, int(2.4 * SS))
    yy, xx = np.mgrid[0:h, 0:w]; dash = Image.fromarray((((xx + yy) // (11 * SS)) % 2 * 255).astype(np.uint8))
    im = paint(im, dc, scaleL(ImageChops.multiply(e, dash), 0.8))
    dd = ImageDraw.Draw(im)
    for yv in range(30 * SS, h - 28 * SS, 15 * SS):                                                  # perforation
        dd.ellipse([196 * SS - 3 * SS, yv - 3 * SS, 196 * SS + 3 * SS, yv + 3 * SS], fill=dk(base, 0.3) + (140,))
    # eyelet: metal ring with inner shadow
    rm = Image.new('L', (w, h), 0); ImageDraw.Draw(rm).ellipse([ex - ro, ey - ro, ex + ro, ey + ro], fill=255); ImageDraw.Draw(rm).ellipse([ex - ri, ey - ri, ex + ri, ey + ri], fill=0)
    im = paint(im, (0, 0, 0), scaleL(ImageChops.offset(rm, 0, 3 * SS).filter(ImageFilter.GaussianBlur(3 * SS)), 0.35))
    im.alpha_composite(body(rm, [(0, (250, 250, 252)), (0.5, (176, 182, 194)), (1, (120, 126, 140))], (160, 166, 178), gloss=0.5, rim=0.8))
    # small print
    lab = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dl = ImageDraw.Draw(lab)
    dl.text((236 * SS, 70 * SS), label, font=font(27 * SS), fill=tuple(ink) + (175,), anchor='lm')
    dl.line([(236 * SS, 91 * SS), (236 * SS + text_size(label, 27 * SS)[0], 91 * SS)], fill=tuple(ink) + (90,), width=2 * SS)
    dl.text((236 * SS, 254 * SS), foot, font=font(24 * SS), fill=tuple(ink) + (150,), anchor='lm')
    bx = 640 * SS
    for k in range(46):                                                                            # barcode
        bw = int(rng.choice([1, 1, 2, 3]) * 1.6 * SS)
        if rng.random() < 0.72: dl.rectangle([bx, 228 * SS, bx + bw, 270 * SS], fill=tuple(ink) + (200,))
        bx += bw + int(1.6 * SS)
        if bx > 860 * SS: break
    im.alpha_composite(lab)
    res = finish(im, shadow=(4, 14, 16, 150))
    # cord from the eyelet out to the top-left corner (drawn at 1x on the padded canvas)
    cv = Image.new('RGBA', (res.width * SS, res.height * SS), (0, 0, 0, 0)); dc_ = ImageDraw.Draw(cv)
    P = 40 * SS; p0 = (P + ex, P + ey); p3 = (6 * SS, 8 * SS); c1 = (P + ex - 50 * SS, P + ey - 40 * SS); c2 = (40 * SS, 70 * SS)
    pts = [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * e_ for a, b, c, e_ in zip(p0, c1, c2, p3)) for t in np.linspace(0, 1, 60)]
    shc = Image.new('RGBA', cv.size, (0, 0, 0, 0)); ImageDraw.Draw(shc).line([(x + 3 * SS, y + 6 * SS) for x, y in pts], fill=(0, 0, 0, 110), width=7 * SS, joint='curve')
    cv.alpha_composite(shc.filter(ImageFilter.GaussianBlur(3 * SS)))
    dc_.line(pts, fill=(176, 32, 38, 255), width=7 * SS, joint='curve'); dc_.line([(x - 1.5 * SS, y - 1.5 * SS) for x, y in pts], fill=(240, 120, 110, 200), width=2 * SS, joint='curve')
    cord = cv.resize(res.size, Image.LANCZOS)
    out_im = Image.alpha_composite(res, cord)                                                     # cord runs out of the eyelet, over the tag
    if out: out_im.save(T + out)
    return out_im


def marker_slash(out=None, seed=3):
    """red marker stroke across the old price (900x120 canvas, same as before)"""
    w, h = 900 * SS, 120 * SS; rng = np.random.default_rng(seed)
    p0, p1 = np.array([24.0, 98.0]) * SS, np.array([876.0, 22.0]) * SS
    n = 120; t = np.linspace(0, 1, n); dirv = (p1 - p0) / np.linalg.norm(p1 - p0); nrm = np.array([-dirv[1], dirv[0]])
    wid = (8 + 24 * np.sin(np.pi * np.clip(t * 1.15 - 0.05, 0, 1)) ** 0.5) * SS * (1 + 0.06 * rng.normal(size=n))
    cen = p0[None] + (p1 - p0)[None] * t[:, None] + nrm[None] * (np.sin(t * 7) * 2.0 * SS)[:, None]
    poly = [tuple(cen[i] + nrm * wid[i] / 2) for i in range(n)] + [tuple(cen[i] - nrm * wid[i] / 2) for i in range(n - 1, -1, -1)]
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2 * SS))
    im = masked(vgrad(w, h, [(0, (246, 70, 66)), (1, (190, 20, 30))]), m)
    st = Image.new('L', (w, h), 0); ImageDraw.Draw(st).line([tuple(cen[i] + nrm * wid[i] * 0.18) for i in range(8, n - 8)], fill=255, width=3 * SS)
    im = paint(im, (255, 190, 180), scaleL(st.filter(ImageFilter.GaussianBlur(1.5 * SS)), 0.55))
    im = paint(im, (120, 0, 10), scaleL(edge(m, SS), 0.6))
    can = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s = Image.new('L', (w, h), 0); s.paste(m, (2 * SS, 5 * SS))
    can = paint(can, (0, 0, 0), scaleL(s.filter(ImageFilter.GaussianBlur(4 * SS)), 0.45)); can.alpha_composite(im)
    res = can.resize((900, 120), Image.LANCZOS)
    if out: res.save(T + out)
    return res


def rubber_stamp(lines, w, h, angle, size, out=None, col=(208, 28, 40), seed=5):
    """ink stamp: thick + thin border, text, blotchy ink texture, slight roughness; rotated like before"""
    W_, H_ = w * SS, h * SS; rng = np.random.default_rng(seed)
    m = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([8 * SS, 8 * SS, W_ - 8 * SS, H_ - 8 * SS], 30 * SS, outline=255, width=15 * SS)
    d.rounded_rectangle([30 * SS, 30 * SS, W_ - 30 * SS, H_ - 30 * SS], 18 * SS, outline=255, width=4 * SS)
    n = len(lines)
    for i, ln in enumerate(lines):
        y = H_ / 2 + (i - (n - 1) / 2) * size * SS * 1.18
        d.text((W_ / 2, y + 4 * SS), ln, font=font(size * SS), fill=255, anchor='mm')
    nz = rng.random((H_ // 6, W_ // 6)).astype(np.float32)
    nz = np.array(Image.fromarray((nz * 255).astype(np.uint8)).resize((W_, H_), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3 * SS))).astype(np.float32) / 255
    ink = np.clip((nz - 0.12) * 2.6, 0.5, 1.0)
    speck = (rng.random((H_, W_)) > 0.985).astype(np.float32)
    speck = np.array(Image.fromarray((speck * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2 * SS))).astype(np.float32) / 255
    a = np.array(m).astype(np.float32) / 255 * ink * (1 - np.clip(speck * 3, 0, 1))
    arr = np.zeros((H_, W_, 4), np.float32); arr[..., :3] = col; arr[..., 3] = a * 235
    im = Image.fromarray(arr.astype(np.uint8), 'RGBA').resize((w, h), Image.LANCZOS)
    res = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    if out: res.save(T + out)
    return res


def badge_disc(size=300, fill=RED, out=None):
    """counter badge: glossy red disc + metallic white ring + soft shadow (number is live text in Fusion)"""
    S = size * SS; pad = int(S * 0.08); im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ring = Image.new('L', (S, S), 0); ImageDraw.Draw(ring).ellipse([pad, pad, S - pad, S - pad], fill=255)
    b = int((S - 2 * pad) * 0.045); disc = Image.new('L', (S, S), 0); ImageDraw.Draw(disc).ellipse([pad + b, pad + b, S - pad - b, S - pad - b], fill=255)
    sh = Image.new('L', (S, S), 0); sh.paste(ring, (0, 8 * SS)); im = paint(im, (0, 0, 0), scaleL(sh.filter(ImageFilter.GaussianBlur(9 * SS)), 0.55))
    im.alpha_composite(body(ring, [(0, (255, 255, 255)), (0.6, (226, 230, 238)), (1, (180, 186, 198))], (200, 205, 215), gloss=0.3, rim=0.5))
    im.alpha_composite(body(disc, [(0, lt(fill, 0.22)), (0.6, fill), (1, dk(fill, 0.25))], fill, gloss=0.38, rim=0.7,
                            sheen_box=[S * 0.24, pad + b + S * 0.04, S * 0.76, S * 0.42]))
    res = im.resize((size, size), Image.LANCZOS)
    if out: res.save(T + out)
    return res


# ---------------- icons / objects ----------------
def gold_stops(): return [(0, (255, 240, 160)), (0.45, (250, 196, 40)), (1, (186, 112, 8))]


def crown(out=None):
    """metallic gold crown with faceted gems and sparkles (520x380 + pad 40 = 600x460)"""
    w, h = 520 * SS, 380 * SS; u = SS
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(20 * u, 330 * u), (40 * u, 92 * u), (150 * u, 215 * u), (260 * u, 34 * u), (370 * u, 215 * u), (480 * u, 92 * u), (500 * u, 330 * u)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(4 * u)).point(lambda v: 255 if v > 127 else 0)
    im = body(m, gold_stops(), (230, 170, 30), gloss=0.35, rim=0.8)
    band = rrmask(w, h, 14 * u, [14 * u, 290 * u, 506 * u, 366 * u])
    im.alpha_composite(body(band, [(0, (255, 226, 120)), (0.5, (232, 164, 24)), (1, (160, 92, 6))], (220, 150, 20), gloss=0.45, rim=0.9))
    for x0, y0, r in ((40, 92, 24), (260, 34, 28), (480, 92, 24)):                                    # pearls on the spikes
        pm = Image.new('L', (w, h), 0); ImageDraw.Draw(pm).ellipse([(x0 - r) * u, (y0 - r) * u, (x0 + r) * u, (y0 + r) * u], fill=255)
        im.alpha_composite(body(pm, [(0, (255, 255, 250)), (1, (226, 210, 170))], (240, 230, 200), gloss=0.6, rim=0.5))
    for x0, col in ((130, (220, 30, 60)), (260, (40, 110, 230)), (390, (220, 30, 60))):               # gems on the band
        gm = Image.new('L', (w, h), 0); ImageDraw.Draw(gm).polygon([((x0 + dx) * u, (328 + dy) * u) for dx, dy in ((-26, 0), (0, -26), (26, 0), (0, 26))], fill=255)
        im.alpha_composite(body(gm, [(0, lt(col, 0.45)), (0.5, col), (1, dk(col, 0.4))], col, gloss=0.6, rim=0.9))
        ImageDraw.Draw(im).line([((x0 - 8) * u, (318) * u), ((x0 - 2) * u, (312) * u)], fill=(255, 255, 255, 230), width=4 * u)
    for x0, y0, r in ((95, 150, 16), (420, 140, 13), (300, 120, 10)):                                 # sparkles
        sp = glyph('star', int(r * 2 * u)); spm = Image.new('L', (w, h), 0); spm.paste(sp, (int((x0 - r) * u), int((y0 - r) * u)))
        im = paint(im, (255, 255, 240), spm)
    return finish(im, glow=(255, 200, 60), glow_a=70, out=out)


def bolt_icon(out=None):
    w, h = 300 * SS, 420 * SS; u = SS
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon([(190 * u, 0), (40 * u, 240 * u), (140 * u, 240 * u), (100 * u, 420 * u - 1), (270 * u, 160 * u), (165 * u, 160 * u)], fill=255)
    im = body(m, [(0, (255, 244, 150)), (0.5, (255, 200, 20)), (1, (240, 130, 0))], (250, 180, 10), gloss=0.0, rim=0.9)
    im = paint(im, WHITE, inner(m, (5 * u, 6 * u), 3 * u, 200))
    return finish(im, glow=(255, 190, 30), glow_a=150, out=out)


def clock_icon(out=None, hand_out=None):
    """clock face (300 + pad 40 = 380, centre 190,190) and the spinning minute hand on the same canvas"""
    w = 300 * SS; u = SS; c = w / 2
    im = Image.new('RGBA', (w, w), (0, 0, 0, 0))
    face = Image.new('L', (w, w), 0); ImageDraw.Draw(face).ellipse([18 * u, 18 * u, w - 18 * u, w - 18 * u], fill=255)
    im.alpha_composite(masked(vgrad(w, w, [(0, (44, 50, 70)), (1, (14, 16, 24))]), scaleL(face, 0.82)))
    ring = Image.new('L', (w, w), 0); ImageDraw.Draw(ring).ellipse([6 * u, 6 * u, w - 6 * u, w - 6 * u], fill=255); ImageDraw.Draw(ring).ellipse([26 * u, 26 * u, w - 26 * u, w - 26 * u], fill=0)
    im.alpha_composite(body(ring, [(0, (255, 255, 255)), (0.5, (214, 220, 232)), (1, (150, 158, 176))], (200, 206, 220), gloss=0.4, rim=0.6))
    d = ImageDraw.Draw(im)
    for k in range(60):
        a = k * math.pi / 30; big = k % 5 == 0; r0 = 98 if big else 108
        col = YEL + (255,) if k % 15 == 0 else (255, 255, 255, 235 if big else 120)
        d.line([(c + r0 * u * math.cos(a), c + r0 * u * math.sin(a)), (c + 116 * u * math.cos(a), c + 116 * u * math.sin(a))], fill=col, width=(7 if big else 2) * u)
    hm = Image.new('L', (w, w), 0); ImageDraw.Draw(hm).line([(c, c), (c + 62 * u, c + 34 * u)], fill=255, width=13 * u)
    im = paint(im, (0, 0, 0), scaleL(ImageChops.offset(hm, 0, 4 * u).filter(ImageFilter.GaussianBlur(3 * u)), 0.5)); im = paint(im, WHITE, hm)
    gl = Image.new('L', (w, w), 0); ImageDraw.Draw(gl).ellipse([60 * u, 34 * u, 240 * u, 140 * u], fill=255)
    im = paint(im, WHITE, ImageChops.multiply(scaleL(gl.filter(ImageFilter.GaussianBlur(20 * u)), 0.10), face))
    res = finish(im, out=out)
    if hand_out:                                                                                    # tapered yellow minute hand + hub, same canvas
        H2 = 380 * SS; hc = H2 / 2; hi = Image.new('RGBA', (H2, H2), (0, 0, 0, 0))
        mm = Image.new('L', (H2, H2), 0); ImageDraw.Draw(mm).polygon([(hc - 7 * u, hc + 14 * u), (hc - 2.5 * u, hc - 92 * u), (hc + 2.5 * u, hc - 92 * u), (hc + 7 * u, hc + 14 * u)], fill=255)
        hi = paint(hi, YEL, scaleL(mm.filter(ImageFilter.GaussianBlur(6 * u)), 0.5)); hi = paint(hi, (255, 214, 60), mm)
        hub = Image.new('L', (H2, H2), 0); ImageDraw.Draw(hub).ellipse([hc - 15 * u, hc - 15 * u, hc + 15 * u, hc + 15 * u], fill=255)
        hi.alpha_composite(body(hub, [(0, (255, 236, 120)), (1, (220, 150, 0))], YEL, gloss=0.5, rim=0.8))
        hi.resize((380, 380), Image.LANCZOS).save(T + hand_out)
    return res


def battery_shell(out=None):
    """battery outline 820x400 (+pad 40 = 900x480): dark glass well inside a metallic frame; the green fill is merged on top"""
    w, h = 820 * SS, 400 * SS; u = SS
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    well = rrmask(w, h, 44 * u, [26 * u, 26 * u, 744 * u, 374 * u])
    im.alpha_composite(masked(vgrad(w, h, [(0, (26, 30, 42)), (1, (10, 12, 18))]), scaleL(well, 0.78)))
    im = paint(im, (0, 0, 0), inner(well, (0, 10 * u), 10 * u, 160))
    fr = rrmask(w, h, 60 * u, [10 * u, 10 * u, 760 * u, 390 * u]); fr = ImageChops.subtract(fr, rrmask(w, h, 44 * u, [32 * u, 32 * u, 738 * u, 368 * u]))
    im.alpha_composite(body(fr, [(0, (255, 255, 255)), (0.5, (220, 226, 236)), (1, (150, 158, 176))], (210, 216, 228), gloss=0.0, rim=0.7))
    im = paint(im, WHITE, scaleL(edge(rrmask(w, h, 44 * u, [32 * u, 32 * u, 738 * u, 368 * u]), u), 0.3))
    tm = rrmask(w, h, 16 * u, [764 * u, 138 * u, 814 * u, 262 * u])
    im.alpha_composite(body(tm, [(0, (250, 250, 252)), (1, (150, 158, 176))], (210, 216, 228), gloss=0.4, rim=0.7))
    return finish(im, out=out)


def battery_fill(out=None):
    """680x300 green charge fill (rounded), glossy, with faint diagonal charge stripes"""
    w, h = 680 * SS, 300 * SS; u = SS
    m = rrmask(w, h, 36 * u)
    arr = np.zeros((h, w, 3), np.float32); t = np.linspace(0, 1, w)[None, :]
    arr[..., 0] = 110 + 110 * t; arr[..., 1] = 226 - 12 * t; arr[..., 2] = 84 - 20 * t
    v = np.linspace(0, 1, h)[:, None]; arr *= (1.08 - 0.22 * v)[..., None]
    yy, xx = np.mgrid[0:h, 0:w]; stripe = (((xx + yy) // (28 * u)) % 2).astype(np.float32)
    arr *= (1 - 0.06 * stripe)[..., None]
    im = Image.fromarray(np.dstack([arr.clip(0, 255), np.full((h, w, 1), 255.0)]).astype(np.uint8), 'RGBA'); im = masked(im, m)
    sh = rrmask(w, h, 30 * u, [14 * u, 12 * u, w - 14 * u, int(h * 0.42)])
    im = paint(im, WHITE, scaleL(ImageChops.multiply(sh, vgrad(w, h, [(0, (255, 255, 255)), (0.42, (20, 20, 20)), (1, (0, 0, 0))]).getchannel('R')), 0.4))
    im = paint(im, (20, 90, 30), inner(m, (0, -8 * u), 8 * u, 120))
    res = im.resize((680, 300), Image.LANCZOS)
    if out: res.save(T + out)
    return res


def calendar(header, year, out=None, hdr=(214, 34, 44)):
    """desk calendar card 800x900: binder rings, red header, weekday row, big year (letterpress), page curl"""
    w, h = 800 * SS, 900 * SS; u = SS
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    page = rrmask(w, h, 44 * u, [40 * u, 70 * u, 760 * u, 860 * u])
    curl = Image.new('L', (w, h), 0); ImageDraw.Draw(curl).polygon([(760 * u, 760 * u), (760 * u, 860 * u), (660 * u, 860 * u)], fill=255)
    page = ImageChops.subtract(page, curl)
    sh = Image.new('L', (w, h), 0); sh.paste(page, (8 * u, 18 * u)); im = paint(im, (0, 0, 0), scaleL(sh.filter(ImageFilter.GaussianBlur(16 * u)), 0.55))
    im.alpha_composite(body(page, [(0, (255, 255, 255)), (0.6, (246, 247, 250)), (1, (222, 226, 234))], (240, 242, 246), gloss=0.0, rim=0.4))
    hm = ImageChops.multiply(page, rrmask(w, h, 0, [0, 0, w - 1, 270 * u]))
    im.alpha_composite(body(hm, [(0, lt(hdr, 0.2)), (0.6, hdr), (1, dk(hdr, 0.2))], hdr, gloss=0.3, rim=0.0,
                            sheen_box=[60 * u, 80 * u, 740 * u, 160 * u]))
    pc = Image.new('L', (w, h), 0); ImageDraw.Draw(pc).polygon([(760 * u, 760 * u), (660 * u, 860 * u), (676 * u, 776 * u)], fill=255)
    im.alpha_composite(body(pc, [(0, (250, 250, 252)), (1, (190, 196, 208))], (220, 224, 232), gloss=0.0, rim=0.6))
    for x0 in (250, 550):                                                                           # binder rings
        hole = Image.new('L', (w, h), 0); ImageDraw.Draw(hole).ellipse([(x0 - 16) * u, 100 * u, (x0 + 16) * u, 132 * u], fill=255)
        im = paint(im, (60, 10, 14), hole)
        rg = rrmask(w, h, 10 * u, [(x0 - 10) * u, 30 * u, (x0 + 10) * u, 122 * u])
        im.alpha_composite(body(rg, [(0, (255, 255, 255)), (0.5, (190, 196, 208)), (1, (120, 126, 140))], (180, 186, 198), gloss=0.5, rim=0.8))
    press_text(im, (400 * u, 200 * u), header, 92 * u, WHITE)
    days = 'S S R K J S M'.split()
    for i, dd in enumerate(days):
        x = (110 + i * 97) * u
        ImageDraw.Draw(im).text((x, 318 * u), dd, font=font(34 * u), fill=(150, 156, 170, 255) if i < 6 else (214, 34, 44, 220), anchor='mm')
    ImageDraw.Draw(im).line([(80 * u, 352 * u), (720 * u, 352 * u)], fill=(205, 210, 220, 255), width=3 * u)
    press_text(im, (400 * u, 590 * u), year, 250 * u, (24, 28, 40))
    res = im.resize((800, 900), Image.LANCZOS)
    if out: res.save(T + out)
    return res


def collab_card(wordmark, leica, out=None):
    """HUAWEI x LEICA card 900x420 (+pad 40)"""
    w, h = 900 * SS, 420 * SS; u = SS
    m = rrmask(w, h, 50 * u)
    im = body(m, [(0, (255, 255, 255)), (0.6, (248, 249, 252)), (1, (224, 228, 236))], (240, 242, 246), gloss=0.2, rim=0.35)
    gold = edge(rrmask(w, h, 38 * u, [14 * u, 14 * u, w - 14 * u, h - 14 * u]), 2 * u)
    im = paint(im, (205, 160, 60), scaleL(gold, 0.85))
    im.alpha_composite(wordmark.resize((360 * u, 62 * u), Image.LANCZOS), (50 * u, 160 * u))
    xm = Image.new('L', (w, h), 0); ImageDraw.Draw(xm).ellipse([440 * u, 160 * u, 500 * u, 220 * u], fill=255)
    im.alpha_composite(body(xm, [(0, (70, 74, 90)), (1, (24, 26, 34))], (40, 44, 56), gloss=0.4, rim=0.6))
    ImageDraw.Draw(im).text((470 * u, 188 * u), '×', font=font(54 * u), fill=(255, 255, 255, 255), anchor='mm')
    lsh = Image.new('L', (w, h), 0); lsh.paste(leica.resize((300 * u, 300 * u), Image.LANCZOS).getchannel('A'), (560 * u, 52 * u))
    im = paint(im, (0, 0, 0), scaleL(ImageChops.offset(lsh, 0, 6 * u).filter(ImageFilter.GaussianBlur(8 * u)), 0.3))
    im.alpha_composite(leica.resize((300 * u, 300 * u), Image.LANCZOS), (560 * u, 46 * u))
    ImageDraw.Draw(im).text((230 * u, 268 * u), 'CO-ENGINEERED WITH LEICA', font=font(22 * u), fill=(120, 126, 140, 255), anchor='mm')
    return finish(im, out=out)


def step_block(num, active, out=None):
    """ladder step 300x150 (+pad 40): 3D block with thickness and bevel"""
    w, h = 300 * SS, 150 * SS; u = SS; base = YEL if active else (112, 122, 142); th = 14 * u
    slab = rrmask(w, h, 24 * u, [0, th, w - 1, h - 1]); im = masked(vgrad(w, h, [(0, dk(base, 0.3)), (1, dk(base, 0.5))]), slab)
    face = rrmask(w, h, 24 * u, [0, 0, w - 1, h - 1 - th])
    im.alpha_composite(body(face, [(0, lt(base, 0.3)), (0.55, base), (1, dk(base, 0.1))], base, gloss=0.42, rim=0.6))
    press_text(im, (w / 2, (h - th) / 2 + 4 * u), str(num), 92 * u, DARK if active else (235, 238, 245))
    return finish(im, glow=base if active else None, glow_a=70, out=out)


def meter(base, out=None, well=False):
    """horizontal level bar 440x60 (no pad, same as before)"""
    w, h = 440 * SS, 60 * SS; u = SS; m = rrmask(w, h, 30 * u)
    if well:
        im = masked(vgrad(w, h, [(0, (14, 16, 22)), (1, (40, 44, 58))]), m)
        im = paint(im, (0, 0, 0), inner(m, (0, 6 * u), 6 * u, 200)); im = paint(im, (255, 255, 255), scaleL(edge(m, u), 0.25))
    else:
        im = body(m, [(0, lt(base, 0.3)), (0.55, base), (1, dk(base, 0.2))], base, gloss=0.5, rim=0.5)
    res = im.resize((440, 60), Image.LANCZOS)
    if out: res.save(T + out)
    return res


def bar_col(base, out=None):
    """vertical bar 150x700: cylinder shading + gloss stripe + top cap highlight"""
    w, h = 150 * SS, 700 * SS; u = SS; m = rrmask(w, h, 24 * u)
    x = np.linspace(-1, 1, w)[None, :]; shade = (0.78 + 0.32 * np.sqrt(np.clip(1 - x ** 2, 0, 1)))
    arr = np.repeat(np.repeat(np.array(base, np.float32)[None, None, :], h, 0), w, 1) * shade[..., None]
    v = np.linspace(0, 1, h)[:, None]; arr *= (1.05 - 0.12 * v)[..., None]
    im = masked(Image.fromarray(np.dstack([arr.clip(0, 255), np.full((h, w, 1), 255.0)]).astype(np.uint8), 'RGBA'), m)
    st = rrmask(w, h, 12 * u, [int(w * 0.18), 14 * u, int(w * 0.36), h - 14 * u]); im = paint(im, WHITE, scaleL(st.filter(ImageFilter.GaussianBlur(4 * u)), 0.38))
    im = paint(im, WHITE, inner(m, (0, 5 * u), 3 * u, 160)); im = paint(im, dk(base, 0.5), scaleL(edge(m, u), 0.6))
    res = im.resize((150, 700), Image.LANCZOS)
    if out: res.save(T + out)
    return res


def cross_icon(out=None):
    w = 360 * SS; u = SS; m = Image.new('L', (w, w), 0); d = ImageDraw.Draw(m)
    d.line([(60 * u, 60 * u), (300 * u, 300 * u)], fill=255, width=40 * u); d.line([(300 * u, 60 * u), (60 * u, 300 * u)], fill=255, width=40 * u)
    for x, y in ((60, 60), (300, 300), (300, 60), (60, 300)): d.ellipse([(x - 20) * u, (y - 20) * u, (x + 20) * u, (y + 20) * u], fill=255)
    ow = Image.new('L', (w, w), 0); ow.paste(m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MaxFilter(9)), (0, 0))
    im = masked(Image.new('RGBA', (w, w), (255, 255, 255, 255)), ow)
    im.alpha_composite(body(m, [(0, (255, 90, 90)), (0.5, (226, 34, 44)), (1, (160, 14, 24))], (220, 40, 45), gloss=0.0, rim=0.6))
    return finish(im, glow=(230, 40, 45), glow_a=100, out=out)


def comment_bubble(out=None):
    """'Tulis di komentar!' comment card 760x260 (+pad 40): avatar, name line, text, heart, red badge"""
    w, h = 760 * SS, 260 * SS; u = SS
    m = rrmask(w, h, 48 * u, [0, 0, w - 1, 210 * u]); ImageDraw.Draw(m).polygon([(118 * u, 196 * u), (104 * u, 258 * u), (196 * u, 204 * u)], fill=255)
    im = body(m, [(0, (255, 255, 255)), (0.7, (247, 248, 252)), (1, (226, 230, 238))], (240, 242, 246), gloss=0.15, rim=0.3)
    av = Image.new('L', (w, h), 0); ImageDraw.Draw(av).ellipse([42 * u, 52 * u, 148 * u, 158 * u], fill=255)
    im.alpha_composite(body(av, [(0, (120, 170, 255)), (1, (60, 90, 210))], (90, 130, 240), gloss=0.35, rim=0.6))
    gu = Image.new('L', (w, h), 0); dg = ImageDraw.Draw(gu); dg.ellipse([77 * u, 70 * u, 113 * u, 106 * u], fill=255); dg.chord([60 * u, 108 * u, 130 * u, 178 * u], 180, 360, fill=255)
    im = paint(im, WHITE, ImageChops.multiply(gu, av))
    ImageDraw.Draw(im).text((180 * u, 70 * u), '@kamu  ·  baru saja', font=font(26 * u), fill=(140, 146, 160, 255), anchor='lm')
    press_text(im, (180 * u, 128 * u), 'Tulis di komentar!', 50 * u, DARK, anchor='lm')
    hx, hy = 708 * u, 116 * u; hm = Image.new('L', (w, h), 0); dh = ImageDraw.Draw(hm)
    dh.ellipse([hx - 26 * u, hy - 20 * u, hx, hy + 6 * u], fill=255); dh.ellipse([hx, hy - 20 * u, hx + 26 * u, hy + 6 * u], fill=255)
    dh.polygon([(hx - 25 * u, hy - 2 * u), (hx + 25 * u, hy - 2 * u), (hx, hy + 26 * u)], fill=255)
    im.alpha_composite(body(hm, [(0, (255, 110, 120)), (1, (210, 30, 50))], (230, 50, 70), gloss=0.4, rim=0.6))
    res = finish(im)
    bd = badge_disc(110); res.alpha_composite(bd, (8, 6))
    d = ImageDraw.Draw(res); d.text((8 + 55, 6 + 57), '1', font=font(54), fill=(255, 255, 255, 255), anchor='mm')
    if out: res.save(T + out)
    return res


def grad_text(text, size, col, stroke=0, stroke_col=(0, 0, 0), glow=None, out=None):
    """bigtext() with a vertical gradient fill + gloss (same canvas rules as prep_rest.bigtext)"""
    f = font(size); d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    b = d0.textbbox((0, 0), text, font=f, stroke_width=stroke); w, h = b[2] - b[0] + 80, b[3] - b[1] + 80
    mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).text((40 - b[0], 40 - b[1]), text, font=f, fill=255)
    st = Image.new('L', (w, h), 0); ImageDraw.Draw(st).text((40 - b[0], 40 - b[1]), text, font=f, fill=255, stroke_width=stroke)
    im = masked(Image.new('RGBA', (w, h), tuple(stroke_col) + (255,)), st)
    bb = mk.getbbox(); top, bot = bb[1] / h, bb[3] / h
    g = masked(vgrad(w, h, [(0, lt(col, 0.45)), (top, lt(col, 0.45)), ((top + bot) / 2, col), (bot, dk(col, 0.18)), (1, dk(col, 0.18))]), mk)
    im.alpha_composite(g); im = paint(im, WHITE, inner(mk, (0, 3), 2, 170))
    if glow:
        gg = Image.new('RGBA', (w, h), (0, 0, 0, 0)); gg = paint(gg, glow, st.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(18))); im = Image.alpha_composite(gg, im)
    W_, H_ = im.size; can = Image.new('RGBA', (W_ + 60, H_ + 60), (0, 0, 0, 0))
    sh = Image.new('L', can.size, 0); sh.paste(im.getchannel('A'), (36, 44)); can = paint(can, (0, 0, 0), scaleL(sh.filter(ImageFilter.GaussianBlur(14)), 150 / 255.0))
    can.alpha_composite(im, (30, 30))
    if out: can.save(T + out)
    return can


def press_word(text, size, col, out=None):
    """dark printed price text for the yellow tag (canvas like bigtext)"""
    f = font(size); d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    b = d0.textbbox((0, 0), text, font=f); w, h = b[2] - b[0] + 80, b[3] - b[1] + 80
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text(((40 - b[0]) * SS, (40 - b[1] + 3) * SS), text, font=font(size * SS), fill=(255, 255, 255, 140))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(SS)))
    mk = Image.new('L', im.size, 0); ImageDraw.Draw(mk).text(((40 - b[0]) * SS, (40 - b[1]) * SS), text, font=font(size * SS), fill=255)
    im.alpha_composite(masked(vgrad(im.width, im.height, [(0, lt(col, 0.25)), (1, col)]), mk))
    im = im.resize((w, h), Image.LANCZOS); can = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); can.alpha_composite(im, (30, 30))
    if out: can.save(T + out)
    return can


def mem_card(w, h, label, cut, col, out=None):
    """microSD / NM card with gradient body, gold contacts and embossed label"""
    W_, H_ = w * SS, h * SS; u = SS; m = Image.new('L', (W_, H_), 0)
    ImageDraw.Draw(m).polygon([(0, 0), ((w - cut) * u, 0), (W_ - 1, cut * u), (W_ - 1, H_ - 1), (0, H_ - 1)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(4 * u)).point(lambda v: 255 if v > 127 else 0)
    im = body(m, [(0, lt(col, 0.25)), (0.5, col), (1, dk(col, 0.3))], col, gloss=0.25, rim=0.7)
    n = 6 if w > 300 else 4
    for k in range(n):
        x0 = 20 + k * (w - 40) / n; cm = rrmask(W_, H_, 5 * u, [int(x0 * u), 18 * u, int((x0 + (w - 80) / (n + 2)) * u), 92 * u])
        im.alpha_composite(body(cm, gold_stops(), (230, 180, 60), gloss=0.5, rim=0.6))
    press_text(im, (W_ / 2, H_ * 0.62), label, int(h * 0.16) * u, WHITE)
    return finish(im, out=out)
