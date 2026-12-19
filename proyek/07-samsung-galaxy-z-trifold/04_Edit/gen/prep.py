# prep.py - every 2D texture for Video 3 "Samsung Galaxy Z TriFold" in the "Lipatan Premium" style (deep navy stage,
# silver hairlines, frosted glass cards, Cinzel + Segoe UI Light, one champagne accent, coral only for the weaknesses).
# python prep.py [section ...]  sections: base caps s01 ... s16 (none = all). Phone textures: prep_hp.py.
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *

NAVY = (11, 20, 36); SILVER = (200, 208, 218); WHITE = (238, 241, 245); GOLD = (214, 183, 126); CORAL = (226, 102, 90)
GREY = (150, 158, 172)


def A(c, a=255): return tuple(c) + (a,)


def canvas(w, h): return Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))


def lab(s, size=38, color=SILVER, font='segoe_sl', tracking=6, upper=True):
    s = s.upper() if upper else s
    f = F(font, size); w = int(text_size(s, f, tracking)) + 10; asc, desc = f.getmetrics()
    im = canvas(w, asc + desc + 8); draw_text(ImageDraw.Draw(im), (5, 4), s, f, A(color), tracking)
    return im


def ttl(s, size=96, color=WHITE, hi=GOLD, font='cinzel', tracking=4, maxw=960):
    """title line(s); text between *...* in champagne (may start inside a word: $*2.899*); '|' = new line; shrinks to maxw"""
    def segs(line):
        out = []; hl = False
        for i, part in enumerate(line.split('*')):
            if part: out.append((part, hi if hl else color))
            hl = not hl
        return out
    lines = [segs(L) for L in s.split('|')]
    while True:
        f = F(font, size)
        ws = [sum(text_size(t, f, tracking) for t, _ in L) for L in lines]
        if max(ws) <= maxw or size < 30: break
        size = int(size * 0.94)
    asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.05)
    im = canvas(max(ws) + 12, lh * len(lines) + 10); d = ImageDraw.Draw(im)
    for i, L in enumerate(lines):
        x = 6 + (max(ws) - ws[i]) / 2
        for t, col in L:
            draw_text(d, (x, 4 + i * lh), t, f, A(col), tracking); x += text_size(t, f, tracking) + (tracking if t else 0)
    return im


def glass(w, h, r=36, border=SILVER, ba=110, tint=(40, 58, 88), a0=150, a1=185, accent=None):
    """frosted glass card: vertical gradient, hairline border, top highlight, soft shadow (padding 40)"""
    P_ = 40; im = canvas(w + 2 * P_, h + 2 * P_)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([P_, P_, P_ + w - 1, P_ + h - 1], r, fill=255)
    im.alpha_composite(shadow(m, 26, (0, 16), 0.5))
    g = arr2img(lin(w, h, [(0, tint + (a0,)), (1, tuple(int(v * 0.4) for v in tint) + (a1,))], ang=90)); g.putalpha(ImageChops.multiply(g.getchannel('A'), rrmask(w, h, r)))
    im.alpha_composite(g, (P_, P_)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([P_, P_, P_ + w - 1, P_ + h - 1], r, outline=A(border, ba), width=2)
    d.line([(P_ + r, P_ + 2), (P_ + w - r, P_ + 2)], fill=A(WHITE, 90), width=2)
    if accent: d.line([(P_ + r, P_ + h - 3), (P_ + w - r, P_ + h - 3)], fill=A(accent, 220), width=3)
    return im


def card(title, value, sub=None, w=None, vcol=WHITE, accent=GOLD, vsize=110, vfont='segoe_l'):
    """glass card: small label on top, big value, optional sub line"""
    L = lab(title, 34, GREY); V = ttl(value, vsize, vcol, GOLD, font=vfont, tracking=2, maxw=900)
    S = lab(sub, 30, SILVER, tracking=4) if sub else None
    ww = max(w or 0, max(L.size[0], V.size[0], S.size[0] if S else 0) + 70)
    hh = 40 + L.size[1] + 6 + V.size[1] + (S.size[1] + 8 if S else 0) + 34
    im = glass(ww, hh, accent=accent); x0 = 40
    y = 40 + 34; im.alpha_composite(L, (x0 + (ww - L.size[0]) // 2, y)); y += L.size[1] + 6
    im.alpha_composite(V, (x0 + (ww - V.size[0]) // 2, y)); y += V.size[1] + 4
    if S: im.alpha_composite(S, (x0 + (ww - S.size[0]) // 2, y))
    return im


def chip(text, color=WHITE, border=SILVER, size=36, icon=None, fillc=(20, 30, 50), fa=210, tracking=5):
    t = lab(text, size, color, 'segoe_sb', tracking)
    iw = icon.size[0] + 16 if icon else 0
    w, h = t.size[0] + 56 + iw, t.size[1] + 26
    im = canvas(w + 8, h + 8); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w + 3, h + 3], h // 2, fill=A(fillc, fa), outline=A(border, 200), width=2)
    if icon: im.alpha_composite(icon, (4 + 28, 4 + (h - icon.size[1]) // 2))
    im.alpha_composite(t, (4 + 28 + iw, 4 + 13))
    return im


def icon(kind, sz=90, col=WHITE, w=None):
    S = 4; s = sz * S; im = canvas(s, s); d = ImageDraw.Draw(im); w = (w or max(4, sz // 18)) * S; c = A(col)
    if kind == 'pin':
        d.ellipse([s * .25, s * .08, s * .75, s * .58], outline=c, width=w); d.line([(s * .3, s * .46), (s * .5, s * .92), (s * .7, s * .46)], fill=c, width=w, joint='curve')
        d.ellipse([s * .42, s * .25, s * .58, s * .41], fill=c)
    elif kind == 'bolt':
        d.polygon([(s * .58, s * .04), (s * .2, s * .56), (s * .47, s * .56), (s * .4, s * .96), (s * .8, s * .42), (s * .53, s * .42)], fill=c)
    elif kind == 'cross':
        d.line([(s * .15, s * .15), (s * .85, s * .85)], fill=c, width=int(w * 1.5)); d.line([(s * .85, s * .15), (s * .15, s * .85)], fill=c, width=int(w * 1.5))
    elif kind == 'check':
        d.line([(s * .15, s * .52), (s * .4, s * .76), (s * .86, s * .24)], fill=c, width=int(w * 1.5), joint='curve')
    elif kind == 'warn':
        d.polygon([(s * .5, s * .08), (s * .94, s * .88), (s * .06, s * .88)], outline=c, width=w); d.line([(s * .5, s * .36), (s * .5, s * .62)], fill=c, width=w)
        d.ellipse([s * .46, s * .7, s * .54, s * .78], fill=c)
    elif kind == 'stylus':
        d.polygon([(s * .2, s * .86), (s * .26, s * .64), (s * .74, s * .16), (s * .86, s * .28), (s * .38, s * .76)], outline=c, width=w)
        d.line([(s * .2, s * .86), (s * .32, s * .72)], fill=c, width=w)
    elif kind == 'drop':
        d.polygon([(s * .5, s * .06), (s * .22, s * .56), (s * .78, s * .56)], outline=c, width=w); d.arc([s * .2, s * .34, s * .8, s * .94], -20, 200, fill=c, width=w)
    elif kind == 'cal':
        d.rounded_rectangle([s * .1, s * .18, s * .9, s * .9], s * .08, outline=c, width=w); d.line([(s * .1, s * .38), (s * .9, s * .38)], fill=c, width=w)
        for x in (.32, .68): d.line([(s * x, s * .08), (s * x, s * .26)], fill=c, width=w)
    elif kind == 'chipi':
        d.rounded_rectangle([s * .22, s * .22, s * .78, s * .78], s * .08, outline=c, width=w)
        for k in range(4):
            v = s * (.3 + k * .133)
            for a, b in (((v, s * .06), (v, s * .22)), ((v, s * .78), (v, s * .94)), ((s * .06, v), (s * .22, v)), ((s * .78, v), (s * .94, v))): d.line([a, b], fill=c, width=max(2, w // 2))
    elif kind == 'mem':
        d.rounded_rectangle([s * .08, s * .3, s * .92, s * .7], s * .06, outline=c, width=w)
        for k in range(5): d.rectangle([s * (.16 + k * .15), s * .4, s * (.24 + k * .15), s * .6], fill=c)
    elif kind == 'sd':
        d.polygon([(s * .25, s * .08), (s * .75, s * .08), (s * .8, s * .14), (s * .8, s * .92), (s * .2, s * .92), (s * .2, s * .22)], outline=c, width=w)
        for k in range(4): d.line([(s * (.34 + k * .1), s * .14), (s * (.34 + k * .1), s * .3)], fill=c, width=max(2, w // 2))
    elif kind == 'wifi':
        for k, r in enumerate((.42, .3, .18)): d.arc([s * (.5 - r), s * (.62 - r), s * (.5 + r), s * (.62 + r)], 220, 320, fill=c, width=w)
        d.ellipse([s * .45, s * .6, s * .55, s * .7], fill=c)
    return im.resize((sz, sz), Image.LANCZOS)


def phone_outline(w=150, h=300, col=SILVER, lw=4, num=None):
    im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([lw, lw, w - lw - 1, h - lw - 1], int(w * 0.16), outline=A(col), width=lw)
    d.ellipse([w / 2 - 6, 22, w / 2 + 6, 34], fill=A(col))
    if num is not None:
        t = ttl(str(num), int(h * 0.36), col, col, font='segoe_l'); im.alpha_composite(t, ((w - t.size[0]) // 2, (h - t.size[1]) // 2))
    return im


def hairline(w, col=SILVER, a=200, th=3, glow_=True):
    im = canvas(w, 24); d = ImageDraw.Draw(im); d.line([(0, 12), (w, 12)], fill=A(col, a), width=th)
    return glow(im, 4, 1.0) if glow_ else im


# ======================================================================================= base
HUD = {1: 'PEMBUKA', 2: 'LAYAR', 3: 'BODI', 4: 'MULTITASKING', 5: 'ENGSEL', 6: 'BOBOT', 7: 'PERFORMA', 8: 'KAMERA',
       9: 'BATERAI', 10: 'KETAHANAN', 11: 'KEKURANGAN', 12: 'KEKURANGAN', 13: 'HARGA', 14: 'NAMA', 15: 'STATUS', 16: 'PILIHAN'}


def base():
    W_, H_ = 1080, 1920
    a = lin(W_, H_, [(0, (16, 28, 52)), (0.45, (9, 16, 30)), (1, (2, 3, 6))], ang=90)
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    spot = np.clip(1 - np.hypot((xx - 540) / 620, (yy - 640) / 760), 0, 1) ** 2.0
    a[..., 0] += spot * 26; a[..., 1] += spot * 32; a[..., 2] += spot * 44
    rng = np.random.default_rng(1); a[..., :3] += rng.normal(0, 1.2, (H_, W_, 1))
    arr2img(a).save(T + 'bg.png')
    # soft light cone from the top (Screen)
    c = np.zeros((H_, W_, 4), np.float32); c[..., :3] = (150, 170, 205)
    cone = np.clip(1 - np.abs(xx - 540) / (120 + yy * 0.32), 0, 1) ** 1.6 * np.clip(1 - yy / 1500.0, 0, 1)
    c[..., 3] = cone * 70; arr2img(c).filter(ImageFilter.GaussianBlur(18)).save(T + 'cone.png')
    # silver light streak (diagonal glint) used by the sweep transition
    s = np.zeros((H_, W_, 4), np.float32); s[..., :3] = 255
    t = (xx * 0.85 + yy * 0.5) / (W_ * 0.85 + H_ * 0.5)
    s[..., 3] = (np.exp(-((t - 0.5) / 0.006) ** 2) * 255 + np.exp(-((t - 0.5) / 0.05) ** 2) * 70)
    arr2img(s).save(T + 'streak.png')
    # floating dust particle
    im = canvas(40, 40); ImageDraw.Draw(im).ellipse([12, 12, 28, 28], fill=A((220, 228, 240), 200)); glow(im, 5, 1.4).save(T + 'dust.png')
    # HUD: centred "02 . LAYAR" with hairlines
    for n, label in HUD.items():
        im = canvas(W_, 200); d = ImageDraw.Draw(im)
        col = CORAL if n in (11, 12) else GOLD
        L = lab('%02d' % n, 32, col, 'segoe_sb', 4); M = lab(label, 32, SILVER, 'segoe_sl', 8)
        tw = L.size[0] + 24 + M.size[0]; x0 = (W_ - tw) // 2
        im.alpha_composite(L, (x0, 92)); d.ellipse([x0 + L.size[0] + 8, 110, x0 + L.size[0] + 16, 118], fill=A(SILVER, 160))
        im.alpha_composite(M, (x0 + L.size[0] + 24, 92))
        d.line([(80, 114), (x0 - 30, 114)], fill=A(SILVER, 70), width=2); d.line([(x0 + tw + 30, 114), (1000, 114)], fill=A(SILVER, 70), width=2)
        im.save(T + 'hud_%02d.png' % n)
    hairline(1000).save(T + 'line_s.png'); hairline(1000, GOLD).save(T + 'line_g.png'); hairline(1000, CORAL).save(T + 'line_c.png')
    for nm, col in (('ring_s.png', SILVER), ('ring_g.png', GOLD)):
        im = canvas(600, 600); ImageDraw.Draw(im).ellipse([10, 10, 590, 590], outline=A(col), width=6); glow(im, 6, 1.0).save(T + nm)
    im = canvas(26, 26); ImageDraw.Draw(im).ellipse([3, 3, 23, 23], fill=A(GOLD)); glow(im, 4, 1.2).save(T + 'dot_g.png')
    im = canvas(26, 26); ImageDraw.Draw(im).ellipse([3, 3, 23, 23], fill=A(WHITE)); glow(im, 4, 1.2).save(T + 'dot_w.png')


# ======================================================================================= captions
CAPS = {1: [('di Amerika', '*LUDES* DALAM|HITUNGAN MENIT')],
        2: [('layar luar', '*6,5* INCI'), ('dibuka dua kali', 'LAYAR *10* INCI')],
        3: [('lebih tipis dari', '*IPHONE AIR*')],
        4: [('rasanya kayak pegang', '*TIGA HP* SEKALIGUS')],
        5: [('salah urutan', 'HP *GETAR*|+ PERINGATAN')],
        6: [('beratnya', '*309* GRAM'), ('lebih ringan dari', 'TABLET *IPAD AIR*')],
        7: [('otaknya', '*SNAPDRAGON*|8 ELITE')],
        8: [('kamera utama', '*200MP*')],
        9: [('dibagi jadi', '*TIGA SEL*'), ('cas', '*45 WATT* + NIRKABEL')],
        10: [('dites nonstop', '*8 HARI*'), ('mulai kendor di', 'LIPATAN *KE-144 RIBU*')],
        11: [('kekurangan', 'PASIR *MASUK ENGSEL*'), ('ditekuk terbalik', 'LAYAR *SOBEK*')],
        12: [('tahan air cuma', '*IP48*'), ('ditaruh di meja', 'KAMERA *GOYANG*')],
        13: [('harganya', '*$2.899*'), ('setara sekitar', '*RP48,6 JUTA*')],
        15: [('salah satunya karena', 'ATURAN *TKDN*')],
        16: [('kamu pilih', '*INI* ATAU|*MOTOR BARU?*')]}


def caps():
    for n, lst in CAPS.items():
        weak = n in (11, 12)
        for j, (small, big) in enumerate(lst, 1):
            s = lab(small, 36, (178, 188, 204), 'segoe_sl', 7)
            b = ttl(big, 86, WHITE, CORAL if weak else GOLD, font='cinzel', tracking=3, maxw=880)
            w = max(s.size[0], b.size[0]) + 90; h = s.size[1] + 10 + b.size[1] + 52
            im = glass(w, h, r=30, a0=120, a1=170, accent=CORAL if weak else GOLD)
            im.alpha_composite(s, (40 + (w - s.size[0]) // 2, 40 + 22)); im.alpha_composite(b, (40 + (w - b.size[0]) // 2, 40 + 22 + s.size[1] + 10))
            im.save(T + 'a%02d_cap%d.png' % (n, j))


# ======================================================================================= scenes
def s01():
    chip('AMERIKA SERIKAT', WHITE, icon=icon('pin', 40, GOLD)).save(T + 's01_usa.png')
    card('harga', '≈ Rp*50* JUTA', 'hampir', vsize=96).save(T + 's01_harga.png')
    # stock bar (track + gold fill), label
    im = canvas(760, 40); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 10, 759, 30], 10, fill=A((40, 52, 74)), outline=A(SILVER, 90), width=2); im.save(T + 's01_bar_bg.png')
    im = canvas(760, 40); a = lin(760, 20, [(0, GOLD), (1, (240, 214, 160))], ang=0); g = arr2img(a); g.putalpha(rrmask(760, 20, 10)); im.alpha_composite(g, (0, 10)); im.save(T + 's01_bar_fill.png')
    lab('stok', 32, GREY).save(T + 's01_stok.png')
    # elegant "LUDES" seal: double ring + Cinzel word
    im = canvas(520, 520); d = ImageDraw.Draw(im)
    d.ellipse([10, 10, 510, 510], outline=A(GOLD), width=6); d.ellipse([34, 34, 486, 486], outline=A(GOLD, 160), width=2)
    t = ttl('LUDES', 120, GOLD, GOLD); im.alpha_composite(t, ((520 - t.size[0]) // 2, 170))
    u = lab('terjual habis', 30, SILVER); im.alpha_composite(u, ((520 - u.size[0]) // 2, 330))
    glow(im, 8, 0.9).rotate(-10, resample=Image.BICUBIC).save(T + 's01_ludes.png')


def s02():
    for nm, t in (('s02_65', '6,5"'), ('s02_10', '10"')):
        v = ttl(t, 150 if nm == 's02_10' else 120, WHITE, GOLD, font='segoe_l', tracking=0)
        v.save(T + nm + '.png')
    lab('layar luar', 30, GREY).save(T + 's02_luar.png'); lab('layar dalam', 30, GREY).save(T + 's02_dalam.png')
    # tablet ghost outline + word
    im = canvas(720, 540); d = ImageDraw.Draw(im); d.rounded_rectangle([4, 4, 715, 535], 40, outline=A(SILVER, 150), width=3)
    d.rounded_rectangle([30, 30, 689, 509], 24, outline=A(SILVER, 60), width=2); im.save(T + 's02_tablet.png')
    ttl('TABLET', 80, SILVER, GOLD, tracking=10).save(T + 's02_tabletw.png')
    chip('BUKA 1', WHITE, GOLD, 30).save(T + 's02_b1.png'); chip('BUKA 2', WHITE, GOLD, 30).save(T + 's02_b2.png')


def s03():
    ttl('3,9 MM', 120, WHITE, GOLD, font='segoe_l', tracking=2).save(T + 's03_39.png')
    lab('saat terbuka', 30, GREY).save(T + 's03_buka.png')
    # comparison bars (length ~ thickness): 3,9 vs 5,6 mm, scale 120 px/mm
    for nm, mm, col, name in (('s03_bar_tf', 3.9, GOLD, 'HP INI'), ('s03_bar_air', 5.64, SILVER, 'IPHONE AIR')):
        L = int(mm * 120); im = canvas(900, 130); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 70, L, 100], 15, fill=A(col))
        im.alpha_composite(lab(name, 30, col, 'segoe_sb', 5), (0, 10))
        v = lab(('%.1f MM' % mm).replace('.', ','), 30, WHITE, 'segoe_sl', 4); im.alpha_composite(v, (min(L + 20, 900 - v.size[0]), 66))
        im.save(T + nm + '.png')
    # dimension ticks (gap set in gaya from the render)
    im = canvas(40, 200); d = ImageDraw.Draw(im); d.line([(20, 0), (20, 200)], fill=A(WHITE), width=3); im.save(T + 's03_tick.png')


def s04():
    for k in range(3): phone_outline(150, 300, GOLD if k == 1 else SILVER, 4, k + 1).save(T + 's04_ph%d.png' % k)
    for k, (t, ic) in enumerate((('PETA', None), ('VIDEO', None), ('CHAT', None))):
        chip(t, WHITE, SILVER, 30).save(T + 's04_app%d.png' % k)


def s05():
    # vibration arcs
    im = canvas(220, 300); d = ImageDraw.Draw(im)
    for k, r in enumerate((60, 100, 140)): d.arc([110 - r, 150 - r, 110 + r, 150 + r], -40, 40, fill=A(CORAL, 230 - k * 60), width=6)
    glow(im, 4, 1.0).save(T + 's05_vib_r.png'); glow(im, 4, 1.0).transpose(Image.FLIP_LEFT_RIGHT).save(T + 's05_vib_l.png')
    for k, col in ((1, GOLD), (2, GOLD)):
        im = canvas(130, 130); d = ImageDraw.Draw(im); d.ellipse([4, 4, 125, 125], fill=A((20, 30, 50), 220), outline=A(col), width=4)
        t = ttl(str(k), 70, col, col, font='segoe_l'); im.alpha_composite(t, ((130 - t.size[0]) // 2, (130 - t.size[1]) // 2 - 4)); im.save(T + 's05_n%d.png' % k)
    im = canvas(130, 130); d = ImageDraw.Draw(im); d.ellipse([4, 4, 125, 125], fill=A((40, 20, 22), 230), outline=A(CORAL), width=4)
    im.alpha_composite(icon('cross', 60, CORAL), (35, 35)); im.save(T + 's05_x.png')
    chip('URUTAN BENAR', WHITE, GOLD, 30, icon=icon('check', 34, GOLD)).save(T + 's05_benar.png')


def s06():
    # balance: stand, beam (rotates), two pans hanging (kept level in Fusion)
    im = canvas(60, 520); d = ImageDraw.Draw(im); d.rectangle([26, 0, 34, 470], fill=A(SILVER)); d.rounded_rectangle([0, 470, 59, 500], 10, fill=A(SILVER))
    im.save(T + 's06_stand.png')
    im = canvas(860, 30); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 9, 859, 21], 6, fill=A(SILVER)); d.ellipse([415, 0, 445, 30], fill=A(GOLD)); glow(im, 3, 1.0).save(T + 's06_beam.png')
    im = canvas(300, 240); d = ImageDraw.Draw(im)
    d.line([(150, 0), (30, 200)], fill=A(SILVER, 200), width=3); d.line([(150, 0), (270, 200)], fill=A(SILVER, 200), width=3)
    d.chord([10, 150, 290, 240], 0, 180, fill=A((60, 74, 100)), outline=A(SILVER), width=3); im.save(T + 's06_pan.png')
    im = canvas(260, 200); d = ImageDraw.Draw(im); d.rounded_rectangle([4, 4, 255, 195], 22, fill=A((32, 40, 56)), outline=A(SILVER, 200), width=3)
    d.rounded_rectangle([20, 20, 239, 179], 12, fill=A((14, 20, 32))); im.save(T + 's06_tablet.png')
    lab('tablet (ipad air)', 26, GREY).save(T + 's06_tlab.png'); lab('hp ini', 26, GREY).save(T + 's06_hlab.png')
    ttl('± 460 G', 54, SILVER, GOLD, font='segoe_l', tracking=1).save(T + 's06_460.png')
    chip('± 150 G LEBIH RINGAN', WHITE, GOLD, 32).save(T + 's06_ringan.png')


def s07():
    S = 2; w = 560; im = canvas(w * S, w * S); d = ImageDraw.Draw(im)
    for k in range(14):
        for side in range(4):
            p = 70 + k * 30
            box = {0: [p, 8, p + 12, 46], 1: [p, w - 46, p + 12, w - 8], 2: [8, p, 46, p + 12], 3: [w - 46, p, w - 8, p + 12]}[side]
            d.rectangle([v * S for v in box], fill=A((170, 160, 130)))
    d.rounded_rectangle([40 * S, 40 * S, (w - 40) * S, (w - 40) * S], 30 * S, fill=A((24, 28, 36)), outline=A(GOLD), width=4 * S)
    d.rounded_rectangle([80 * S, 80 * S, (w - 80) * S, (w - 80) * S], 20 * S, fill=A((14, 16, 22)))
    im = im.resize((w, w), Image.LANCZOS)
    L = lab('SNAPDRAGON', 40, SILVER, 'segoe_sb', 6); im.alpha_composite(L, ((w - L.size[0]) // 2, 190))
    t = ttl('8 ELITE', 84, WHITE, GOLD, font='segoe_l'); im.alpha_composite(t, ((w - t.size[0]) // 2, 250))
    im.save(T + 's07_chip.png')
    card('chip', 'SNAPDRAGON', '8 ELITE', w=300, vsize=44, vfont='segoe_sl').save(T + 's07_c1.png')
    card('ram', '*16* GB', None, w=300, vsize=96).save(T + 's07_c2.png')
    card('memori', '*1* TB', 'sampai', w=300, vsize=96).save(T + 's07_c3.png')
    for k, ic in enumerate(('chipi', 'mem', 'sd')): icon(ic, 70, GOLD).save(T + 's07_i%d.png' % k)


def s08():
    for nm, big, sub, col in (('s08_l1', '200MP', 'UTAMA', GOLD), ('s08_l2', '12MP', 'SUDUT LEBAR', SILVER), ('s08_l3', '10MP', 'ZOOM 3X', SILVER)):
        V = ttl(big, 64, col if col == GOLD else WHITE, GOLD, font='segoe_l'); S_ = lab(sub, 26, SILVER, 'segoe_sb', 5)
        w = max(V.size[0], S_.size[0]) + 50; h = V.size[1] + S_.size[1] + 36
        im = glass(w, h, r=24, accent=col); im.alpha_composite(V, (40 + 25, 40 + 12)); im.alpha_composite(S_, (40 + 27, 40 + 16 + V.size[1])); im.save(T + nm + '.png')


def s09():
    chip('TIGA SEL', WHITE, GOLD, 32).save(T + 's09_sel.png')
    im = canvas(220, 220); d = ImageDraw.Draw(im); d.ellipse([4, 4, 215, 215], fill=A((20, 30, 50), 220), outline=A(GOLD), width=4)
    im.alpha_composite(icon('bolt', 120, GOLD), (50, 50)); im.save(T + 's09_bolt.png')
    ttl('45 W', 90, WHITE, GOLD, font='segoe_l').save(T + 's09_45.png')
    chip('NIRKABEL', WHITE, SILVER, 30, icon=icon('wifi', 36, GOLD)).save(T + 's09_nir.png')
    lab('mAh', 40, SILVER, 'segoe_sl', 4, upper=False).save(T + 's09_mah.png')


def s10():
    for k in range(9):
        im = canvas(8 * 70, 70); d = ImageDraw.Draw(im)
        for j in range(8):
            cx = 35 + j * 70; on_ = j < k
            d.ellipse([cx - 18, 17, cx + 18, 53], fill=A(GOLD) if on_ else None, outline=A(GOLD if on_ else (80, 92, 112)), width=3)
        (glow(im, 4, 1.0) if k else im).save(T + 's10_hari%d.png' % k)
    lab('hari nonstop', 30, GREY).save(T + 's10_hlab.png'); lab('jumlah lipatan', 30, GREY).save(T + 's10_llab.png')
    chip('MULAI KENDOR', WHITE, CORAL, 34, icon=icon('warn', 38, CORAL)).save(T + 's10_kendor.png')


def s11():
    # sand grains (several sizes) and a hinge close-up frame
    for k, (r, col) in enumerate(((7, (214, 190, 140)), (5, (196, 170, 120)), (9, (230, 206, 156)))):
        im = canvas(r * 2 + 6, r * 2 + 6); ImageDraw.Draw(im).ellipse([3, 3, 3 + 2 * r, 3 + 2 * r], fill=A(col)); im.save(T + 's11_pasir%d.png' % k)
    chip('PASIR MASUK ENGSEL', WHITE, CORAL, 32, icon=icon('warn', 36, CORAL)).save(T + 's11_pasir.png')
    chip('DITEKUK TERBALIK', WHITE, CORAL, 32, icon=icon('cross', 32, CORAL)).save(T + 's11_tekuk.png')
    # curved arrow (reverse bend)
    im = canvas(260, 160); d = ImageDraw.Draw(im); d.arc([20, 20, 240, 280], 200, 340, fill=A(CORAL), width=8)
    d.polygon([(222, 64), (250, 94), (206, 104)], fill=A(CORAL)); glow(im, 4, 1.0).save(T + 's11_arah.png')


def s12():
    V = ttl('IP48', 130, WHITE, CORAL, font='segoe_l'); w, h = V.size[0] + 100, V.size[1] + 60
    im = glass(w, h, r=34, border=CORAL, ba=200, accent=CORAL); im.alpha_composite(V, (40 + 50, 40 + 26)); im.save(T + 's12_ip48.png')
    lab('tahan percikan, bukan rendam lama', 26, GREY, tracking=3).save(T + 's12_iplab.png')
    im = icon('stylus', 200, SILVER); im.alpha_composite(icon('cross', 200, CORAL)); im.save(T + 's12_stylus.png')
    chip('TIDAK DUKUNG STYLUS', WHITE, CORAL, 30).save(T + 's12_nostylus.png')
    im = canvas(1000, 30); d = ImageDraw.Draw(im); d.line([(0, 15), (1000, 15)], fill=A(SILVER, 140), width=3)
    for k in range(40): d.line([(k * 26, 18), (k * 26 - 12, 30)], fill=A(SILVER, 60), width=2)
    im.save(T + 's12_meja.png')
    im = canvas(200, 160); d = ImageDraw.Draw(im)
    for k, r in enumerate((40, 70)): d.arc([100 - r, 120 - r, 100 + r, 120 + r], 200, 340, fill=A(CORAL, 220 - k * 70), width=5)
    glow(im, 3, 1.0).save(T + 's12_goyang.png')
    chip('KAMERA GOYANG', WHITE, CORAL, 30).save(T + 's12_goyangc.png')


def board(top, val, sub):
    w, h = 900, 520; im = glass(w, h, r=44, a0=170, a1=210, accent=GOLD)
    L = lab(top, 34, GREY); im.alpha_composite(L, (40 + (w - L.size[0]) // 2, 40 + 60))
    V = ttl(val, 170, WHITE, GOLD, font='segoe_l', tracking=0, maxw=800); im.alpha_composite(V, (40 + (w - V.size[0]) // 2, 40 + (h - V.size[1]) // 2 + 10))
    S_ = lab(sub, 30, SILVER, tracking=6); im.alpha_composite(S_, (40 + (w - S_.size[0]) // 2, 40 + h - 110))
    return im


def s13():
    board('harga', '$*2.899*', 'dolar amerika').save(T + 's13_a.png')
    board('setara sekitar', 'Rp*48,6* JT', 'rupiah').save(T + 's13_b.png')


def s14():
    ttl('Galaxy Z TriFold', 120, WHITE, GOLD, font='segoe_l', tracking=1, maxw=960).save(T + 's14_nama.png')
    lab('SAMSUNG', 44, SILVER, 'segoe_sb', 22).save(T + 's14_samsung.png')
    chip('RILIS DESEMBER 2025  ·  KOREA', WHITE, GOLD, 32).save(T + 's14_rilis.png')


INDO = [
    [(95.3, 5.6), (97.5, 5.2), (98.7, 3.8), (100.3, 2.3), (101.5, 1.6), (103.5, 0.9), (104.6, -1.0), (106.0, -3.0), (105.8, -5.8), (104.5, -5.9), (102.3, -4.0), (100.4, -1.0), (98.8, 1.7), (97.2, 3.3)],
    [(105.2, -6.8), (106.5, -6.0), (108.3, -6.2), (110.4, -6.9), (112.6, -6.9), (114.4, -7.7), (114.5, -8.7), (112.0, -8.3), (110.0, -8.1), (108.0, -7.8), (106.4, -7.4)],
    [(114.6, -8.2), (115.7, -8.3), (116.5, -8.4), (119.0, -8.3), (121.0, -8.3), (123.0, -8.2), (125.0, -8.3), (127.0, -8.2), (125.5, -9.4), (124.0, -10.1), (120.5, -10.0), (118.0, -8.9), (115.5, -8.8)],
    [(109.0, 1.8), (109.6, 1.9), (110.5, 1.0), (111.8, 1.0), (112.8, 1.5), (114.6, 1.4), (115.6, 3.0), (116.0, 4.3), (117.6, 4.2), (118.0, 2.3), (119.0, 1.0), (117.8, 0.5), (117.5, -1.0), (116.5, -2.2), (116.0, -3.9), (114.6, -4.0), (113.0, -3.2), (111.6, -3.0), (110.2, -2.9), (110.0, -1.3), (109.0, 0.0)],
    [(119.0, -3.5), (119.5, 0.5), (120.2, 0.8), (121.0, 1.0), (122.5, 1.0), (124.3, 1.4), (125.2, 1.6), (124.8, 0.6), (123.0, 0.4), (121.0, 0.3), (120.5, -0.8), (121.6, -1.0), (123.3, -0.9), (122.8, -1.6), (121.5, -1.8), (122.0, -3.0), (122.5, -4.6), (121.6, -4.8), (121.0, -3.0), (120.5, -2.9), (120.6, -5.5), (119.6, -5.6), (119.4, -4.5)],
    [(127.5, 2.2), (128.6, 1.3), (128.0, 0.6), (128.8, 0.3), (128.2, -0.8), (127.3, -0.3), (127.9, 0.8)],
    [(128.0, -3.0), (130.8, -3.0), (130.6, -3.8), (128.3, -3.6)], [(126.0, -3.1), (127.2, -3.2), (127.0, -3.8), (126.1, -3.7)],
    [(131.0, -1.2), (132.0, -0.4), (134.0, -0.8), (135.0, -3.2), (136.5, -2.2), (138.0, -1.6), (140.7, -2.6), (141.0, -9.1), (139.5, -8.1), (138.0, -8.4), (137.6, -7.4), (138.5, -6.8), (137.8, -5.2), (135.0, -4.4), (133.6, -3.9), (132.6, -4.1), (131.9, -2.8), (132.8, -2.2)]]


def s15():
    lon0, lon1, lat0, lat1 = 94.5, 141.5, 6.5, -11.0; Wm = 980; sc = Wm / (lon1 - lon0); Hm = int((lat0 - lat1) * sc)
    S = 3; im = canvas(Wm * S, Hm * S); d = ImageDraw.Draw(im)
    for poly in INDO:
        pts = [((lo - lon0) * sc * S, (lat0 - la) * sc * S) for lo, la in poly]
        d.polygon(pts, fill=A((40, 56, 86), 160), outline=A(SILVER), width=3 * S)
    im = im.resize((Wm, Hm), Image.LANCZOS); glow(im, 6, 0.8).save(T + 's15_peta.png')
    im = canvas(560, 220); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 8, 551, 211], 30, outline=A(CORAL), width=6)
    d.rounded_rectangle([22, 22, 537, 197], 22, outline=A(CORAL, 140), width=2)
    t = ttl('BELUM RESMI', 66, CORAL, CORAL, tracking=4); im.alpha_composite(t, ((560 - t.size[0]) // 2, (220 - t.size[1]) // 2))
    im.rotate(-8, expand=True, resample=Image.BICUBIC).save(T + 's15_belum.png')
    card('aturan', '*TKDN*', 'tingkat komponen dalam negeri', vsize=110, vfont='cinzel').save(T + 's15_tkdn.png')


def s16():
    # matic scooter silhouette (own drawing): small wheels, bulky rear body + seat, step-through floor, leg shield
    S = 3; w, h = 420, 300; im = canvas(w * S, h * S); d = ImageDraw.Draw(im); c = A(SILVER); lw = 7 * S
    q = lambda pts: [(x * S, y * S) for x, y in pts]
    for cx in (92, 338):
        d.ellipse([(cx - 46) * S, 200 * S, (cx + 46) * S, 292 * S], outline=c, width=lw)
        d.ellipse([(cx - 13) * S, 233 * S, (cx + 13) * S, 259 * S], fill=c)
    d.polygon(q([(38, 205), (48, 172), (92, 146), (222, 140), (246, 160), (244, 196), (205, 206), (150, 214), (120, 200), (70, 198)]), fill=c)
    d.rounded_rectangle([88 * S, 116 * S, 228 * S, 138 * S], 11 * S, fill=c)
    d.polygon(q([(200, 200), (300, 196), (306, 214), (196, 218)]), fill=c)
    d.polygon(q([(286, 214), (294, 160), (308, 108), (326, 82), (344, 86), (336, 128), (330, 214)]), fill=c)
    d.line(q([(334, 120), (338, 246)]), fill=c, width=lw)
    d.line(q([(318, 80), (306, 56)]), fill=c, width=lw); d.line(q([(290, 54), (348, 54)]), fill=c, width=lw)
    d.ellipse([340 * S, 92 * S, 362 * S, 112 * S], fill=A(GOLD))
    d.arc([288 * S, 190 * S, 388 * S, 290 * S], 200, 330, fill=c, width=5 * S)
    d.rectangle([30 * S, 176 * S, 42 * S, 190 * S], fill=A(CORAL))
    im = im.resize((w, h), Image.LANCZOS)
    for nm, art, t in (('s16_hp', None, 'INI'), ('s16_motor', im, 'MOTOR BARU')):
        g = glass(400, 520, r=40, accent=GOLD)
        if art is None:
            art = phone_outline(170, 330, SILVER, 5)
        g.alpha_composite(art, (40 + (400 - art.size[0]) // 2, 40 + 60 + (300 - art.size[1]) // 2 + 20))
        L = ttl(t, 50, WHITE, GOLD, tracking=3); g.alpha_composite(L, (40 + (400 - L.size[0]) // 2, 40 + 420))
        g.save(T + nm + '.png')
    ttl('?', 300, GOLD, GOLD, font='cinzel').save(T + 's16_q.png')
    ttl('ATAU', 46, SILVER, GOLD, tracking=8).save(T + 's16_atau.png')


def extra():
    W_, H_ = 1080, 1920
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    # coral edge glow for the weaknesses part (scenes 11-12)
    r = np.hypot((xx - 540) / 700.0, (yy - 960) / 1150.0)
    a = np.zeros((H_, W_, 4), np.float32); a[..., :3] = CORAL; a[..., 3] = np.clip((r - 0.55) / 0.5, 0, 1) ** 1.8 * 120
    arr2img(a).save(T + 'coral_vig.png')
    # back side of a folding strip in the tri-fold transition (navy glass panel, silver edge)
    w, h = 360, 1920; g = lin(w, h, [(0, (24, 36, 60)), (1, (8, 12, 22))], ang=90)
    im = arr2img(g); d = ImageDraw.Draw(im)
    d.rectangle([1, 1, w - 2, h - 2], outline=A(SILVER, 150), width=3)
    d.line([(w // 2, 120), (w // 2, h - 120)], fill=A(SILVER, 40), width=2)
    im.save(T + 'tri_back.png')
    # dark band behind a strip stack (soft shadow) and a soft white plate for the sheen
    sh = canvas(520, 2100); ImageDraw.Draw(sh).rectangle([80, 90, 440, 2010], fill=(0, 0, 0, 170)); sh.filter(ImageFilter.GaussianBlur(30)).save(T + 'tri_shadow.png')


SECTIONS = ['base', 'extra', 'caps'] + ['s%02d' % k for k in range(1, 17)]

if __name__ == '__main__':
    todo = sys.argv[1:] or SECTIONS
    for sct in todo:
        if sct in globals(): globals()[sct](); print(sct, 'ok')
