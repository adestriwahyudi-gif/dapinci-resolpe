# lib.py - reusable textures, props and toon characters (all built from Fusion shape/text tools)
from fgen import *

INK = (0.07, 0.06, 0.06)
WHITE = (0.98, 0.97, 0.95)
CREAM = (0.98, 0.93, 0.80)
BRICK = (0.76, 0.37, 0.22)
MORTAR = (0.87, 0.75, 0.61)
WOOD_D = (0.33, 0.19, 0.10)
WOOD_M = (0.55, 0.32, 0.16)
WOOD_L = (0.82, 0.62, 0.40)
GREEN = (0.11, 0.38, 0.28)
GREEN_D = (0.06, 0.15, 0.12)
ORANGE = (0.97, 0.55, 0.16)
GOLD = (0.88, 0.69, 0.30)
YELLOW = (1.0, 0.82, 0.13)
MAROON = (0.47, 0.09, 0.13)
BLACKCLOTH = (0.13, 0.13, 0.14)
SKIN_W = (0.985, 0.985, 0.975)
HAIR = (0.15, 0.10, 0.08)
RED = (0.88, 0.14, 0.12)


def line(c, name, x1, y1, x2, y2, th, color=INK, rnd=1.0):
    L = math.hypot(x2 - x1, y2 - y1)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    return rect(c, name, (x1 + x2) / 2.0, (y1 + y2) / 2.0, L + th, th, color, radius=rnd, angle=ang)


def outlined(c, name, shape, th=0.012, color=INK):
    return smerge(c, name, [shape, soutline(c, name + 'O', shape, th, color)])


def flat_tex(c, name, w, h, color):
    return bg(c, name, w, h, color)


# ------------------------------------------------------------------ walls / floors
def tex_brick_wall(c, P, w, h, wall_w, wall_h, pools=(), brick=BRICK, mortar=MORTAR):
    """brick wall from ONE tile (1 brick + 2 half bricks) repeated with a wrapped Transform -> cheap to render"""
    bw, bh, mt = 0.25, 0.085, 0.016
    px, py = bw + mt, bh + mt
    asp = float(h) / w
    bwf, bhf = bw / px, bh / (2 * py)
    t = [rect(c, P + 'B1', 0, asp / 4.0, bwf, bhf * asp, brick, radius=0.12),
         rect(c, P + 'B2', -0.5, -asp / 4.0, bwf, bhf * asp, brick, radius=0.12),
         rect(c, P + 'B3', 0.5, -asp / 4.0, bwf, bhf * asp, brick, radius=0.12)]
    tl = merge(c, P + 'TileM', bg(c, P + 'Mortar', w, h, mortar), srender(c, P + 'TileR', smerge(c, P + 'TileS', t), w, h, ss=4))
    cur = tile(c, P + 'Tile', tl, wall_w / px, wall_h / (2 * py))
    nz = noise(c, P + 'Var', w, h, scale=22, detail=2, contrast=2.0, c1=(0.80, 0.80, 0.80, 1), c2=(1.06, 1.03, 1.0, 1))
    cur = merge(c, P + 'M2', cur, nz, apply='Multiply')
    nz2 = noise(c, P + 'Var2', w, h, scale=3, detail=3, contrast=1.2, c1=(0.86, 0.84, 0.82, 1), c2=(1.0, 1.0, 1.0, 1), seed_center=(0.31, 0.77))
    cur = merge(c, P + 'M3', cur, nz2, apply='Multiply')
    k = 1.0 / wall_w
    for i, (x, y, r, a) in enumerate(pools):  # warm light pools, x,y in meters on wall
        u, v = 0.5 + x * k, y / wall_h
        g = bg(c, P + 'Pool%d' % i, w, h, grad=[(0, (1.0, 0.86, 0.6, a)), (1, (1.0, 0.86, 0.6, 0))], gtype='Radial',
               start=(u, v), end=(u + r * k, v))
        cur = merge(c, P + 'PoolM%d' % i, cur, g, apply='Screen')
    shade = bg(c, P + 'Shade', w, h, grad=[(0, (0, 0, 0, 0.55)), (0.30, (0, 0, 0, 0.0)), (0.80, (0, 0, 0, 0)), (1, (0, 0, 0, 0.30))],
               start=(0.5, 1.0), end=(0.5, 0.0))
    return merge(c, P + 'ShadeM', cur, shade)


def tex_checker_floor(c, P, w, h, size_m, tile_m=0.45, c1=(0.93, 0.89, 0.80), c2=(0.70, 0.62, 0.52)):
    asp = float(h) / w
    sq = [rect(c, P + 'Sq1', -0.25, asp / 4.0, 0.49, asp / 2 - 0.01, c2), rect(c, P + 'Sq2', 0.25, -asp / 4.0, 0.49, asp / 2 - 0.01, c2)]
    tl = merge(c, P + 'TileM', bg(c, P + 'Base', w, h, c1), srender(c, P + 'TileR', smerge(c, P + 'TileS', sq), w, h, ss=4))
    n = size_m / (2 * tile_m)
    cur = tile(c, P + 'Tile', tl, n, n)
    nz = noise(c, P + 'Var', w, h, scale=8, detail=3, contrast=1.3, c1=(0.86, 0.86, 0.86, 1), c2=(1.04, 1.03, 1.02, 1))
    return merge(c, P + 'M2', cur, nz, apply='Multiply')


def tex_wood(c, P, w, h, color=WOOD_M, slats=0, vertical=True, dark=0.72, grain=True):
    cur = bg(c, P + 'Base', w, h, color)
    if grain:
        nz = noise(c, P + 'Grain', w, h, scale=2.5, detail=4, contrast=1.6, c1=(0.82, 0.82, 0.82, 1), c2=(1.06, 1.04, 1.02, 1))
        c.set(nz, 'XScale', 1.2 if vertical else 14)
        c.set(nz, 'YScale', 14 if vertical else 1.2)
        c.set(nz, 'LockXY', 0)
        cur = merge(c, P + 'GM', cur, nz, apply='Multiply')
    if slats:
        asp = float(h) / w
        dcol = tuple(x * dark for x in color)
        if vertical:
            gap = rect(c, P + 'Gap', -0.5, 0, 0.08, asp * 1.2, dcol)
            hl = rect(c, P + 'HL', -0.40, 0, 0.06, asp * 1.2, tuple(min(1, x * 1.12) for x in color))
            t = tile(c, P + 'Slats', srender(c, P + 'SR', smerge(c, P + 'SS', [hl, gap]), w, h, ss=4), slats, 1)
        else:
            gap = rect(c, P + 'Gap', 0, asp / 2, 1.2, 0.08 * asp, dcol)
            t = tile(c, P + 'Slats', srender(c, P + 'SR', gap, w, h, ss=4), 1, slats)
        cur = merge(c, P + 'SM', cur, t)
    return cur


# ------------------------------------------------------------------ menu board
def tex_menu_board(c, P, w=2000, h=1500, sold_expr='0', price_strike_expr=None, items=None, sig=('KOPI GAYO', 'RESERVE', '150.000'),
                   title='MENU KEDAI SENJA', item_sold=None, highlight_row=None):
    """dark green menu board with gold frame; every row has a 4-digit TERJUAL counter (expressions)"""
    asp = float(h) / w
    U = lambda u: u - 0.5
    V = lambda v: (v - 0.5) * asp
    base = bg(c, P + 'Frame', w, h, WOOD_D)
    fw = 0.03
    items = items or [('Kopi Susu Senja', '25.000'), ('Americano', '22.000'), ('Cappuccino', '28.000'), ('Es Kopi Aren', '24.000')]
    item_sold = item_sold or ['0'] * len(items)
    bx0, bdx = 0.80, 0.040
    rows_y = [0.485 - j * 0.112 for j in range(len(items))]
    shapes = [rect(c, P + 'Inner', 0, 0, 1 - 2 * fw, asp - 2 * fw, GREEN_D, radius=0.02),
              rect(c, P + 'GoldLine', 0, 0, 1 - 2 * fw - 0.03, asp - 2 * fw - 0.03, GOLD, border=0.0035, radius=0.02),
              rect(c, P + 'SigBox', 0, V(0.735), 1 - 2 * fw - 0.08, 0.205 * asp, GOLD, border=0.003, radius=0.05),
              rect(c, P + 'Divider', 0, V(0.575), 0.80, 0.0025, GOLD)]
    if highlight_row is not None:
        hr = rect(c, P + 'HiRow', 0, V(rows_y[highlight_row[0]]), 0.86, 0.085 * asp, YELLOW, radius=0.3, opacity=0.0)
        c.set(hr, 'Opacity', Expr('0.22*(%s)' % highlight_row[1], 0))
        shapes.append(hr)
    for i in range(4):
        shapes.append(rect(c, P + 'DBox%d' % i, U(bx0 + i * bdx), V(0.705), 0.034, 0.085 * asp, (0.02, 0.05, 0.04), radius=0.15))
        for j, y in enumerate(rows_y):
            shapes.append(rect(c, P + 'IBox%d_%d' % (j, i), U(bx0 + i * bdx), V(y), 0.031, 0.068 * asp, (0.02, 0.05, 0.04), radius=0.15))
    cur = merge(c, P + 'Shapes', base, srender(c, P + 'ShapesR', smerge(c, P + 'ShapesM', shapes), w, h))
    nz = noise(c, P + 'Chalk', w, h, scale=9, detail=3, contrast=1.3, c1=(0, 0, 0, 0), c2=(0.9, 0.95, 0.9, 0.05))
    cur = merge(c, P + 'ChalkM', cur, nz)
    T = []
    T.append(text(c, P + 'Title', title, w, h, (0.5, 0.905), 0.030, 'Poppins', 'SemiBold', CREAM, tracking=1.25))
    T.append(text(c, P + 'Sig1', sig[0], w, h, (0.075, 0.775), 0.040, 'Poppins', 'Bold', CREAM, anchor=-1))
    T.append(text(c, P + 'Sig2', sig[1], w, h, (0.075, 0.715), 0.040, 'Poppins', 'Bold', CREAM, anchor=-1))
    T.append(text(c, P + 'SigNote', 'spesial dari Gayo', w, h, (0.075, 0.665), 0.020, 'Segoe Script', 'Regular', GOLD, anchor=-1))
    T.append(text(c, P + 'Price', sig[2], w, h, (0.545, 0.728), 0.092, 'Poppins', 'Bold', (0.99, 0.94, 0.80)))
    T.append(text(c, P + 'SoldLbl', 'TERJUAL', w, h, (bx0 + 1.5 * bdx, 0.785), 0.016, 'Poppins', 'SemiBold', CREAM, tracking=1.2))

    def digits(prefix, expr, y, size):
        for i in range(4):
            pw = 10 ** (3 - i)
            e = 'Text(string.format("%%d", floor((%s)/%d) - floor((%s)/%d)*10))' % (expr, pw, expr, pw * 10)
            T.append(text(c, P + prefix + '%d' % i, '0', w, h, (bx0 + i * bdx, y), size, 'Poppins', 'Bold', CREAM, expr=e))
    digits('Digit', sold_expr, 0.703, 0.042)
    for j, ((nm, pr), y) in enumerate(zip(items, rows_y)):
        T.append(text(c, P + 'Item%d' % j, nm, w, h, (0.085, y), 0.040, 'Poppins', 'SemiBold', CREAM, anchor=-1))
        T.append(text(c, P + 'Pr%d' % j, pr, w, h, (0.755, y), 0.046, 'Poppins', 'Bold', CREAM, anchor=1))
        digits('IDig%d_' % j, item_sold[j], y - 0.002, 0.034)
    for k, t in enumerate(T):
        cur = merge(c, P + 'T%d' % k, cur, t)
    if price_strike_expr:
        st = rect(c, P + 'Strike', U(0.545), V(0.728), 0.40, 0.014, RED, radius=1.0, angle=-6)
        c.set(st, 'Width', Expr('0.42*(%s)' % price_strike_expr, 0.0))
        c.set(st, 'Translate.X', Expr('%s - 0.21*(1-(%s))' % (num(U(0.545)), price_strike_expr), U(0.545)))
        cur = merge(c, P + 'StrikeM', cur, srender(c, P + 'StrikeR', st, w, h))
    return cur


# ------------------------------------------------------------------ props
def tex_lamp(c, P, w=300, h=2400, shade=GOLD):
    asp = float(h) / w  # units: x [-0.5,0.5], y [-asp/2, asp/2]
    yb = -asp / 2 + 0.4  # shade bottom
    cord = rect(c, P + 'Cord', 0, (yb + 0.45 + asp / 2) / 2.0, 0.018, asp / 2 - (yb + 0.45), INK)
    cap = rect(c, P + 'Cap', 0, yb + 0.47, 0.10, 0.06, (0.2, 0.17, 0.12), radius=0.3)
    sh = poly(c, P + 'Shade', [(-0.11, yb + 0.44), (0.11, yb + 0.44), (0.46, yb + 0.02), (-0.46, yb + 0.02)], shade)
    hl = poly(c, P + 'ShadeHL', [(-0.06, yb + 0.43), (0.0, yb + 0.43), (-0.12, yb + 0.03), (-0.30, yb + 0.03)], (1.0, 0.88, 0.55), alpha=0.55)
    rim = ell(c, P + 'Rim', 0, yb + 0.02, 0.92, 0.09, (1.0, 0.95, 0.78))
    bulb = ell(c, P + 'Bulb', 0, yb - 0.01, 0.22, 0.12, (1.0, 1.0, 0.92))
    r = srender(c, P + 'R', smerge(c, P + 'S', [cord, cap, sh, hl, rim, bulb]), w, h)
    return softglow(c, P + 'Glow', r, size=12, gain=1.2, threshold=0.85)


def tex_beam(c, P, w=700, h=1100, color=(1.0, 0.86, 0.58), alpha=0.22):
    asp = float(h) / w
    pts = [(-0.10, asp / 2 - 0.01), (0.10, asp / 2 - 0.01), (0.48, -asp / 2), (-0.48, -asp / 2)]
    p = poly(c, P + 'Cone', pts, color, alpha=alpha)
    r = srender(c, P + 'R', p, w, h)
    return blur(c, P + 'Blur', r, 30)


def tex_counter_front(c, P, w=1500, h=480, label='KEDAI SENJA'):
    asp = float(h) / w
    cur = tex_wood(c, P + 'W', w, h, (0.62, 0.36, 0.18), slats=34, vertical=True, dark=0.62)
    top = rect(c, P + 'Top', 0, asp / 2 - 0.018, 1.02, 0.036, WOOD_D)
    kick = rect(c, P + 'Kick', 0, -asp / 2 + 0.012, 1.02, 0.024, (0.18, 0.11, 0.06))
    plate = rect(c, P + 'Plate', 0, 0.012, 0.34, 0.095, GREEN, radius=0.25)
    plate_o = rect(c, P + 'PlateO', 0, 0.012, 0.325, 0.082, CREAM, border=0.003, radius=0.25)
    sun = ell(c, P + 'Sun', -0.125, 0.012, 0.045, 0.045, ORANGE)
    cur = merge(c, P + 'SM', cur, srender(c, P + 'SR', smerge(c, P + 'S', [top, kick, plate, plate_o, sun]), w, h))
    t = text(c, P + 'Label', label, w, h, (0.525, 0.535), 0.040, 'LEMON MILK', 'Regular', CREAM, tracking=1.1)
    return merge(c, P + 'LM', cur, t)


def tex_back_counter(c, P, w=1600, h=400):
    asp = float(h) / w
    cur = bg(c, P + 'Base', w, h, (0.12, 0.33, 0.25))
    sh = []
    n = 6
    for i in range(n):
        x = -0.5 + (i + 0.5) / n
        sh.append(rect(c, P + 'Door%d' % i, x, -0.01, 1.0 / n - 0.02, asp - 0.08, (0.15, 0.40, 0.30), radius=0.05))
        sh.append(rect(c, P + 'Knob%d' % i, x + (0.055 if i % 2 == 0 else -0.055), 0.02, 0.012, 0.05, GOLD, radius=1))
    sh.append(rect(c, P + 'Top', 0, asp / 2 - 0.012, 1.02, 0.024, WOOD_L))
    return merge(c, P + 'M', cur, srender(c, P + 'R', smerge(c, P + 'S', sh), w, h))


def tex_espresso(c, P, w=600, h=500):
    asp = float(h) / w
    s = []
    body = rect(c, P + 'Body', 0, 0.02, 0.86, 0.58, (0.80, 0.80, 0.82), radius=0.12)
    s.append(outlined(c, P + 'BodyO', body, 0.008))
    s.append(rect(c, P + 'Panel', 0, 0.16, 0.70, 0.16, (0.25, 0.25, 0.27), radius=0.3))
    s.append(rect(c, P + 'Drip', 0, -0.30, 0.80, 0.05, (0.3, 0.3, 0.32), radius=0.3))
    for i, x in enumerate((-0.22, 0.22)):
        s.append(rect(c, P + 'Head%d' % i, x, -0.06, 0.14, 0.07, (0.35, 0.35, 0.37), radius=0.3))
        s.append(outlined(c, P + 'Cup%d' % i, rect(c, P + 'CupS%d' % i, x, -0.21, 0.11, 0.11, WHITE, radius=0.2), 0.006))
    for i in range(3):
        s.append(ell(c, P + 'Gauge%d' % i, -0.2 + i * 0.2, 0.16, 0.08, 0.08, (0.95, 0.9, 0.7)))
    return srender(c, P + 'R', smerge(c, P + 'S', s), w, h)


def tex_pos(c, P, w=500, h=560, screen_img=None):
    asp = float(h) / w
    s = []
    s.append(rect(c, P + 'Stand', 0, -0.36, 0.06, 0.25, (0.2, 0.2, 0.22)))
    s.append(rect(c, P + 'Base', 0, -0.50, 0.40, 0.05, (0.2, 0.2, 0.22), radius=0.4))
    s.append(outlined(c, P + 'Mon', rect(c, P + 'MonS', 0, 0.12, 0.92, 0.70, (0.12, 0.12, 0.14), radius=0.06), 0.01))
    s.append(rect(c, P + 'Scr', 0, 0.13, 0.82, 0.60, (0.18, 0.42, 0.36), radius=0.03))
    return srender(c, P + 'R', smerge(c, P + 'S', s), w, h)


def tex_plant(c, P, w=700, h=900, pot=(0.75, 0.42, 0.25)):
    asp = float(h) / w
    s = []
    leaves = [(-0.18, 0.05, 0.30, 0.16, 35), (0.18, 0.08, 0.32, 0.16, -35), (-0.05, 0.22, 0.26, 0.14, 70), (0.10, 0.25, 0.28, 0.14, 110),
              (-0.25, 0.20, 0.26, 0.13, 20), (0.26, 0.22, 0.26, 0.13, -20), (0.0, 0.33, 0.22, 0.12, 90)]
    for i, (x, y, lw, lh, a) in enumerate(leaves):
        col = (0.20, 0.55, 0.28) if i % 2 == 0 else (0.15, 0.45, 0.24)
        s.append(outlined(c, P + 'Leaf%d' % i, ell(c, P + 'LeafS%d' % i, x, y, lw, lh, col, angle=a), 0.006))
    s.append(outlined(c, P + 'Pot', poly(c, P + 'PotS', [(-0.2, -0.05), (0.2, -0.05), (0.15, -0.38), (-0.15, -0.38)], pot), 0.008))
    return srender(c, P + 'R', smerge(c, P + 'S', s), w, h)


def tex_cups(c, P, w=600, h=300, n=4):
    s = []
    for i in range(n):
        x = -0.36 + i * 0.24
        s.append(outlined(c, P + 'Cup%d' % i, rect(c, P + 'CupS%d' % i, x, -0.08, 0.16, 0.20, WHITE, radius=0.15), 0.008))
        s.append(rect(c, P + 'Band%d' % i, x, -0.06, 0.16, 0.04, ORANGE))
    return srender(c, P + 'R', smerge(c, P + 'S', s), w, h)


def tex_shadow_blob(c, P, w=600, h=450, alpha=0.6, soft=25):
    s = rect(c, P + 'S', 0, 0, 0.82, 0.82 * h / w, (0, 0, 0), alpha=alpha, radius=0.1)
    return blur(c, P + 'B', srender(c, P + 'R', s, w, h), soft)


def tex_shelf_unit(c, P, w=800, h=700, seed=0, size_m=(1.0, 0.875)):
    """two wall shelves with jars/cups/bags/plants; drop shadow baked in. 1 unit = texture width = size_m[0] meters"""
    k = 1.0 / size_m[0]
    asp = float(h) / w
    s = []
    kinds = ['jar', 'cup', 'bag', 'plant', 'cup', 'jar', 'bag']
    for j, y in enumerate((-0.30, 0.30)):   # shelf heights in meters relative to plane center
        s.append(rect(c, P + 'Shelf%d' % j, 0, y * k, 0.98, 0.045 * k, WOOD_D))
        for bi, bx in enumerate((-0.36, 0.36)):
            s.append(rect(c, P + 'Brk%d%d' % (j, bi), bx * k, (y - 0.065) * k, 0.028 * k, 0.10 * k, (0.12, 0.1, 0.08)))
        for ii in range(6):
            kind = kinds[(ii + j * 2 + seed * 3) % len(kinds)]
            x = -0.38 + ii * 0.152
            top = y + 0.0225
            nm = '%s%d%d' % (P, j, ii)
            if kind == 'jar':
                s.append(rect(c, nm + 'Jar', x * k, (top + 0.08) * k, 0.10 * k, 0.16 * k, (0.80, 0.50, 0.17), radius=0.25))
                s.append(rect(c, nm + 'Lid', x * k, (top + 0.17) * k, 0.105 * k, 0.03 * k, (0.25, 0.18, 0.12), radius=0.3))
                s.append(rect(c, nm + 'Lbl', x * k, (top + 0.075) * k, 0.07 * k, 0.05 * k, CREAM))
            elif kind == 'cup':
                for q in range(2):
                    s.append(rect(c, nm + 'Cup%d' % q, (x - 0.035 + q * 0.07) * k, (top + 0.04) * k, 0.06 * k, 0.08 * k, WHITE, radius=0.2))
            elif kind == 'bag':
                s.append(rect(c, nm + 'Bag', x * k, (top + 0.09) * k, 0.11 * k, 0.18 * k, (0.72, 0.55, 0.34), radius=0.05))
                s.append(rect(c, nm + 'BagL', x * k, (top + 0.09) * k, 0.08 * k, 0.06 * k, GREEN))
            else:
                s.append(rect(c, nm + 'Pot', x * k, (top + 0.04) * k, 0.09 * k, 0.08 * k, (0.76, 0.42, 0.26), radius=0.15))
                s.append(ell(c, nm + 'Lv', x * k, (top + 0.13) * k, 0.16 * k, 0.12 * k, (0.20, 0.52, 0.27)))
    shapes = smerge(c, P + 'S', s)
    sh = c.add('sChangeStyle', P + 'ShCol', {'Input': Conn(shapes), 'Red': 0, 'Green': 0, 'Blue': 0, 'Alpha': 1})
    sh = blur(c, P + 'ShBlur', srender(c, P + 'ShR', strans(c, P + 'ShOff', sh, dx=0.012, dy=-0.03), w, h, ss=2), 10)
    cur = merge(c, P + 'M', sh, srender(c, P + 'R', shapes, w, h))
    return cur


def tex_logo_sign(c, P, w=400, h=400):
    s = [ell(c, P + 'Disc', 0, 0, 0.96, 0.96, GREEN), ell(c, P + 'Rim', 0, 0, 0.86, 0.86, CREAM, border=0.025),
         ell(c, P + 'Sun', 0, 0.08, 0.36, 0.36, ORANGE), rect(c, P + 'Hor', 0, -0.02, 0.6, 0.03, CREAM)]
    r = srender(c, P + 'R', smerge(c, P + 'S', s), w, h)
    t = text(c, P + 'T', 'SENJA', w, h, (0.5, 0.33), 0.11, 'LEMON MILK', 'Regular', CREAM)
    return merge(c, P + 'M', r, t)


# ------------------------------------------------------------------ toon characters
def _eyes(c, P, y, dx, w=0.034, h=0.05, blink=True, lidded=False):
    l = ell(c, P + 'EyeL', -dx, y, w, h * (0.6 if lidded else 1), INK)
    r = ell(c, P + 'EyeR', dx, y, w, h * (0.6 if lidded else 1), INK)
    g = smerge(c, P + 'Eyes', [l, r])
    if blink:
        # blink every 100 frames for 4 frames
        g = strans(c, P + 'Blink', g, py=y)
        c.set(g, 'YSize', Expr('iif((time-floor(time/97)*97)<4,0.12,1)', 1))
    return g


def char_rina(c, P, mouth='smile', arms='counter', head_rot=None, head_dy=None, body_dy=None, arm_r_rot=None, res=(600, 1200)):
    """Bu Rina: white round head, black bun, green shirt, orange apron. Canvas 1000x2000, 1 unit = 1 m, feet at y=-1."""
    parts = []
    parts += [line(c, P + 'LegL', -0.06, -0.97, -0.06, -0.30, 0.028), line(c, P + 'LegR', 0.06, -0.97, 0.06, -0.30, 0.028),
              ell(c, P + 'ShoeL', -0.08, -0.975, 0.10, 0.05, INK), ell(c, P + 'ShoeR', 0.08, -0.975, 0.10, 0.05, INK)]
    torso = outlined(c, P + 'Torso', rect(c, P + 'TorsoS', 0, 0.0, 0.32, 0.62, (0.16, 0.45, 0.34), radius=0.45), 0.013)
    apron = outlined(c, P + 'Apron', rect(c, P + 'ApronS', 0, -0.07, 0.25, 0.46, ORANGE, radius=0.15), 0.011)
    straps = smerge(c, P + 'Straps', [line(c, P + 'StrapL', -0.10, 0.15, -0.05, 0.30, 0.014, (0.86, 0.45, 0.10)),
                                      line(c, P + 'StrapR', 0.10, 0.15, 0.05, 0.30, 0.014, (0.86, 0.45, 0.10)),
                                      line(c, P + 'Pocket', -0.06, -0.12, 0.06, -0.12, 0.009, (0.80, 0.40, 0.08))])
    body = [torso, apron, straps]
    # arms
    if arms == 'counter':
        al = [line(c, P + 'UArmL', -0.15, 0.22, -0.23, 0.0, 0.026), line(c, P + 'FArmL', -0.23, 0.0, -0.13, -0.07, 0.026),
              outlined(c, P + 'HandL', ell(c, P + 'HandLS', -0.12, -0.075, 0.065, 0.06, SKIN_W), 0.009)]
        ar = [line(c, P + 'UArmR', 0.15, 0.22, 0.23, 0.0, 0.026), line(c, P + 'FArmR', 0.23, 0.0, 0.13, -0.07, 0.026),
              outlined(c, P + 'HandR', ell(c, P + 'HandRS', 0.12, -0.075, 0.065, 0.06, SKIN_W), 0.009)]
    elif arms == 'down':
        al = [line(c, P + 'UArmL', -0.15, 0.22, -0.21, -0.22, 0.026), outlined(c, P + 'HandL', ell(c, P + 'HandLS', -0.215, -0.25, 0.065, 0.06, SKIN_W), 0.009)]
        ar = [line(c, P + 'UArmR', 0.15, 0.22, 0.21, -0.22, 0.026), outlined(c, P + 'HandR', ell(c, P + 'HandRS', 0.215, -0.25, 0.065, 0.06, SKIN_W), 0.009)]
    else:  # 'reach' right arm forward/out (turning monitor)
        al = [line(c, P + 'UArmL', -0.15, 0.22, -0.21, -0.22, 0.026), outlined(c, P + 'HandL', ell(c, P + 'HandLS', -0.215, -0.25, 0.065, 0.06, SKIN_W), 0.009)]
        ar = [line(c, P + 'UArmR', 0.15, 0.22, 0.34, 0.06, 0.026), line(c, P + 'FArmR', 0.34, 0.06, 0.48, 0.10, 0.026),
              outlined(c, P + 'HandR', ell(c, P + 'HandRS', 0.49, 0.10, 0.065, 0.06, SKIN_W), 0.009)]
    armL = smerge(c, P + 'ArmL', al)
    armR = smerge(c, P + 'ArmR', ar)
    if arm_r_rot is not None:
        armR = strans(c, P + 'ArmRRot', armR, px=0.15, py=0.22)
        c.set(armR, 'ZRotation', arm_r_rot)
    # head group
    bun = outlined(c, P + 'Bun', ell(c, P + 'BunS', 0.0, 0.80, 0.18, 0.15, HAIR), 0.012)
    neck = line(c, P + 'Neck', 0, 0.28, 0, 0.40, 0.03)
    head = outlined(c, P + 'Head', ell(c, P + 'HeadS', 0, 0.56, 0.42, 0.40, SKIN_W), 0.014)
    hcut = ell(c, P + 'HairCut', 0.0, 0.56, 0.42, 0.40, HAIR)
    hmask = ell(c, P + 'HairMask', 0.05, 0.80, 0.66, 0.42, HAIR)
    hair = c.add('sBoolean', P + 'HairB', {'Input1': Conn(hcut), 'Input2': Conn(hmask), 'Operation': FuID('Intersection'),
                                           'StyleMode': FuID('Replace'), 'Red': HAIR[0], 'Green': HAIR[1], 'Blue': HAIR[2], 'Alpha': 1})
    hair = outlined(c, P + 'Hair', hair, 0.012)
    eyes = _eyes(c, P, 0.545, 0.075)
    brows = smerge(c, P + 'Brows', [line(c, P + 'BrowL', -0.115, 0.605, -0.045, 0.612, 0.012), line(c, P + 'BrowR', 0.045, 0.612, 0.115, 0.605, 0.012)])
    cheeks = smerge(c, P + 'Cheeks', [ell(c, P + 'CheekL', -0.13, 0.49, 0.065, 0.035, (1.0, 0.55, 0.55), opacity=0.5),
                                      ell(c, P + 'CheekR', 0.13, 0.49, 0.065, 0.035, (1.0, 0.55, 0.55), opacity=0.5)])
    if mouth == 'smile':
        m = ell(c, P + 'Mouth', 0, 0.478, 0.10, 0.065, INK, border=0.011, write=(0.5, 0.5))
    elif mouth == 'flat':
        m = line(c, P + 'Mouth', -0.03, 0.465, 0.03, 0.465, 0.011)
    else:  # 'open'
        m = outlined(c, P + 'Mouth', ell(c, P + 'MouthS', 0, 0.465, 0.07, 0.05, (0.55, 0.10, 0.12)), 0.009)
    headg = smerge(c, P + 'HeadG', [bun, head, hair, eyes, brows, cheeks, m])
    if head_rot is not None or head_dy is not None:
        headg = strans(c, P + 'HeadT', headg, px=0, py=0.36)
        if head_rot is not None:
            c.set(headg, 'ZRotation', head_rot)
        if head_dy is not None:
            c.set(headg, 'YOffset', head_dy)
    upper = smerge(c, P + 'Upper', body + [armL, armR, neck, headg])
    if body_dy is not None:
        upper = strans(c, P + 'UpperT', upper, py=-0.3)
        c.set(upper, 'YOffset', body_dy)
    allg = smerge(c, P + 'All', parts + [upper])
    return srender(c, P + 'R', allg, res[0], res[1], ss=16)


def char_jago(c, P, arms='folded', head_rot=None, head_dy=None, body_dy=None, mouth_open=None, smirk=None, eyes_open=None,
              brow_raise=None, res=(600, 1200)):
    """Bang Jago: white round head, black barista cap, black shirt, maroon apron, thick moustache.
    mouth_open: expr/number for open-mouth height (0 = closed); smirk: opacity of the closed smirk; eyes_open: eye YSize."""
    parts = [line(c, P + 'LegL', -0.07, -0.97, -0.07, -0.30, 0.032), line(c, P + 'LegR', 0.07, -0.97, 0.07, -0.30, 0.032),
             ell(c, P + 'ShoeL', -0.09, -0.975, 0.11, 0.05, INK), ell(c, P + 'ShoeR', 0.09, -0.975, 0.11, 0.05, INK)]
    torso = outlined(c, P + 'Torso', rect(c, P + 'TorsoS', 0, 0.0, 0.38, 0.64, BLACKCLOTH, radius=0.40), 0.013)
    apron = outlined(c, P + 'Apron', rect(c, P + 'ApronS', 0, -0.08, 0.29, 0.50, MAROON, radius=0.12), 0.011)
    straps = smerge(c, P + 'Straps', [line(c, P + 'StrapL', -0.12, 0.16, -0.06, 0.31, 0.015, (0.40, 0.07, 0.10)),
                                      line(c, P + 'StrapR', 0.12, 0.16, 0.06, 0.31, 0.015, (0.40, 0.07, 0.10)),
                                      rect(c, P + 'Logo', 0, 0.02, 0.07, 0.07, GOLD, radius=1.0)])
    body = [torso, apron, straps]
    if arms == 'folded':
        a = [line(c, P + 'UArmL', -0.18, 0.22, -0.25, 0.02, 0.03), line(c, P + 'UArmR', 0.18, 0.22, 0.25, 0.02, 0.03),
             line(c, P + 'FArmL', -0.25, 0.02, 0.15, 0.08, 0.03), line(c, P + 'FArmR', 0.25, 0.02, -0.15, 0.05, 0.03),
             outlined(c, P + 'HandL', ell(c, P + 'HandLS', 0.16, 0.085, 0.07, 0.065, SKIN_W), 0.009),
             outlined(c, P + 'HandR', ell(c, P + 'HandRS', -0.16, 0.055, 0.07, 0.065, SKIN_W), 0.009)]
    elif arms == 'point':  # right arm pointing towards viewer's left
        a = [line(c, P + 'UArmL', -0.18, 0.22, -0.24, -0.20, 0.03), outlined(c, P + 'HandL', ell(c, P + 'HandLS', -0.245, -0.23, 0.07, 0.065, SKIN_W), 0.009),
             line(c, P + 'UArmR', 0.18, 0.22, 0.02, 0.20, 0.03), line(c, P + 'FArmR', 0.02, 0.20, -0.30, 0.30, 0.03),
             outlined(c, P + 'HandR', ell(c, P + 'HandRS', -0.31, 0.305, 0.07, 0.065, SKIN_W), 0.009)]
    else:  # 'hips'
        a = [line(c, P + 'UArmL', -0.18, 0.22, -0.30, 0.02, 0.03), line(c, P + 'FArmL', -0.30, 0.02, -0.18, -0.12, 0.03),
             line(c, P + 'UArmR', 0.18, 0.22, 0.30, 0.02, 0.03), line(c, P + 'FArmR', 0.30, 0.02, 0.18, -0.12, 0.03)]
    arms_g = smerge(c, P + 'Arms', a)
    neck = line(c, P + 'Neck', 0, 0.28, 0, 0.40, 0.032)
    head = outlined(c, P + 'Head', ell(c, P + 'HeadS', 0, 0.58, 0.45, 0.42, SKIN_W), 0.014)
    cap = outlined(c, P + 'Cap', rect(c, P + 'CapS', -0.01, 0.765, 0.47, 0.16, (0.10, 0.10, 0.11), radius=0.9), 0.012)
    brim = outlined(c, P + 'Brim', rect(c, P + 'BrimS', 0.10, 0.70, 0.34, 0.05, (0.06, 0.06, 0.07), radius=1.0), 0.01)
    side = smerge(c, P + 'Side', [rect(c, P + 'SideL', -0.205, 0.62, 0.035, 0.12, HAIR, radius=0.5), rect(c, P + 'SideR', 0.205, 0.62, 0.035, 0.12, HAIR, radius=0.5)])
    ey = smerge(c, P + 'EyesS', [ell(c, P + 'EyeL', -0.085, 0.575, 0.040, 0.045, INK), ell(c, P + 'EyeR', 0.085, 0.575, 0.040, 0.045, INK)])
    ey = strans(c, P + 'Eyes', ey, py=0.575)
    c.set(ey, 'YSize', Expr('(%s)*iif((time-floor(time/101)*101)<4,0.15,1)' % (ex(eyes_open) if eyes_open is not None else '0.65'), 0.65))
    brows = smerge(c, P + 'BrowsS', [line(c, P + 'BrowL', -0.14, 0.645, -0.04, 0.625, 0.017), line(c, P + 'BrowR', 0.04, 0.625, 0.14, 0.655, 0.017)])
    if brow_raise is not None:
        brows = strans(c, P + 'Brows', brows)
        c.set(brows, 'YOffset', brow_raise)
    mus = smerge(c, P + 'Must', [ell(c, P + 'MustL', -0.055, 0.50, 0.12, 0.055, INK, angle=14), ell(c, P + 'MustR', 0.055, 0.50, 0.12, 0.055, INK, angle=-14)])
    sm = ell(c, P + 'Smirk', 0.035, 0.455, 0.09, 0.05, INK, border=0.011, write=(0.5, 0.5), angle=-12)
    if smirk is not None:
        c.set(sm, 'Opacity', smirk)
    mo = ell(c, P + 'MouthS', 0.0, 0.44, 0.11, 0.0, (0.45, 0.06, 0.08))
    c.set(mo, 'Height', mouth_open if mouth_open is not None else 0.0)
    mo = outlined(c, P + 'Mouth', mo, 0.01)
    headg = smerge(c, P + 'HeadG', [head, side, cap, brim, ey, brows, sm, mo, mus])
    if head_rot is not None or head_dy is not None:
        headg = strans(c, P + 'HeadT', headg, px=0, py=0.37)
        if head_rot is not None:
            c.set(headg, 'ZRotation', head_rot)
        if head_dy is not None:
            c.set(headg, 'YOffset', head_dy)
    upper = smerge(c, P + 'Upper', body + [arms_g, neck, headg])
    if body_dy is not None:
        upper = strans(c, P + 'UpperT', upper, py=-0.3)
        c.set(upper, 'YOffset', body_dy)
    return srender(c, P + 'R', smerge(c, P + 'All', parts + [upper]), res[0], res[1], ss=16)


def char_customer(c, P, shirt=(0.25, 0.45, 0.80), hair_col=HAIR, arms='down', hair='short', mouth='smile', res=(500, 1000)):
    parts = [line(c, P + 'LegL', -0.06, -0.97, -0.06, -0.30, 0.026), line(c, P + 'LegR', 0.06, -0.97, 0.06, -0.30, 0.026),
             ell(c, P + 'ShoeL', -0.08, -0.975, 0.09, 0.045, INK), ell(c, P + 'ShoeR', 0.08, -0.975, 0.09, 0.045, INK)]
    torso = outlined(c, P + 'Torso', rect(c, P + 'TorsoS', 0, 0.0, 0.30, 0.60, shirt, radius=0.45), 0.012)
    if arms == 'point':
        a = [line(c, P + 'UArmL', -0.14, 0.2, -0.20, -0.2, 0.024), line(c, P + 'UArmR', 0.14, 0.2, 0.30, 0.25, 0.024),
             line(c, P + 'FArmR', 0.30, 0.25, 0.40, 0.42, 0.024)]
    else:
        a = [line(c, P + 'UArmL', -0.14, 0.2, -0.20, -0.2, 0.024), line(c, P + 'UArmR', 0.14, 0.2, 0.20, -0.2, 0.024)]
    neck = line(c, P + 'Neck', 0, 0.28, 0, 0.40, 0.028)
    head = outlined(c, P + 'Head', ell(c, P + 'HeadS', 0, 0.56, 0.40, 0.38, SKIN_W), 0.013)
    hcut = ell(c, P + 'HairCut', 0.0, 0.56, 0.40, 0.38, hair_col)
    hmask = ell(c, P + 'HairMask', -0.04, 0.80 if hair == 'short' else 0.74, 0.62, 0.42, hair_col)
    hb = c.add('sBoolean', P + 'HairB', {'Input1': Conn(hcut), 'Input2': Conn(hmask), 'Operation': FuID('Intersection'),
                                         'StyleMode': FuID('Replace'), 'Red': hair_col[0], 'Green': hair_col[1], 'Blue': hair_col[2], 'Alpha': 1})
    hairg = outlined(c, P + 'Hair', hb, 0.011)
    eyes = _eyes(c, P, 0.535, 0.07, 0.03, 0.045)
    if mouth == 'smile':
        m = ell(c, P + 'Mouth', 0, 0.47, 0.08, 0.05, INK, border=0.01, write=(0.5, 0.5))
    else:
        m = line(c, P + 'Mouth', -0.025, 0.46, 0.025, 0.46, 0.01)
    upper = smerge(c, P + 'Upper', [torso, smerge(c, P + 'Arms', a), neck, head, hairg, eyes, m])
    return srender(c, P + 'R', smerge(c, P + 'All', parts + [upper]), res[0], res[1], ss=16)


# ------------------------------------------------------------------ 2D overlay widgets (1080x1920 space)
def badge(c, P, label, center, t_in, t_out, w=0.40, h=0.075, size=0.050, col=YELLOW, txt=(0.13, 0.08, 0.04)):
    pill = rect(c, P + 'Pill', 0, 0, w, h, col, radius=1.0)
    pill_o = rect(c, P + 'PillO', 0, 0, w, h, (0.35, 0.22, 0.02), border=0.004, radius=1.0)
    r = srender(c, P + 'R', smerge(c, P + 'S', [pill, pill_o]), W, H)
    shs = strans(c, P + 'ShOff', c.add('sChangeStyle', P + 'ShC', {'Input': Conn(pill), 'Red': 0, 'Green': 0, 'Blue': 0, 'Alpha': 0.45}), dy=-0.008)
    sh = blur(c, P + 'Sh', srender(c, P + 'ShR', shs, W, H), 12)
    t = text(c, P + 'T', label, W, H, (0.5, 0.5), size, 'Poppins', 'ExtraBold', txt)
    g = merge(c, P + 'M1', merge(c, P + 'M0', sh, r, center=(0.5, 0.5)), t)
    size_e = '(%s)*%s' % (pop_expr(t_in, 12), clamp01('(%s-time)/5' % num(t_out)))
    return xform(c, P + 'X', g, center=center, size=Expr(size_e, 0))


# ------------------------------------------------------------------ exteriors
def tex_sky(c, P, w=800, h=600, top=(0.16, 0.22, 0.45), mid=(0.85, 0.52, 0.42), low=(1.0, 0.78, 0.52)):
    return bg(c, P, w, h, grad=[(0, top + (1,)), (0.6, mid + (1,)), (1, low + (1,))], start=(0.5, 1.0), end=(0.5, 0.0))


def tex_pavers(c, P, w=1600, h=1600, size_m=10.0, tile_m=0.5, c1=(0.62, 0.62, 0.64), c2=(0.55, 0.55, 0.58)):
    asp = float(h) / w
    s = [rect(c, P + 'T1', -0.25, asp / 4, 0.47, asp / 2 - 0.03, c2, radius=0.05), rect(c, P + 'T2', 0.25, -asp / 4, 0.47, asp / 2 - 0.03, c2, radius=0.05),
         rect(c, P + 'T3', 0.25, asp / 4, 0.47, asp / 2 - 0.03, c1, radius=0.05), rect(c, P + 'T4', -0.25, -asp / 4, 0.47, asp / 2 - 0.03, c1, radius=0.05)]
    tl = merge(c, P + 'TM', bg(c, P + 'Grout', w, h, (0.40, 0.40, 0.42)), srender(c, P + 'TR', smerge(c, P + 'TS', s), w, h, ss=4))
    n = size_m / (2 * tile_m)
    cur = tile(c, P + 'Tile', tl, n, n)
    nz = noise(c, P + 'Var', w, h, scale=10, detail=3, contrast=1.4, c1=(0.85, 0.85, 0.85, 1), c2=(1.05, 1.05, 1.05, 1))
    return merge(c, P + 'M', cur, nz, apply='Multiply')


def tex_facade_jago(c, P, w=2400, h=1800, wall_w=8.0, wall_h=6.0):
    """black & gold premium cafe facade: sign band, 2 big windows, glass door, gold trims"""
    k = 1.0 / wall_w
    X = lambda x: x * k
    Y = lambda y: (y - wall_h / 2.0) * k
    base = bg(c, P + 'Base', w, h, (0.09, 0.09, 0.10))
    s = []
    # stone plinth
    s.append(rect(c, P + 'Plinth', 0, Y(0.25), 1.0, 0.5 * k, (0.20, 0.19, 0.19)))
    # windows (interior glow) and door
    for i, cx in enumerate((-2.35, 2.35)):
        s.append(rect(c, P + 'WinF%d' % i, X(cx), Y(1.85), 2.9 * k, 2.6 * k, GOLD))
        s.append(rect(c, P + 'Win%d' % i, X(cx), Y(1.85), 2.78 * k, 2.48 * k, (0.98, 0.70, 0.38)))
        for j in range(3):
            s.append(rect(c, P + 'Mul%d%d' % (i, j), X(cx - 0.95 + j * 0.95), Y(1.85), 0.05 * k, 2.48 * k, (0.12, 0.10, 0.08)))
        for j in range(3):  # pendant lamps inside
            lx = cx - 0.95 + j * 0.95
            s.append(rect(c, P + 'ICord%d%d' % (i, j), X(lx), Y(2.9), 0.012 * k, 0.4 * k, (0.25, 0.15, 0.08)))
            s.append(ell(c, P + 'ILamp%d%d' % (i, j), X(lx), Y(2.65), 0.26 * k, 0.16 * k, (1.0, 0.95, 0.75)))
        for j in range(2):  # table silhouettes
            tx = cx - 0.5 + j * 1.0
            s.append(rect(c, P + 'Tab%d%d' % (i, j), X(tx), Y(1.05), 0.55 * k, 0.05 * k, (0.45, 0.25, 0.12)))
            s.append(rect(c, P + 'TabL%d%d' % (i, j), X(tx), Y(0.82), 0.05 * k, 0.45 * k, (0.40, 0.22, 0.10)))
    s.append(rect(c, P + 'DoorF', 0, Y(1.25), 1.5 * k, 2.5 * k, GOLD))
    s.append(rect(c, P + 'Door', 0, Y(1.25), 1.38 * k, 2.4 * k, (0.55, 0.38, 0.22)))
    s.append(rect(c, P + 'DoorGlass', 0, Y(1.35), 1.1 * k, 1.9 * k, (0.98, 0.74, 0.42)))
    s.append(rect(c, P + 'Handle', X(0.42), Y(1.2), 0.04 * k, 0.45 * k, GOLD, radius=1))
    # sign band
    s.append(rect(c, P + 'Band', 0, Y(4.05), 1.0, 1.2 * k, (0.05, 0.05, 0.06)))
    s.append(rect(c, P + 'BandL1', 0, Y(4.62), 1.0, 0.05 * k, GOLD))
    s.append(rect(c, P + 'BandL2', 0, Y(3.48), 1.0, 0.05 * k, GOLD))
    # pilasters
    for i, x in enumerate((-3.9, -0.82, 0.82, 3.9)):
        s.append(rect(c, P + 'Pil%d' % i, X(x), Y(1.85), 0.12 * k, 3.3 * k, (0.16, 0.15, 0.15)))
        s.append(rect(c, P + 'PilG%d' % i, X(x), Y(1.85), 0.03 * k, 3.3 * k, GOLD))
    # upper floor windows
    for i, x in enumerate((-2.6, -0.9, 0.9, 2.6)):
        s.append(rect(c, P + 'UW%d' % i, X(x), Y(5.25), 1.1 * k, 0.9 * k, (0.20, 0.24, 0.32)))
        s.append(rect(c, P + 'UWF%d' % i, X(x), Y(5.25), 1.1 * k, 0.9 * k, GOLD, border=0.02 * k))
    cur = merge(c, P + 'SM', base, srender(c, P + 'SR', smerge(c, P + 'S', s), w, h))
    glow = softglow(c, P + 'Glow', cur, size=18, gain=0.8, threshold=0.75)
    t = text(c, P + 'Sign', 'KAFE JAGO', w, h, (0.5, 0.5 + (4.08 - wall_h / 2) / wall_h), 0.085, 'LEMON MILK', 'Regular', (1.0, 0.80, 0.36), tracking=1.15)
    t2 = text(c, P + 'Sub', 'PREMIUM COFFEE', w, h, (0.5, 0.5 + (3.68 - wall_h / 2) / wall_h), 0.022, 'Poppins', 'SemiBold', (0.95, 0.85, 0.60), tracking=1.6)
    cur = merge(c, P + 'TM1', glow, t)
    return merge(c, P + 'TM2', cur, t2)


def tex_banner(c, P, w=1600, h=640, l1='PROMO KOPI', l2='10 RIBU', l3='mulai hari ini!'):
    asp = float(h) / w
    s = [rect(c, P + 'Red', 0, 0, 1.0, asp, (0.86, 0.10, 0.10)), rect(c, P + 'Border', 0, 0, 0.96, asp - 0.04, (1, 1, 1), border=0.008)]
    for i, x in enumerate((-0.47, 0.47)):
        s.append(ell(c, P + 'Grom%d' % i, x, asp / 2 - 0.03, 0.025, 0.025, (0.85, 0.85, 0.85)))
    cur = srender(c, P + 'R', smerge(c, P + 'S', s), w, h)
    t1 = text(c, P + 'L1', l1, w, h, (0.5, 0.74), 0.085, 'Poppins', 'Black', (1, 1, 1))
    t2 = text(c, P + 'L2', l2, w, h, (0.5, 0.42), 0.16, 'Poppins', 'Black', YELLOW, shadow=(0.004, -0.008, 3, 0.6))
    t3 = text(c, P + 'L3', l3, w, h, (0.5, 0.14), 0.045, 'Segoe Script', 'Regular', (1, 1, 1))
    return merge(c, P + 'M3', merge(c, P + 'M2', merge(c, P + 'M1', cur, t1), t2), t3)


def tex_topiary(c, P, w=500, h=1000):
    s = [outlined(c, P + 'Pot', rect(c, P + 'PotS', 0, -0.82, 0.36, 0.26, (0.12, 0.12, 0.12), radius=0.1), 0.008),
         rect(c, P + 'Stem', 0, -0.45, 0.04, 0.5, (0.35, 0.22, 0.1))]
    for i, (y, r) in enumerate(((-0.12, 0.42), (0.30, 0.36), (0.64, 0.28))):
        s.append(outlined(c, P + 'Ball%d' % i, ell(c, P + 'BallS%d' % i, 0, y, r, r, (0.16, 0.45, 0.22)), 0.008))
        s.append(ell(c, P + 'BallHL%d' % i, -r * 0.18, y + r * 0.18, r * 0.45, r * 0.35, (0.32, 0.62, 0.32), opacity=0.7))
    return srender(c, P + 'R', smerge(c, P + 'S', s), w, h)


def dof_tex(c, P, img, size, mix_expr):
    """switch between sharp and blurred texture (cheap depth-of-field for background planes)"""
    b = blur(c, P + 'Blur', img, size)
    return c.add('Dissolve', P + 'DoF', {'Background': Conn(img), 'Foreground': Conn(b), 'Mix': Expr(mix_expr, 0)})


def tex_calendar(c, P, day_expr, w=700, h=900):
    asp = float(h) / w
    s = [rect(c, P + 'Paper', 0, -0.03, 0.92, asp - 0.12, WHITE, radius=0.04),
         rect(c, P + 'Head', 0, asp / 2 - 0.16, 0.92, 0.20, (0.85, 0.15, 0.13), radius=0.04),
         rect(c, P + 'Rings', 0, asp / 2 - 0.05, 0.6, 0.02, (0.3, 0.3, 0.3))]
    for i in range(6):
        s.append(rect(c, P + 'Ring%d' % i, -0.25 + i * 0.1, asp / 2 - 0.05, 0.025, 0.07, (0.55, 0.55, 0.58), radius=1))
    for r in range(3):
        for q in range(7):
            s.append(rect(c, P + 'Cell%d%d' % (r, q), -0.36 + q * 0.12, -asp / 2 + 0.17 + r * 0.075, 0.09, 0.05, (0.88, 0.86, 0.82), radius=0.2))
    cur = srender(c, P + 'R', smerge(c, P + 'S', s), w, h)
    t1 = text(c, P + 'Hdr', 'BULAN INI', w, h, (0.5, 0.835), 0.085, 'Poppins', 'ExtraBold', (1, 1, 1))
    t2 = text(c, P + 'Day', '1', w, h, (0.5, 0.52), 0.30, 'Poppins', 'Black', (0.15, 0.12, 0.12),
              expr='Text(string.format("%%d", %s))' % day_expr)
    t3 = text(c, P + 'Lbl', 'hari ke-', w, h, (0.5, 0.70), 0.045, 'Poppins', 'SemiBold', (0.45, 0.42, 0.40))
    return merge(c, P + 'M3', merge(c, P + 'M2', merge(c, P + 'M1', cur, t3), t2), t1)


def tex_monitor(c, P, w=900, h=760, title='OMZET BULAN INI', bars=(0.0, 0.0), labels=('KEDAI SENJA', 'KAFE JAGO')):
    """POS monitor front: bezel + screen with a mini bar chart (bars: 0..1 heights, numbers or expression strings)"""
    asp = float(h) / w
    s = [outlined(c, P + 'Bezel', rect(c, P + 'BezelS', 0, 0.05, 0.98, asp - 0.12, (0.10, 0.10, 0.12), radius=0.05), 0.01),
         rect(c, P + 'Scr', 0, 0.06, 0.90, asp - 0.22, (0.05, 0.18, 0.15), radius=0.02),
         rect(c, P + 'Stand', 0, -asp / 2 + 0.06, 0.08, 0.10, (0.18, 0.18, 0.2)),
         rect(c, P + 'Base', 0, -asp / 2 + 0.015, 0.36, 0.03, (0.18, 0.18, 0.2), radius=1)]
    cols = [(0.30, 0.80, 0.50), (0.85, 0.30, 0.32)]
    for i, (b, col) in enumerate(zip(bars, cols)):
        x = -0.17 + i * 0.34
        br = rect(c, P + 'Bar%d' % i, x, -0.20, 0.18, 0.40, col, radius=0.05)
        bh = b if isinstance(b, (int, float)) else Expr(ex(b), 0)
        c.set(br, 'Height', Expr('0.42*(%s)' % ex(bh), 0) if not isinstance(bh, (int, float)) else 0.42 * bh)
        c.set(br, 'Translate.Y', Expr('-0.24 + 0.21*(%s)' % ex(bh), -0.24) if not isinstance(bh, (int, float)) else -0.24 + 0.21 * bh)
        s.append(br)
    s.append(rect(c, P + 'Axis', 0, -0.245, 0.70, 0.006, (0.7, 0.8, 0.75)))
    cur = srender(c, P + 'R', smerge(c, P + 'S', s), w, h, ss=8)
    t = text(c, P + 'Title', title, w, h, (0.5, 0.80), 0.055, 'Poppins', 'Bold', (0.92, 0.97, 0.94))
    cur = merge(c, P + 'TM', cur, t)
    for i, lb in enumerate(labels):
        tl = text(c, P + 'Lbl%d' % i, lb, w, h, (0.33 + i * 0.34, 0.215), 0.032, 'Poppins', 'SemiBold', (0.85, 0.92, 0.88))
        cur = merge(c, P + 'LM%d' % i, cur, tl)
    return cur
