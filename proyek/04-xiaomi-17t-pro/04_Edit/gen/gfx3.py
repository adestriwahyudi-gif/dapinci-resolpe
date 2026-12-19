# gfx3.py - extra icons + objects for the Xiaomi 17T Pro short (same detailed style as gfx2: gradient body, sheen,
# inner highlight/shade, rim, soft shadow, optional glow; drawn at 2x).
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import gfx2 as G
from gfx2 import SS, WHITE, DARK, GREEN, REDC, INK, lt, dk, vgrad, rrmask, masked, paint, scaleL, inner, edge, body, finish, press_text, text_size
from gfx import font, T, YEL, RED

_glyph0 = G.glyph


def glyph(kind, s):
    """gfx2.glyph + extra kinds: down, up, chip, cam, usb, hour, pin, cart, fire, bag, spk, scale"""
    m = Image.new('L', (s, s), 0); d = ImageDraw.Draw(m); u = s / 100.0
    P = lambda pts: [(p[0] * u, p[1] * u) for p in pts]
    if kind == 'down': d.polygon(P([(38, 12), (62, 12), (62, 52), (82, 52), (50, 90), (18, 52), (38, 52)]), fill=255)
    elif kind == 'up': d.polygon(P([(38, 88), (62, 88), (62, 48), (82, 48), (50, 10), (18, 48), (38, 48)]), fill=255)
    elif kind == 'chip':
        d.rounded_rectangle([26 * u, 26 * u, 74 * u, 74 * u], 7 * u, fill=255); d.rectangle([38 * u, 38 * u, 62 * u, 62 * u], fill=0)
        for k in range(3):
            o = 34 + k * 16
            for a, b in (((o, 12), (o, 26)), ((o, 74), (o, 88)), ((12, o), (26, o)), ((74, o), (88, o))):
                d.line(P([a, b]), fill=255, width=int(6 * u))
    elif kind == 'cam':
        d.rounded_rectangle([10 * u, 28 * u, 90 * u, 82 * u], 12 * u, fill=255); d.rectangle([34 * u, 18 * u, 62 * u, 32 * u], fill=255)
        d.ellipse([32 * u, 36 * u, 68 * u, 72 * u], fill=0); d.ellipse([40 * u, 44 * u, 60 * u, 64 * u], fill=255)
    elif kind == 'usb':
        d.rounded_rectangle([14 * u, 32 * u, 86 * u, 68 * u], 18 * u, fill=255); d.rounded_rectangle([24 * u, 42 * u, 76 * u, 58 * u], 8 * u, fill=0)
        d.rounded_rectangle([32 * u, 47 * u, 68 * u, 53 * u], 3 * u, fill=255)
    elif kind == 'hour':
        d.rectangle([22 * u, 10 * u, 78 * u, 18 * u], fill=255); d.rectangle([22 * u, 82 * u, 78 * u, 90 * u], fill=255)
        d.polygon(P([(28, 18), (72, 18), (54, 50), (72, 82), (28, 82), (46, 50)]), fill=255)
        d.polygon(P([(36, 24), (64, 24), (50, 44)]), fill=0); d.polygon(P([(50, 58), (60, 76), (40, 76)]), fill=0)
        d.polygon(P([(42, 76), (58, 76), (50, 66)]), fill=255)
    elif kind == 'pin':
        d.ellipse([22 * u, 8 * u, 78 * u, 64 * u], fill=255); d.polygon(P([(26, 46), (74, 46), (50, 94)]), fill=255)
        d.ellipse([38 * u, 24 * u, 62 * u, 48 * u], fill=0)
    elif kind == 'cart':
        d.line(P([(8, 20), (22, 20), (32, 66), (78, 66)]), fill=255, width=int(8 * u), joint='curve')
        d.polygon(P([(26, 30), (90, 30), (82, 56), (31, 56)]), fill=255)
        d.ellipse([30 * u, 72 * u, 44 * u, 86 * u], fill=255); d.ellipse([66 * u, 72 * u, 80 * u, 86 * u], fill=255)
    elif kind == 'fire':
        d.polygon(P([(50, 6), (70, 34), (76, 58), (68, 82), (50, 92), (32, 82), (24, 60), (32, 40), (40, 52), (42, 30)]), fill=255)
        d.polygon(P([(50, 50), (60, 66), (58, 82), (50, 86), (42, 82), (40, 68)]), fill=0)
    elif kind == 'bag':
        d.rounded_rectangle([18 * u, 34 * u, 82 * u, 90 * u], 8 * u, fill=255)
        d.arc([34 * u, 12 * u, 66 * u, 50 * u], 180, 360, fill=255, width=int(7 * u))
    elif kind == 'spk':
        d.polygon(P([(14, 38), (32, 38), (54, 18), (54, 82), (32, 62), (14, 62)]), fill=255)
        for r_ in (16, 30): d.arc([(54 - r_) * u, (50 - r_) * u, (54 + r_) * u, (50 + r_) * u], 300, 60, fill=255, width=int(7 * u))
    elif kind == 'scale':
        d.rounded_rectangle([10 * u, 56 * u, 90 * u, 86 * u], 8 * u, fill=255); d.rectangle([30 * u, 64 * u, 70 * u, 78 * u], fill=0)
        d.rounded_rectangle([20 * u, 44 * u, 80 * u, 52 * u], 3 * u, fill=255)
    else:
        return _glyph0(kind, s)
    return m


G.glyph = glyph          # icon_disc / pill use the extended set


def icon(kind, dia=220, disc=YEL, ink=DARK, glow=None, out=None):
    """standalone glossy icon disc (canvas dia + pad 40)"""
    S = int(dia * SS); im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    im = G.icon_disc(im, S / 2, S / 2, S, kind, disc, ink)
    return finish(im, glow=glow, out=out)


def pill(text, size=64, fg=DARK, base=WHITE, icon=None, disc=None, ink=None, padx=50, h=None, glow=None, out=None):
    if glow is None and base not in (WHITE,): glow = base
    return G.pill(text, size, fg, base, icon=icon, icon_disc_col=disc, icon_ink=ink, padx=padx, h=h, glow=glow, out=out)


def pill_flag(text, size, fg, base, out=None):
    """pill with a round German flag (black / red / gold) on the left"""
    tw, f = text_size(text, size * SS); h = int(size * 2.0) * SS; padx = 50 * SS; lead = int(h * 0.96); w = int(lead + tw + padx)
    m = rrmask(w, h, h // 2)
    im = body(m, [(0, (255, 255, 255)), (0.5, (250, 251, 253)), (1, (220, 225, 235))], base, gloss=0.30, rim=0.35)
    dia = int(h * 0.70); x0, y0 = int(h / 2 - dia / 2), int(h / 2 - dia / 2)
    cm = Image.new('L', im.size, 0); ImageDraw.Draw(cm).ellipse([x0, y0, x0 + dia, y0 + dia], fill=255)
    fl = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
    for k, col in enumerate([(20, 20, 22), (221, 0, 0), (255, 206, 0)]):
        d.rectangle([x0, y0 + k * dia / 3, x0 + dia, y0 + (k + 1) * dia / 3], fill=col + (255,))
    im.alpha_composite(masked(fl, cm))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).ellipse([x0 + dia * 0.14, y0 + dia * 0.06, x0 + dia * 0.86, y0 + dia * 0.46], fill=255)
    im = paint(im, WHITE, scaleL(ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(dia * 0.04)), cm), 0.35))
    im = paint(im, (90, 90, 100), scaleL(edge(cm, SS), 0.9))
    press_text(im, (lead + tw / 2, h / 2 + 3 * SS), text, size * SS, fg)
    return finish(im, out=out)


def soc_chip(top, big, out=None, mystery=False):
    """SoC package 480x480 (+pad 40 -> 560): gold pins, green substrate, brushed metal lid with engraved text, edge glow"""
    w = 480 * SS; u = SS; im = Image.new('RGBA', (w, w), (0, 0, 0, 0))
    sub = rrmask(w, w, 30 * u, [28 * u, 28 * u, w - 28 * u, w - 28 * u])
    im.alpha_composite(body(sub, [(0, (40, 90, 70)), (1, (12, 40, 30))], (24, 64, 48), gloss=0.15, rim=0.7))
    d = ImageDraw.Draw(im)
    for k in range(14):                                                                              # gold pins
        o = (64 + k * 25) * u
        for box in ([o - 5 * u, 4 * u, o + 5 * u, 30 * u], [o - 5 * u, w - 30 * u, o + 5 * u, w - 4 * u],
                    [4 * u, o - 5 * u, 30 * u, o + 5 * u], [w - 30 * u, o - 5 * u, w - 4 * u, o + 5 * u]):
            pm = rrmask(w, w, 3 * u, [int(v) for v in box]); im.alpha_composite(body(pm, G.gold_stops(), (230, 180, 60), gloss=0.6, rim=0.5))
    for k in range(40):                                                                              # substrate traces
        rng = np.random.default_rng(k); x = rng.integers(40, 440) * u; y = rng.integers(40, 440) * u
        d.line([(x, y), (x + rng.integers(-30, 30) * u, y)], fill=(90, 170, 120, 90), width=2 * u)
    lid = rrmask(w, w, 22 * u, [74 * u, 74 * u, w - 74 * u, w - 74 * u])
    xs = np.linspace(0, 1, w)[None, :]; ys = np.linspace(0, 1, w)[:, None]
    rng = np.random.default_rng(3); brush = np.repeat(rng.normal(0, 1, (1, w)), w, 0) * 6
    base = 70 + 40 * (1 - ys) + 20 * np.exp(-((xs - ys) / 0.25) ** 2) + brush
    arr = np.dstack([base * 0.92, base * 0.94, base * 1.05, np.full((w, w), 255.0)]).clip(0, 255).astype(np.uint8)
    lim = masked(Image.fromarray(arr, 'RGBA'), lid)
    im.alpha_composite(lim); im = paint(im, WHITE, inner(lid, (0, 4 * u), 3 * u, 170)); im = paint(im, (0, 0, 0), inner(lid, (0, -6 * u), 6 * u, 120))
    im = paint(im, (180, 140, 255), scaleL(edge(lid, 2 * u), 0.8))
    if mystery:
        g = glyph('chip', 200 * u); gm = Image.new('L', (w, w), 0); gm.paste(g, (140 * u, 140 * u))
        im = paint(im, (200, 170, 255), scaleL(gm, 0.55))
    else:
        press_text(im, (w / 2, 196 * u), top, 40 * u, (225, 228, 240))
        press_text(im, (w / 2, 268 * u), big, 92 * u, (255, 255, 255))
        ImageDraw.Draw(im).line([(150 * u, 228 * u), (330 * u, 228 * u)], fill=(190, 160, 255, 200), width=3 * u)
    return finish(im, glow=(150, 100, 255), glow_a=150, out=out)


def rays(size=1024, col=(190, 150, 255), n=18, out=None):
    """soft light rays from the centre (RGBA)"""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32); c = size / 2
    a = np.arctan2(yy - c, xx - c); r = np.hypot(xx - c, yy - c) / c
    beams = np.clip(np.cos(a * n) * 0.5 + 0.5, 0, 1) ** 6 + 0.5 * np.clip(np.cos(a * n * 0.5 + 1.3) * 0.5 + 0.5, 0, 1) ** 10
    al = beams * np.clip(1 - r, 0, 1) ** 1.6 + 0.6 * np.clip(1 - r, 0, 1) ** 5
    arr = np.dstack([np.full_like(al, col[0]), np.full_like(al, col[1]), np.full_like(al, col[2]), np.clip(al, 0, 1) * 255]).astype(np.uint8)
    im = Image.fromarray(arr, 'RGBA')
    if out: im.save(T + out)
    return im


def priced_tag(price, label, foot, paper, ink, out=None, size=92):
    """gfx2 hang tag with the price printed in the middle (980x380 canvas, text area x 276-920)"""
    tg = G.hangtag(paper, ink, label, foot)
    big = Image.new('RGBA', (tg.width * SS, tg.height * SS), (0, 0, 0, 0))
    press_text(big, (598 * SS, 196 * SS), price, size * SS, ink)
    tg = Image.alpha_composite(tg, big.resize(tg.size, Image.LANCZOS))
    if out: tg.save(T + out)
    return tg


def card(w, h, base=(24, 26, 38), alpha=230, rim_col=(255, 255, 255), r=40):
    """dark glass card (2x canvas, no pad): gradient, top sheen, thin light rim"""
    m = rrmask(w * SS, h * SS, r * SS)
    im = masked(vgrad(w * SS, h * SS, [(0, lt(base, 0.12)), (1, dk(base, 0.25))]), scaleL(m, alpha / 255.0))
    im = paint(im, WHITE, inner(m, (0, 3 * SS), 2 * SS, 90)); im = paint(im, rim_col, scaleL(edge(m, SS), 0.35))
    return im, m
