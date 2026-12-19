# gfx.py - shared PIL helpers for the Huawei P30 Pro textures (same caption style as scene 1: Hormozi 2.0,
# white Poppins Bold + one yellow keyword, blurred black shadow, max 2 balanced lines).
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = 'D:/Video Kerja/Xiaomi 17T Pro/04_Edit/'
T = R + 'tex/'
NOKIA_TEX = 'D:/Video Kerja/Nokia 9 Pure View/tes/tex/'
FONT = 'C:/Users/NAMA/AppData/Local/Microsoft/Windows/Fonts/Poppins-Bold.ttf'
W, H = 1080, 1920
YEL = (255, 196, 0)
RED = (226, 30, 38)


def font(sz):
    return ImageFont.truetype(FONT, sz)


def caption(parts, name, size=92, maxw=960):
    """parts: [(text, keyword_bool)] -> RGBA png, tight box + pad; words wrap to <= 2 lines"""
    f = font(size)
    words = []
    for txt, kw in parts:
        for w in txt.split():
            words.append((w, kw))
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    sp = tmp.textlength(' ', font=f)
    ww = [(w, kw, tmp.textlength(w, font=f)) for w, kw in words]
    full = sum(x[2] for x in ww) + sp * (len(ww) - 1)
    if full <= maxw or len(ww) == 1:
        lines = [ww]
    else:  # balanced 2-line split
        best = None
        for k in range(1, len(ww)):
            a = sum(x[2] for x in ww[:k]) + sp * (k - 1)
            b = sum(x[2] for x in ww[k:]) + sp * (len(ww) - k - 1)
            if best is None or max(a, b) < best[0]:
                best = (max(a, b), k)
        lines = [ww[:best[1]], ww[best[1]:]]
    assert len(lines) <= 2, name
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.02)
    pad = 40
    widths = [sum(x[2] for x in ln) + sp * (len(ln) - 1) for ln in lines]
    Wc = int(max(widths)) + 2 * pad
    Hc = lh * len(lines) + 2 * pad
    im = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    sh = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    d1, d2 = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for li, ln in enumerate(lines):
        x = (Wc - widths[li]) / 2
        y = pad + li * lh
        for w, kw, wl in ln:
            col = YEL if kw else (255, 255, 255)
            d2.text((x + 4, y + 7), w, font=f, fill=(0, 0, 0, 200), stroke_width=7, stroke_fill=(0, 0, 0, 200))
            d1.text((x, y), w, font=f, fill=col + (255,), stroke_width=2, stroke_fill=col + (255,))
            x += wl + sp
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    out = Image.alpha_composite(sh, im)
    out.save(T + name)
    return out.size


def ring(name, size=512, width=0.07, color=YEL, glow=10, inner_glow=True):
    """thin ring with soft glow, RGBA"""
    S = size * 2
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    r = np.hypot(xx - S / 2 + 0.5, yy - S / 2 + 0.5) / (S / 2)
    r0 = 1 - width - glow * 2.0 / S * 2
    a = np.clip(1 - np.abs(r - r0) / width * 2, 0, 1)
    a = np.clip(a * 1.6, 0, 1)
    img = np.zeros((S, S, 4), np.float32)
    img[..., :3] = color; img[..., 3] = a * 255
    im = Image.fromarray(img.astype(np.uint8), 'RGBA')
    g = im.filter(ImageFilter.GaussianBlur(glow * 2))
    out = Image.alpha_composite(g, im).resize((size, size), Image.LANCZOS)
    out.save(T + name)
    return out


def radial(name, size, color, alpha=1.0, power=2.0):
    """soft radial glow RGBA (color at centre fading to 0)"""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = np.clip(np.hypot(xx - size / 2 + 0.5, yy - size / 2 + 0.5) / (size / 2), 0, 1)
    a = (1 - r) ** power * alpha
    img = np.zeros((size, size, 4), np.float32)
    img[..., :3] = color; img[..., 3] = a * 255
    Image.fromarray(img.astype(np.uint8), 'RGBA').save(T + name)


def badge(name, size=300, fill=RED, border=(255, 255, 255), bw=0.08):
    """red disc with white border and drop shadow (number is drawn live in Fusion)"""
    S = size * 2; pad = int(S * 0.08)
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([pad, pad, S - pad, S - pad], fill=border + (255,))
    b = int((S - 2 * pad) * bw / 2)
    d.ellipse([pad + b, pad + b, S - pad - b, S - pad - b], fill=fill + (255,))
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([pad + 6, pad + 16, S - pad + 6, S - pad + 16], fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    out = Image.alpha_composite(sh, im).resize((size, size), Image.LANCZOS)
    out.save(T + name)
    return out


def rim(name, src, color=(140, 120, 255), grow=10, blur=14, strength=1.0, pad=150):
    """glowing outline of an RGBA cut-out (rim light behind a dark phone); canvas = src + pad px on every side"""
    im = Image.open(T + src).convert('RGBA')
    a = np.pad(np.array(im)[..., 3].astype(np.float32) / 255, pad)
    import cv2
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1))
    d = cv2.dilate(a, k)
    g = cv2.GaussianBlur(d, (0, 0), blur)
    edge = np.clip(g * 1.4, 0, 1) * strength
    img = np.zeros(a.shape + (4,), np.float32)
    img[..., :3] = color; img[..., 3] = edge * 255
    Image.fromarray(img.astype(np.uint8), 'RGBA').save(T + name)
