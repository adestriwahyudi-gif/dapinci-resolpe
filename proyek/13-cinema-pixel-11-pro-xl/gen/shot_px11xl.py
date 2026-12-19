# shot_px11xl.py - "Pixel 11 Pro XL, empat warna": one 6 s cinematic shot (180 frames, 1080x1920, 30 fps) for adez,
# built with the Pixel kit (gaya_pixel.Px: drawn 3D phone, camera bar module, LED bloom, rim streak) and the merged
# /cinema-skill + /animasi-3d-resolve method. Reference frame approved 2026-12-13 (ref/frame_referensi_hero.png).
#   0-2 s    close on the Canyon camera bar, warm rim streak along the bar, slow pull-back
#   ~1.3-4 s Canyon turns slowly from its back to the front; the lock screen wakes as it faces the camera
#   3.7-5 s  Fog / Olive fan out from behind (roll +-21 deg, small overshoot), Obsidian rises behind; title + chips
#   5-6 s    hold (camera eases to a stop)
# Every node sits in a named Fusion group (adez); Renderer3D on the GPU (OpenGL); no grade/grain here (Color page).
#   TEX_WIN=... PLATE_WIN=... python3 shot_px11xl.py  -> ../comp/pixel_11_pro_xl.comp
import os, sys, json, re
ROOTW = 'D:/Video Kerja/Cinema Shots/Pixel 11 Pro XL/'
os.environ.setdefault('TEX_WIN', ROOTW + 'tex/')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gaya_pixel as GP
from gaya_pixel import *

N = 180
PLATE_W = os.environ.get('PLATE_WIN', ROOTW + 'plates/')
GP.scene = lambda k: Scene(N)                     # standalone shot: no VO timing
TT = HPA.TT; PH = HPA.PH; PW = HPA.PW
BAR_LOC = loc_back(*BAR_TEX, bar=True)
PIV = 2.238                                       # fan pivot: 4 cm (in XL scale) below the phone bottom, from the centre
FLOOR = -PH / 2 - 0.42                            # glossy floor under the floating group
CHIPX = json.load(open(os.path.join(G, 'chipx.json')))


def back_out(t0, d, amp=1.2):
    """0 -> 1 with a small overshoot (easeOutBack) from t0 over d frames"""
    k = cl('(time-%s)/%s' % (num(t0), num(d)))
    return '(1+%s*(%s-1)*(%s-1)*(%s-1)+%s*(%s-1)*(%s-1))' % (num(amp + 1), k, k, k, num(amp), k, k)


def plate(p, nm, folder, gain=0.5, sat=1.0, soft=0.0, blend=None, apply=None, zoom=0.05, drift=(0.0, 0.0), gain_expr=None):
    """720x1280 JPG sequence (Pustaka Footage, Mixkit) in plates/<folder>/, darkened, softened, slow push + drift"""
    c = p.c; s = p.s; c.g(nm)
    L = s.seq('L_' + nm, PLATE_W + folder + '/f_0000.jpg', N)
    x = bc(c, nm + 'Atur', L, gain=gain, sat=sat)
    if gain_expr is not None: c.set(x, 'Gain', Expr(gain_expr))
    if soft: x = blur(c, nm + 'Lembut', x, soft)
    lin_ = 'min(time/%d,1)' % (N - 1)
    sz = '(1.5*(1+%s*%s))' % (num(zoom), lin_)
    cen = P('(0.5+%s*%s)' % (num(drift[0]), lin_), '(0.5+%s*%s)' % (num(drift[1]), lin_))
    p.img = place(s, p.img, nm, x, center=cen, size=sz, blend=blend, apply=apply)
    return p.img


def bar_edge(p, name, t, side=1):
    return p.atpx(p.wpt(name, (side * BAR_W / 2 * 0.92, BAR_LOC[1] + BAR_H / 2, BAR_LOC[2]), t), t)


def build():
    p = Px(1, logo=True)
    bob = lambda ph: '(0.018*sin(time*0.055+%s))' % num(ph)          # floating: slow breathing
    # ---------------- living backdrop (adez: never an empty background)
    plate(p, 'Latar_Cahaya_Oranye', 'latar_oranye', gain=0.36, sat=1.0, soft=6, zoom=0.07, drift=(0.0, 0.01))
    plate(p, 'Latar_Bokeh', 'latar_bokeh', gain=0.55, sat=0.0, soft=2, apply='Screen', blend=0.30, zoom=0.05, drift=(-0.01, 0.0))
    c = p.c; c.g('Latar_Warna_Hangat')                              # pull the plates to the warm peach of the reference
    tint = bg(c, 'Latar_Tint', W, H, color=(1.0, 0.74, 0.62))
    p.img = merge(c, 'Latar_TintM', p.img, tint, apply='Multiply')
    p.lay('Halo_Peach', 'halo_peach.png', center=(0.5, py(860)), size=1.0, blend=0.62, apply='Screen', grp='Cahaya_Halo')
    p.lay('Sinar_Atas', 'sinar_atas.png', blend=0.55, apply='Screen', grp='Sinar_Cahaya')
    p.lay('Lantai_Kilap', 'lantai_kilap.png', center=(0.5, py(1500)), size=1.0, blend=0.38, apply='Screen', grp='Lantai_Kilap')
    # ---------------- phones
    land = {'fog': 108, 'olive': 112, 'obsidian': 118}
    D = 26
    scr = p.screen('Layar_Canyon', [(0, 'scr_black.png'), (88, 'scr_kunci_xl.png', 12)])
    led_c = '(0.55*%s)' % cl('(70-time)/20')                        # Canyon flash glint while the back faces us
    canyon = p.phone('HP_Canyon', scr, pos=(0, bob(0), 0), rot=(0, [(0, 202), (126, 372), (N, 369)], 0), warna='canyon',
                     leds=[('putih', led_c)])
    nodes = [canyon]; fanode = {}
    fan = {'fog': (-0.111, -0.48, 21, 196), 'olive': (0.111, -0.406, -21, 164)}
    for w_, (pxv, pz, roll, yaw) in fan.items():
        t0 = land[w_]; k = ease(t0, D); kb = back_out(t0, D)
        show = 'iif(time<%s,0.001,1)' % num(t0 - 3)                   # hidden until Canyon covers the spot
        nm = 'HP_' + w_.capitalize()
        node = p.phone(nm, None, pos=(0, PIV, 0), rot=(0, '(180+%s*%s)' % (num(yaw - 180), k), 0), warna=w_,
                       leds=[('putih', '(0.5*%s)' % ease(t0 + D - 6, 6))], scale=show,
                       chain=[((num(pxv), '(%s+%s)' % (num(-PIV), bob(1.3 if w_ == 'fog' else 2.1)),
                                '(-0.9+%s*%s)' % (num(pz + 0.9), k)), (0, 0, '(%s*%s)' % (num(roll), kb)))])
        nodes.append(node); fanode[w_] = node
    t0 = land['obsidian']; kb = back_out(t0, D + 4, 0.9)
    obs = p.phone('HP_Obsidian', None, pos=(0, '(%s*%s+%s)' % (num(0.886), kb, bob(0.7)), '(-0.9+%s*%s)' % (num(0.162), ease(t0, D))),
                  rot=(0, '(180+8*%s)' % ease(t0, D), 0), warna='obsidian', scale='iif(time<%s,0.001,1)' % num(t0 - 3),
                  leds=[('putih', '(0.45*%s)' % ease(t0 + D - 4, 6))])
    nodes.insert(0, obs)
    # ---------------- camera: one continuous eased move, close on the bar -> wide hero, then still
    cm = p.cam([(0, (-1.92, 2.02, 9.02)), (172, (1.406, 0.067, 22.56)), (N, (1.42, 0.07, 22.5))],
               [(0, (0.074, 0.972, 0.0)), (172, (0.0, 0.419, -0.295)), (N, (0.0, 0.42, -0.295))])
    # ---------------- one render per phone, composited back to front (one shared Renderer3D mis-sorted the
    # overlapping phones and the turning body in Resolve 21.1: back planes and the bar drew over the front)
    order = [('Obsidian', obs), ('Fog', fanode['fog']), ('Olive', fanode['olive']), ('Canyon', canyon)]
    for nm, node in order:                                         # glossy floor reflections first
        p.c.g('Pantulan_' + nm)
        refl, rb = mirror(p.s, nm, node, FLOOR, 0.08, cm)
        refl = blur(p.c, nm + 'ReflLembut', refl, 5)
        p.img = place(p.s, p.img, 'Pantulan_' + nm, refl, blend=rb)
    for nm, node in order:
        p.render([node], cm, name='R3D_' + nm)
    # ---------------- light: LED blooms, rim streak along the bar, haze + dust
    p.bloom('Canyon', 'HP_Canyon', 'putih', '(%s*%s)' % (led_c, p.vis('HP_Canyon', 0, 80)), mm_=30, t0=0, t1=80)
    for w_ in ('fog', 'olive', 'obsidian'):
        nm = 'HP_' + w_.capitalize(); t = land[w_] + D - 6
        p.bloom(w_.capitalize(), nm, 'putih', '(0.4*%s)' % ease(t, 6), mm_=22, t0=t, t1=N)
    a0, a1 = bar_edge(p, 'HP_Canyon', 10, -1), bar_edge(p, 'HP_Canyon', 10, 1)
    p.rim('Bar', (a1[0] + 40, a1[1] - 8), (a0[0] - 40, a0[1] - 8), 6, d=34, size=0.7)
    plate(p, 'Kabut_Asap', 'kabut', gain=0.45, sat=0.3, soft=2, apply='Screen', blend=0.22, zoom=0.04, drift=(0.0, 0.012))
    plate(p, 'Debu_Melayang', 'debu', gain=0.9, sat=0.6, soft=1.2, apply='Screen', blend=0.32, zoom=0.03)
    p.vignette(0.8)
    # ---------------- title + colour chips (top 13-24 %, inside the safe zone)
    p.fade('Judul_Google', 'judul_google_xl.png', (0.5, py(268)), 126, size=1.0, dy=-0.008, d=10)
    p.fade('Judul_Pixel', 'judul_px11xl.png', (0.5, py(352)), 131, size=1.0, dy=-0.010, d=12)
    for i, w_ in enumerate(('canyon', 'fog', 'olive', 'obsidian')):
        p.pop('Chip_' + w_.capitalize(), 'chipx_%s.png' % w_, (px(CHIPX[w_]), py(448)), 142 + 4 * i, size=1.0, grp='Chip_Warna')
    p.from_black(0, 8)
    return p


def save_single(s, path):
    """one comp for the whole N-frame clip (the cinema-skill carrier clip is exactly N frames, no 150-frame split)"""
    import common as CM
    top, groups = '', {}
    for j, (n, f, g) in enumerate(s.L):
        t = s._still(n, f, j)
        if g: groups[g] = groups.get(g, '') + t.replace('\n\t\t', '\n\t\t\t\t').replace('\t\t%s = Loader' % n, '\t\t\t\t%s = Loader' % n, 1)
        else: top += t
    for j, (n, f, ln, st, g) in enumerate(s.SQ):
        t = s._seqtxt(n, f, ln, st, 0, j)
        if g: groups[g] = groups.get(g, '') + t.replace('\n\t\t', '\n\t\t\t\t').replace('\t\t%s = Loader' % n, '\t\t\t\t%s = Loader' % n, 1)
        else: top += t
    out = s.c.text(top, groups)
    open(path, 'w', encoding='utf-8').write(out)
    return len(s.c.tools) + len(s.L) + len(s.SQ)


if __name__ == '__main__':
    p = build()
    finish(p.s, p.img)
    os.makedirs(os.path.join(B, 'comp'), exist_ok=True)
    out = os.path.join(B, 'comp', 'pixel_11_pro_xl.comp')
    n = save_single(p.s, out)
    print('tools', n, out, os.path.getsize(out))
