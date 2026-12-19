# stage.py - textures/props for the "EFEK JANGKAR" explainer stage (shot F)
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from lib import *

VELVET = (0.55, 0.06, 0.10)
VELVET_D = (0.26, 0.02, 0.05)
NAVY = (0.06, 0.07, 0.14)
PINK = (1.0, 0.66, 0.74)
PINK_D = (0.86, 0.42, 0.54)
STEEL = (0.72, 0.74, 0.78)


def tex_curtain(c, P, w=1600, h=1000, folds=14, col=VELVET, dark=VELVET_D):
    """velvet curtain: one fold tile (horizontal gradient dark-light-dark) repeated `folds` times"""
    fold = bg(c, P + 'Fold', w, h, grad=[(0, dark + (1,)), (0.35, col + (1,)), (0.55, tuple(min(1, x * 1.35) for x in col) + (1,)),
                                       (0.75, col + (1,)), (1, dark + (1,))], start=(0.0, 0.5), end=(1.0, 0.5))
    cur = tile(c, P + 'Folds', fold, folds, 1)
    nz = noise(c, P + 'Nap', w, h, scale=3, detail=3, contrast=1.3, c1=(0.85, 0.85, 0.85, 1), c2=(1.05, 1.02, 1.02, 1))
    c.set(nz, 'XScale', 12)
    c.set(nz, 'YScale', 1.5)
    c.set(nz, 'LockXY', 0)
    cur = merge(c, P + 'NapM', cur, nz, apply='Multiply')
    shade = bg(c, P + 'Shade', w, h, grad=[(0, (0, 0, 0, 0.65)), (0.45, (0, 0, 0, 0.10)), (1, (0, 0, 0, 0.55))], start=(0.5, 1.0), end=(0.5, 0.0))
    return merge(c, P + 'ShadeM', cur, shade)


def tex_valance(c, P, w=2000, h=400, n=9):
    """top valance with scalloped bottom edge + gold fringe"""
    asp = float(h) / w
    s = [rect(c, P + 'Band', 0, asp * 0.15, 1.02, asp * 0.75, VELVET)]
    for i in range(n):
        x = -0.5 + (i + 0.5) / n
        s.append(ell(c, P + 'Sc%d' % i, x, -asp * 0.18, 1.0 / n * 1.02, asp * 0.42, VELVET))
        s.append(ell(c, P + 'Fr%d' % i, x, -asp * 0.40, 1.0 / n * 0.9, asp * 0.08, GOLD, opacity=0.9))
    s.append(rect(c, P + 'Gold', 0, asp * 0.42, 1.02, asp * 0.05, GOLD))
    return srender(c, P + 'R', smerge(c, P + 'S', s), w, h, ss=6)


def tex_neon_sign(c, P, label='EFEK JANGKAR', w=1600, h=520, on_expr='1'):
    """dark backing board + yellow neon lettering; on_expr 0..1 drives the flicker/brightness"""
    asp = float(h) / w
    s = [outlined(c, P + 'Board', rect(c, P + 'BoardS', 0, 0, 0.98, asp - 0.03, NAVY, radius=0.06), 0.008, (0.02, 0.02, 0.03)),
         rect(c, P + 'Frame', 0, 0, 0.93, asp - 0.09, (0.95, 0.35, 0.55), border=0.006, radius=0.06)]
    for i, x in enumerate((-0.30, 0.30)):  # hanging wires
        s.append(rect(c, P + 'Wire%d' % i, x, asp / 2 - 0.004, 0.006, 0.008, (0.3, 0.3, 0.3)))
    base = srender(c, P + 'R', smerge(c, P + 'S', s), w, h)
    glow_t = text(c, P + 'Glow', label, w, h, (0.5, 0.5), 0.15, 'Poppins', 'ExtraBold', (1.0, 0.75, 0.10), tracking=1.06)
    core_t = text(c, P + 'Core', label, w, h, (0.5, 0.5), 0.15, 'Poppins', 'ExtraBold', (1.0, 0.98, 0.85), tracking=1.06)
    halo = blur(c, P + 'Halo', glow_t, 22)
    neon = merge(c, P + 'NM2', merge(c, P + 'NM1', halo, glow_t), core_t)
    # flicker = Merge blend over a clear frame (Merge/Blend is proven in Resolve; BrightnessContrast was not)
    neon = merge(c, P + 'On', bg(c, P + 'Clear', w, h, (0, 0, 0), alpha=0.0), neon, blend=Expr('0.15+0.85*(%s)' % on_expr, 1))
    return merge(c, P + 'M', base, neon)


def tex_anchor(c, P, w=1000, h=1500):
    """golden anchor, x [-0.5,0.5], y [-0.75,0.75]"""
    dark = (0.62, 0.45, 0.12)
    s = []
    ring = outlined(c, P + 'Ring', ell(c, P + 'RingS', 0, 0.60, 0.22, 0.22, GOLD, border=0.042), 0.012)
    stock = outlined(c, P + 'Stock', rect(c, P + 'StockS', 0, 0.42, 0.50, 0.075, GOLD, radius=0.6), 0.012)
    shank = outlined(c, P + 'Shank', rect(c, P + 'ShankS', 0, -0.02, 0.095, 0.92, GOLD, radius=0.3), 0.012)
    # arms: bottom half of a thick ellipse ring = ring minus a rectangle covering its top half
    arm_ring = ell(c, P + 'ArmRing', 0, -0.26, 0.86, 0.74, GOLD, border=0.085)
    arm_cut = rect(c, P + 'ArmCut', 0, -0.26 - 0.20, 1.0, 0.40, GOLD)
    arms = c.add('sBoolean', P + 'ArmsB', {'Input1': Conn(arm_ring), 'Input2': Conn(arm_cut), 'Operation': FuID('Intersection'),
                                            'StyleMode': FuID('Replace'), 'Red': GOLD[0], 'Green': GOLD[1], 'Blue': GOLD[2], 'Alpha': 1})
    arms = outlined(c, P + 'Arms', arms, 0.012)
    fl = outlined(c, P + 'FlukeL', tri(c, P + 'FlukeLS', -0.43, -0.20, 0.17, 0.17, GOLD, angle=25), 0.012)
    fr = outlined(c, P + 'FlukeR', tri(c, P + 'FlukeRS', 0.43, -0.20, 0.17, 0.17, GOLD, angle=-25), 0.012)
    tip = outlined(c, P + 'Tip', tri(c, P + 'TipS', 0, -0.62, 0.14, 0.12, GOLD, angle=180), 0.012)
    hl = smerge(c, P + 'HL', [rect(c, P + 'HL1', -0.022, 0.0, 0.018, 0.78, (1.0, 0.93, 0.62), radius=1, opacity=0.8),
                              rect(c, P + 'HL2', -0.12, 0.43, 0.16, 0.016, (1.0, 0.93, 0.62), radius=1, opacity=0.8)])
    sh = smerge(c, P + 'Shd', [rect(c, P + 'Sh1', 0.03, -0.02, 0.02, 0.86, dark, radius=1, opacity=0.6)])
    s = [arms, fl, fr, tip, shank, stock, ring, hl, sh]
    r = srender(c, P + 'R', smerge(c, P + 'S', s), w, h, ss=12)
    return softglow(c, P + 'Shine', r, size=10, gain=0.6, threshold=0.88)


def char_brain(c, P, mood='worried', w=900, h=900):
    """cute pink brain with face; x [-0.5,0.5], y [-0.5,0.5]"""
    bumps = [(-0.30, 0.12, 0.30), (-0.16, 0.25, 0.30), (0.02, 0.29, 0.30), (0.19, 0.24, 0.30), (0.32, 0.10, 0.28),
             (0.30, -0.08, 0.28), (-0.31, -0.07, 0.28), (0.0, 0.0, 0.62)]
    # one outer outline: sOutline on an sMerge outlines every bump (messy circles), so draw ink ellipses grown by th
    # under the pink ones instead
    th = 0.015
    wh = [(x, y, d * (1.15 if i == 7 else 1.0), d * (0.80 if i == 7 else 1.0)) for i, (x, y, d) in enumerate(bumps)]
    ink = [ell(c, P + 'BumpK%d' % i, x, y, ww + 2 * th, hh + 2 * th, INK) for i, (x, y, ww, hh) in enumerate(wh)]
    parts = [ell(c, P + 'Bump%d' % i, x, y, ww, hh, PINK) for i, (x, y, ww, hh) in enumerate(wh)]
    body = smerge(c, P + 'BodyM', ink + parts)
    g = [line(c, P + 'Fis', 0.0, 0.40, 0.0, 0.12, 0.016, PINK_D)]
    for i, (x, y, ww, hh, a) in enumerate([(-0.20, 0.20, 0.16, 0.10, 20), (0.20, 0.20, 0.16, 0.10, -20), (-0.33, 0.02, 0.12, 0.09, 70),
                                           (0.33, 0.02, 0.12, 0.09, -70), (-0.12, 0.33, 0.12, 0.08, -10), (0.13, 0.33, 0.12, 0.08, 10)]):
        g.append(ell(c, P + 'Gy%d' % i, x, y, ww, hh, PINK_D, border=0.014, write=(0.5, 0.5), angle=a))
    eyes = smerge(c, P + 'EyesS', [ell(c, P + 'EyeL', -0.12, -0.05, 0.075, 0.095, INK), ell(c, P + 'EyeR', 0.12, -0.05, 0.075, 0.095, INK),
                                    ell(c, P + 'GlintL', -0.105, -0.025, 0.025, 0.025, (1, 1, 1)), ell(c, P + 'GlintR', 0.135, -0.025, 0.025, 0.025, (1, 1, 1))])
    eyes = strans(c, P + 'Blink', eyes, py=-0.05)
    c.set(eyes, 'YSize', Expr('iif((time-floor(time/89)*89)<4,0.12,1)', 1))
    if mood == 'worried':
        brows = smerge(c, P + 'Brows', [line(c, P + 'BrL', -0.17, 0.06, -0.08, 0.035, 0.014), line(c, P + 'BrR', 0.08, 0.035, 0.17, 0.06, 0.014)])
        mouth = outlined(c, P + 'Mouth', ell(c, P + 'MouthS', 0, -0.17, 0.07, 0.05, (0.55, 0.12, 0.18)), 0.010)
    else:
        brows = smerge(c, P + 'Brows', [line(c, P + 'BrL', -0.17, 0.035, -0.08, 0.05, 0.014), line(c, P + 'BrR', 0.08, 0.05, 0.17, 0.035, 0.014)])
        mouth = ell(c, P + 'Mouth', 0, -0.16, 0.12, 0.08, INK, border=0.014, write=(0.5, 0.5))
    cheeks = smerge(c, P + 'Cheeks', [ell(c, P + 'ChL', -0.22, -0.13, 0.08, 0.04, (1.0, 0.40, 0.50), opacity=0.55),
                                      ell(c, P + 'ChR', 0.22, -0.13, 0.08, 0.04, (1.0, 0.40, 0.50), opacity=0.55)])
    hl = ell(c, P + 'Shine', -0.18, 0.27, 0.12, 0.06, (1, 1, 1), opacity=0.45, angle=25)
    allg = smerge(c, P + 'All', [body] + g + [eyes, brows, mouth, cheeks, hl])
    return srender(c, P + 'R', allg, w, h, ss=12)


def tex_chain(c, P, w=1400, h=180, links=8):
    """horizontal chain: one tile = flat oval link + edge-on link, repeated"""
    asp = float(h) / w
    s = [outlined(c, P + 'Oval', ell(c, P + 'OvalS', -0.25, 0, 0.62, asp * 0.62, STEEL, border=0.10), 0.03),
         outlined(c, P + 'Edge', rect(c, P + 'EdgeS', 0.25, 0, 0.62, asp * 0.20, (0.55, 0.57, 0.62), radius=1.0), 0.03)]
    r = srender(c, P + 'R', smerge(c, P + 'S', s), w, h, ss=6)
    return tile(c, P + 'T', r, links, 1)


def tex_podium(c, P, label='OTAK', w=700, h=800):
    asp = float(h) / w
    s = [outlined(c, P + 'Body', rect(c, P + 'BodyS', 0, -0.06, 0.80, asp - 0.22, NAVY, radius=0.04), 0.01),
         outlined(c, P + 'Top', rect(c, P + 'TopS', 0, asp / 2 - 0.08, 0.96, 0.10, (0.12, 0.13, 0.24), radius=0.2), 0.01),
         rect(c, P + 'Trim1', 0, asp / 2 - 0.15, 0.80, 0.014, GOLD),
         rect(c, P + 'Trim2', 0, -asp / 2 + 0.06, 0.80, 0.014, GOLD),
         rect(c, P + 'Plate', 0, 0.02, 0.50, 0.17, GOLD, radius=0.2)]
    r = srender(c, P + 'R', smerge(c, P + 'S', s), w, h)
    t = text(c, P + 'T', label, w, h, (0.5, 0.5 + 0.02 / asp), 0.11, 'Poppins', 'ExtraBold', NAVY, tracking=1.1)
    return merge(c, P + 'M', r, t)


def _sector(c, name, cx, cy, r0, r1, a0, a1, col, steps=14):
    pts = []
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        pts.append((cx + r1 * math.cos(a), cy + r1 * math.sin(a)))
    for k in range(steps + 1):
        a = math.radians(a1 + (a0 - a1) * k / steps)
        pts.append((cx + r0 * math.cos(a), cy + r0 * math.sin(a)))
    return poly(c, name, pts, col)


def tex_gauge(c, P, w=1000, h=700):
    """price-perception meter: green MURAH (left) .. red MAHAL (right); needle is a separate plane"""
    asp = float(h) / w
    cx, cy = 0.0, -0.13
    s = [outlined(c, P + 'Panel', rect(c, P + 'PanelS', 0, 0, 0.98, asp - 0.02, NAVY, radius=0.08), 0.01),
         rect(c, P + 'PanelF', 0, 0, 0.93, asp - 0.07, GOLD, border=0.006, radius=0.07),
         _sector(c, P + 'Green', cx, cy, 0.25, 0.40, 180, 128, (0.25, 0.78, 0.40)),
         _sector(c, P + 'Yellow', cx, cy, 0.25, 0.40, 126, 54, (0.98, 0.80, 0.18)),
         _sector(c, P + 'Red', cx, cy, 0.25, 0.40, 52, 0, (0.92, 0.25, 0.22))]
    for k in range(11):
        a = math.radians(180 - k * 18)
        r = 0.43
        s.append(rect(c, P + 'Tick%d' % k, cx + r * math.cos(a), cy + r * math.sin(a), 0.006, 0.035, (0.92, 0.92, 0.95),
                      angle=math.degrees(a) - 90))
    s.append(ell(c, P + 'Hub', cx, cy, 0.09, 0.09, (0.85, 0.85, 0.88)))
    r = srender(c, P + 'R', smerge(c, P + 'S', s), w, h)
    T = [text(c, P + 'Lo', 'MURAH', w, h, (0.5 - 0.30, 0.5 + (cy - 0.075) / asp), 0.052, 'Poppins', 'ExtraBold', (0.35, 0.90, 0.50)),
         text(c, P + 'Hi', 'MAHAL', w, h, (0.5 + 0.30, 0.5 + (cy - 0.075) / asp), 0.052, 'Poppins', 'ExtraBold', (1.0, 0.40, 0.35)),
         text(c, P + 'Ttl', 'RASA HARGA', w, h, (0.5, 0.5 + (asp / 2 - 0.075) / asp), 0.040, 'Poppins', 'Bold', (0.95, 0.92, 0.85), tracking=1.2)]
    cur = r
    for k, t in enumerate(T):
        cur = merge(c, P + 'TM%d' % k, cur, t)
    return cur


def tex_needle(c, P, w=160, h=800):
    """needle pointing up; pivot at the bottom (hub) = y -asp/2 + 0.5"""
    asp = float(h) / w
    yb = -asp / 2 + 0.5
    s = [outlined(c, P + 'N', poly(c, P + 'NS', [(-0.16, yb), (0.16, yb), (0.03, asp / 2 - 0.15), (-0.03, asp / 2 - 0.15)], (0.95, 0.15, 0.15)), 0.03),
         outlined(c, P + 'Cap', ell(c, P + 'CapS', 0, yb, 0.62, 0.62 * 1.0, (0.20, 0.20, 0.24)), 0.03)]
    return srender(c, P + 'R', smerge(c, P + 'S', s), w, h, ss=8)


def tex_tube(c, P, label, fill_expr, w=400, h=1200, liquid=(0.55, 0.30, 0.12)):
    """glass tube on a base with a price label; fill_expr 0..1 = liquid level"""
    asp = float(h) / w
    y0, y1 = -asp / 2 + 0.36, asp / 2 - 0.06   # inner bottom/top of the glass
    hmax = y1 - y0
    liq = rect(c, P + 'Liq', 0, y0, 0.56, 0.0, liquid, radius=0.1)
    c.set(liq, 'Height', Expr('%s*(%s)' % (num(hmax), fill_expr), 0))
    c.set(liq, 'Translate.Y', Expr('%s + %s*(%s)/2' % (num(y0), num(hmax), fill_expr), y0))
    foam = rect(c, P + 'Foam', 0, y0, 0.56, 0.05, (0.93, 0.80, 0.62), radius=1.0)
    c.set(foam, 'Translate.Y', Expr('%s + %s*(%s)' % (num(y0), num(hmax), fill_expr), y0))
    c.set(foam, 'Opacity', Expr('min((%s)*20,1)' % fill_expr, 0))
    glass_back = rect(c, P + 'GlassB', 0, (y0 + y1) / 2, 0.62, hmax + 0.04, (0.80, 0.90, 1.0), alpha=0.18, radius=0.3)
    glass = rect(c, P + 'Glass', 0, (y0 + y1) / 2, 0.64, hmax + 0.06, (0.92, 0.97, 1.0), border=0.025, radius=0.3)
    shine = rect(c, P + 'Shine', -0.18, (y0 + y1) / 2, 0.05, hmax * 0.85, (1, 1, 1), alpha=0.55, radius=1.0)
    base = outlined(c, P + 'Base', rect(c, P + 'BaseS', 0, -asp / 2 + 0.17, 0.94, 0.30, NAVY, radius=0.15), 0.02)
    s = [glass_back, liq, foam, glass, shine, base]
    r = srender(c, P + 'R', smerge(c, P + 'S', s), w, h)
    t = text(c, P + 'Lbl', label, w, h, (0.5, (0.17) / asp), 0.17, 'Poppins', 'ExtraBold', YELLOW)
    return merge(c, P + 'M', r, t)


def tex_spot(c, P, w=600, h=1400, alpha=0.36, col=(1.0, 0.95, 0.82)):
    asp = float(h) / w
    p = poly(c, P + 'Cone', [(-0.06, asp / 2), (0.06, asp / 2), (0.48, -asp / 2), (-0.48, -asp / 2)], col, alpha=alpha)
    return blur(c, P + 'Blur', srender(c, P + 'R', p, w, h, ss=2), 40)


def tex_pool(c, P, w=800, h=400, alpha=0.60, col=(1.0, 0.93, 0.75)):
    return bg(c, P, w, h, grad=[(0, col + (alpha,)), (0.6, col + (alpha * 0.5,)), (1, col + (0,))], gtype='Radial', start=(0.5, 0.5), end=(1.0, 0.5))
