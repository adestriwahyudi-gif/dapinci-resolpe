# xp_shot.py - Sony Xperia 1 VIII cinematic product shot (8 s, 1080x1920, 30 fps) as ONE Fusion comp.
# Built with the proven product-Short kit (fgen/common/k3d from the Pixel 11 Pro Short) and the cinema-skill method.
# Beats (frames): 0 Garnet Red back 3/4, slow push-in | 20-70 callout "48 MP / Tele 70 mm" on the camera module |
# 52-108 slow turn to the front | 112-160 callout '6,5" / OLED 120 Hz' on the screen | 156-204 turn back + camera pulls
# back, Graphite Black / Iolite Silver / Native Gold slide in -> overlapping row | 200-226 "4 pilihan warna" + names |
# 226-239 still moment.  adez's rules: nodes grouped per asset, Renderer3D GPU, no grain, grade on the Color page.
# Run in the cloud:  TEX_WIN='D:/Video Kerja/Cinema Shots/Xperia 1 VIII/tex/' python3 xp_shot.py
import json, math, os, sys
os.environ.setdefault('TEX_WIN', 'D:/Video Kerja/Cinema Shots/Xperia 1 VIII/tex/')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from k3d import HP, body, cam as kcam, proj, render, mirror, move
import numpy as np

N = 240
LAT = 'D:/Video Kerja/Cinema Shots/Xperia 1 VIII/plates/'
LAY = json.load(open(TEX + 'layout.json'))
PH_INFO = LAY.get('_phones', {})
FLEN = 60
FLOOR = -1.78

# ---------------- motion plan (all eased keys: [(frame, value)]) ----------------
CAM_POS = [(0, (1.15, 0.75, 30.0)), (152, (0.35, 0.40, 24.5)), (208, (0.15, 0.55, 40.0)), (236, (-0.12, 0.60, 39.2))]
CAM_TGT = [(0, (0.0, 0.25, 0.0)), (152, (0.0, 0.18, 0.0)), (208, (0.0, -0.50, 0.0)), (236, (0.0, -0.50, 0.0))]
SLOT = {'black': (-1.58, -0.30), 'silver': (-0.53, -0.10), 'red': (0.53, 0.10), 'gold': (1.58, 0.30)}
END_ROT = 188.0
PLAN = {
    'red': dict(x=[(0, 0.62), (52, 0.62), (108, -0.50), (156, -0.50), (204, SLOT['red'][0])],
                z=[(0, 0.0), (156, 0.0), (204, SLOT['red'][1])],
                ry=[(0, 206.0), (52, 197.0), (108, 344.0), (156, 337.0), (204, END_ROT), (239, END_ROT - 2)]),
    'black': dict(x=[(150, -6.6), (198, SLOT['black'][0])], z=[(0, SLOT['black'][1])],
                  ry=[(150, 140.0), (198, END_ROT), (239, END_ROT - 2)]),
    'silver': dict(x=[(156, -6.2), (204, SLOT['silver'][0])], z=[(0, SLOT['silver'][1])],
                   ry=[(156, 145.0), (204, END_ROT), (239, END_ROT - 2)]),
    'gold': dict(x=[(162, 6.6), (210, SLOT['gold'][0])], z=[(0, SLOT['gold'][1])],
                 ry=[(162, 236.0), (210, END_ROT), (239, END_ROT - 2)]),
}
BOB = 0.035                                 # gentle float (units), one slow sine over the shot


def eat(keys, t):
    """python twin of fgen.ease_expr"""
    keys = sorted(keys); v = keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        x = min(max((t - ta) / max(tb - ta, 1e-3), 0.0), 1.0); v += (vb - va) * x * x * (3 - 2 * x)
    return v


def vat(keys, t):
    return tuple(eat([(f, v[i]) for f, v in keys], t) for i in range(3))


def bob_at(k, t):
    ph = {'red': 0.0, 'black': 1.3, 'silver': 2.4, 'gold': 3.7}[k]
    return BOB * math.sin(t / float(N) * 2 * math.pi + ph)


def bob_expr(k):
    ph = {'red': 0.0, 'black': 1.3, 'silver': 2.4, 'gold': 3.7}[k]
    return '(%s*sin(time/%d*2*pi+%s))' % (num(BOB), N, num(ph))


def rot_y(a):
    b = math.radians(a)
    return np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])


def world(k, local, t):
    p = PLAN[k]
    pos = np.array([eat(p['x'], t), bob_at(k, t), eat(p['z'], t)])
    return tuple(rot_y(eat(p['ry'], t)) @ np.array(local, float) + pos)


def screen(pt3, t):
    """Fusion (x, y) of a world point at frame t"""
    return proj(vat(CAM_POS, t), vat(CAM_TGT, t), pt3, FLEN)


def track(fn, t0, t1, step=3):
    """eased-key Point expression following fn(t) -> (x, y) Fusion coords (sampled every `step` frames)"""
    ts = list(range(int(t0), int(t1) + 1, step))
    if ts[-1] != int(t1): ts.append(int(t1))
    xs = [(t, fn(t)[0]) for t in ts]; ys = [(t, fn(t)[1]) for t in ts]
    return lin(xs), lin(ys)


def lin(keys):
    """piecewise-linear expression through [(t, v)] (exact enough at 3-frame spacing, no stop-and-go)"""
    s = num(keys[0][1])
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if abs(vb - va) < 1e-7: continue
        s += '+(%s)*min(max((time-%s)/%s,0),1)' % (num(round(vb - va, 6)), num(ta), num(tb - ta))
    return '(%s)' % s


# ---------------- phone geometry ----------------
def mkhp(k):
    R = PH_INFO.get(k, {}).get('R_mm', 7.0)
    return HP(74.0, 162.0, 8.3, R, 'hp_%s_depan.png' % k, 'hp_%s_belakang.png' % k, 'hp_%s_rangka.png' % k,
              'hp_%s_kiri.png' % k, 'hp_%s_kanan.png' % k, 'hp_%s_atas.png' % k, 'hp_%s_bawah.png' % k, PH=3.0)


def local_back(u, v, hp):
    """point on the BACK face, (u, v) = fraction of the back texture as seen from behind (0,0 = top-left)"""
    return ((0.5 - u) * hp.PW, (0.5 - v) * hp.PH, -hp.TT / 2 - 0.01)


def local_front(u, v, hp):
    return ((u - 0.5) * hp.PW, (0.5 - v) * hp.PH, hp.TT / 2 + 0.01)


MODULE_UV = tuple((PH_INFO.get('red', {}).get('lens') or (0.19, 0.274))[:2])   # tele lens (lower-left) on the back texture
SCREEN_UV = (0.76, 0.52)                                    # callout anchor on the front screen


def build(out_name='xperia_1_viii.comp'):
    s = Scene(N); c = s.c
    hps = {k: mkhp(k) for k in PLAN}
    names = {'black': 'HP_Graphite_Black', 'silver': 'HP_Iolite_Silver', 'red': 'HP_Garnet_Red', 'gold': 'HP_Native_Gold'}

    # ---- 2D backdrop: gradient + real bokeh footage + back glow + light beam ----
    c.g('Latar_Gradasi')
    img = bg(c, 'Latar', W, H, grad=[(0, (0.07, 0.02, 0.04, 1)), (0.45, (0.22, 0.04, 0.09, 1)), (1, (0.03, 0.01, 0.02, 1))])
    c.g('Latar_Bokeh')
    Lb = s.seq('L_Latar_Bokeh', LAT + 'latar_bokeh/g_0000.jpg', 240)
    x = bc(c, 'BokehAtur', Lb, gain=0.46, sat=0.80)
    x = cc_tint(c, 'BokehWarna', x, r=1.18, g=0.52, b=0.62)
    x = blur(c, 'BokehLembut', x, 3)
    img = merge(c, 'BokehM', img, x, apply='Screen')
    c.set(img, 'Size', Expr('(1.5*(1+0.06*min(time/%d,1)))' % (N - 1)))
    c.set(img, 'Center', Expr(P('(0.5+0.015*min(time/%d,1))' % (N - 1), '0.5'), (0.5, 0.5)))
    c.g('Cahaya_Belakang')
    img = s.layer(img, 'CahayaBelakang', 'cahaya_belakang.png', apply='Screen', blend='(0.70+0.08*sin(time/%d*2*pi))' % N)
    c.g('Sinar_Lampu')
    img = s.layer(img, 'Sinar', 'sinar.png', apply='Screen', blend='(0.75+0.10*sin(time/%d*2*pi+1.2))' % N,
                  angle='(1.2*sin(time/%d*2*pi))' % N)

    # ---- camera ----
    cm = kcam(s, CAM_POS, CAM_TGT, flen=FLEN, grp='Kamera_3D')

    # ---- phones ----
    placed = {}
    for k in ('black', 'silver', 'red', 'gold'):
        nm = names[k]; hp = hps[k]
        b = body(s, hp, nm, layers=7 if k == 'red' else 5)
        c.g(nm)
        xf = move(s, b, pos=(PLAN[k]['x'], bob_expr(k), PLAN[k]['z'] if len(PLAN[k]['z']) > 1 else PLAN[k]['z'][0][1]),
                  rot=(0, PLAN[k]['ry'], 0), name=nm + 'Gerak')
        placed[k] = xf

    # ---- floor + contact shadows (own render: the reflection goes between floor and phones) ----
    c.g('Lantai')
    Lf = s.loader('L_Lantai', 'lantai2.png')
    fl = plane(c, 'LantaiP', 34, 34, pos=(0, FLOOR, -6), rot=(-90, 0, 0), img=Lf)
    Ls = s.loader('L_Bayangan', 'bayangan.png')
    shadows = []
    for k in ('black', 'silver', 'red', 'gold'):
        sp = plane(c, 'Bayangan_%s' % k.capitalize(), 1.9, 0.95, pos=(0, FLOOR + 0.004, 0), rot=(-90, 0, 0), img=Ls)
        c.set(sp, 'Transform3DOp.Translate.X', Expr(ease_expr(PLAN[k]['x'])))
        c.set(sp, 'Transform3DOp.Translate.Z', Expr(ease_expr(PLAN[k]['z'])) if len(PLAN[k]['z']) > 1 else PLAN[k]['z'][0][1])
        c.set(sp, 'MtlStdInputs.Diffuse.Opacity', 0.8)
        shadows.append(sp)
    r_floor = render(s, 'R_Lantai', [fl] + shadows, cm, grp='Render_Lantai')
    c.g('Render_Lantai')
    img = merge(c, 'LantaiM', img, r_floor)

    # ---- reflection (mirrored phones, only on the floor) ----
    c.g('Pantulan')
    allp = merge3d(c, 'SemuaHP', [placed[k] for k in ('black', 'silver', 'red', 'gold')])
    rimg, rbl = mirror(s, 'Pantulan', allp, FLOOR, blend=0.24, cm=cm)
    c.g('Pantulan')
    rb = blur(c, 'PantulanLembut', rimg, 2.5)
    img = merge(c, 'PantulanM', img, rb, blend=rbl)
    c.set(img, 'EffectMask', Conn(r_floor))

    # ---- phones render ----
    r_hp = render(s, 'R_HP', [allp], cm, grp='Render_HP')
    c.g('Render_HP')
    img = merge(c, 'HPM', img, r_hp)
    c.g('Bloom')
    img = bloom(c, img, gain=0.30, threshold=0.80, size=28, name='BloomHalus')

    # ---- atmosphere in front: thin smoke + floating dust (real footage) ----
    c.g('Kabut_Asap')
    La = s.seq('L_Kabut_Asap', LAT + 'latar_asap/g_0000.jpg', 240)
    x = bc(c, 'AsapAtur', La, gain=0.20, sat=0.6)
    x = cc_tint(c, 'AsapWarna', x, r=1.1, g=0.75, b=0.78)
    img = merge(c, 'AsapM', img, x, apply='Screen'); c.set(img, 'Size', 1.5)
    c.g('Debu_Melayang')
    Ld = s.seq('L_Debu_Melayang', LAT + 'latar_debu/g_0000.jpg', 240)
    x = bc(c, 'DebuAtur', Ld, gain=0.50, sat=0.5)
    img = merge(c, 'DebuM', img, x, apply='Screen'); c.set(img, 'Size', 1.5)
    c.g('Vignet')
    img = merge(c, 'VignetM', img, vignette(c, strength=0.42, inner=0.55, name='VignetGradasi'))

    # ---- texts ----
    report = {}
    # title: fades + rises in, stays
    c.g('Judul')
    e = '(%s)' % sm('(time-6)/16')
    img = s.layer(img, 'Judul', 'judul.png', center=P('0.5', '(%s-0.012*(1-%s))' % (num(py(360)), e)), blend=e)

    def callout(key, grp, tex, anchor_fn, t0, t1):
        info = LAY[tex]; cw, chh = info['w'], info['h']; ax, ay = info['ax'], info['ay']
        fx, fy = track(anchor_fn, max(0, t0 - 2), t1 + 6)
        c.g(grp)
        # dot pops on the anchor
        fade_out = '*%s' % clamp01('(%s-time)/6' % num(t1 + 6))
        nonlocal_img[0] = s.layer(nonlocal_img[0], 'Titik_' + key, 'titik.png', center=P(fx, fy),
                                  size='(0.75*%s%s)' % (pop_expr(t0, 8), fade_out), blend=on(t0, t1 + 6))
        # card offset so its anchor point sits on the dot
        ox, oy = (cw / 2.0 - ax) / W, -(chh / 2.0 - ay) / H
        cx, cy = '(%s+%s)' % (fx, num(ox)), '(%s+%s)' % (fy, num(oy))
        L = s.loader('L_' + key, tex)
        m = merge(c, key + 'M', nonlocal_img[0], L)
        c.set(m, 'Center', Expr(P(cx, cy), (0.5, 0.5)))
        c.set(m, 'Blend', Expr('(%s%s)' % (on(t0 + 2), fade_out)))
        # wipe from the anchor outwards (left label: mask edge moves left; right label: moves right)
        wf = sm('(time-%s)/14' % num(t0 + 3))
        span = float(cw) / W
        if info['side'] == 'left':
            edge = '(%s-%s*%s)' % (fx, num(span), wf)          # mask covers x >= edge
            mc = P('(%s+1.2)' % edge, '0.5')
        else:
            edge = '(%s+%s*%s)' % (fx, num(span), wf)          # mask covers x <= edge
            mc = P('(%s-1.2)' % edge, '0.5')
        mk = c.add('RectangleMask', key + 'Sapu', {'MaskWidth': W, 'MaskHeight': H, 'UseFrameFormatSettings': 0, 'PixelAspect': (1, 1),
                                                   'Center': Expr(mc, (0.5, 0.5)), 'Width': 2.4, 'Height': 4.0, 'SoftEdge': 0.01})
        c.set(m, 'EffectMask', Conn(mk))
        nonlocal_img[0] = m
        # numbers for the layout check
        for t in (t0 + 18, (t0 + t1) // 2, t1):
            a = anchor_fn(t)
            report.setdefault(key, []).append((t, round(a[0] * W), round((1 - a[1]) * H),
                                               'card x %d..%d' % (round((a[0] + ox) * W - cw / 2), round((a[0] + ox) * W + cw / 2))))

    nonlocal_img = [img]
    hpr = hps['red']
    callout('Callout_48MP', 'Callout_48MP', 'callout_48mp.png',
            lambda t: screen(world('red', local_back(MODULE_UV[0], MODULE_UV[1], hpr), t), t), 20, 66)
    callout('Callout_Layar', 'Callout_Layar', 'callout_layar.png',
            lambda t: screen(world('red', local_front(SCREEN_UV[0], SCREEN_UV[1], hpr), t), t), 112, 154)
    img = nonlocal_img[0]

    # colour reveal: sub-line + names under each phone
    c.g('Teks_Warna')
    e = '(%s)' % sm('(time-200)/14')
    img = s.layer(img, 'SubWarna', 'sub_warna.png', center=P('0.5', '(%s-0.01*(1-%s))' % (num(py(470)), e)), blend=e)
    for i, k in enumerate(('black', 'silver', 'red', 'gold')):
        t0 = 206 + 5 * i
        nm_h = LAY['nama_%s.png' % k]['h']
        def fn(t, k=k):
            p = screen((eat(PLAN[k]['x'], t), -1.5 - 0.12, eat(PLAN[k]['z'], t)), t)
            return (p[0], p[1] - (nm_h / 2.0) / H)
        fx, fy = track(fn, t0, N - 1, step=4)
        e = '(%s)' % sm('(time-%s)/10' % num(t0))
        img = s.layer(img, 'Nama_' + k.capitalize(), 'nama_%s.png' % k, center=P(fx, '(%s-0.008*(1-%s))' % (fy, e)), blend=e)
        p = fn(N - 1); report['nama_' + k] = (round(p[0] * W), round((1 - p[1]) * H))

    c.g(None)
    c.output(img)
    # phone extents on screen at key frames (layout check)
    for t in (0, 30, 80, 112, 140, 180, 210, 239):
        ext = []
        for k in PLAN:
            hp = hps[k]
            pts = [screen(world(k, (sx * hp.PW / 2, sy * hp.PH / 2, 0), t), t) for sx in (-1, 1) for sy in (-1, 1)]
            xs = [p[0] * W for p in pts]; ys = [(1 - p[1]) * H for p in pts]
            ext.append('%s x%d..%d y%d..%d' % (k, min(xs), max(xs), min(ys), max(ys)))
        report['f%03d' % t] = ext
    path = B + 'comp/' + out_name
    os.makedirs(B + 'comp', exist_ok=True)
    n, paths = save1(s, path)
    return n, path, report


def save1(s, path):
    """one comp for the whole shot (the shot clip is exactly N frames long, made by cs_fusion.create_shot)"""
    top, groups = '', {}
    for j, (n, f, g) in enumerate(s.L):
        t = s._still(n, f, j)
        if g: groups[g] = groups.get(g, '') + t.replace('\n\t\t', '\n\t\t\t\t').replace('\t\t%s = Loader' % n, '\t\t\t\t%s = Loader' % n, 1)
        else: top += t
    for j, (n, f, ln, st, g) in enumerate(s.SQ):
        t = s._seqtxt(n, f, ln, st, 0, j)
        if g: groups[g] = groups.get(g, '') + t.replace('\n\t\t', '\n\t\t\t\t').replace('\t\t%s = Loader' % n, '\t\t\t\t%s = Loader' % n, 1)
        else: top += t
    open(path, 'w', encoding='utf-8').write(s.c.text(top, groups))
    return len(s.c.tools) + len(s.L) + len(s.SQ), [path]


if __name__ == '__main__':
    n, path, rep = build()
    print(n, 'tools ->', path)
    for k, v in rep.items(): print(k, v)
