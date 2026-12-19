# gaya.py - "Halaman E-Ink" style kit for Video 1 (Minimal Phone): paper page + Swiss grid + page header, the 3D phone
# (front/back/sides) with its e-ink screen content and a soft drop shadow, e-ink style captions (inverted refresh frame
# first), e-ink full refresh flicker, 3D page turn transition. Scene scripts (adegan.py) only describe what happens.
import math
from k2d import *
from PIL import Image as _PI

INK = (0.086, 0.086, 0.086); PAPER = (0.933, 0.922, 0.89); ORANGE = (0.898, 0.325, 0.102); GREY = (0.54, 0.533, 0.514)
SIDES = ('mp_frame.png', 'mp_side_l.png', 'mp_side_r.png', 'mp_top.png', 'mp_bottom.png')


def _hp(front, back):
    return HP(79, 144, 8.6, 8, front, back, *SIDES)


HPA = _hp('mp_front_anon.png', 'mp_back_anon.png')     # logo hidden until scene 14 (identity reveal)
HPL = _hp('mp_front.png', 'mp_back.png')
SCR_C = (0.5005, 0.6319)                               # e-ink screen centre on the 1000x1823 front texture
SW, SH = 829, 1106
TW_, TH_ = 1000, 1823.0


def tsize(fn):
    return _PI.open(TEX + fn).size


# ----------------------------------------------------------------- body-local landmarks (scene units)
def loc_front(x, y, hp=HPA):
    """front texture pixel -> body-local point on the front face"""
    lx, ly = hp.tex_px(x, y); return (lx, ly, hp.TT / 2)


def loc_back(x, y, hp=HPA):
    """back texture pixel -> body-local point on the back face (texture reads correctly from behind)"""
    lx, ly = hp.tex_px(x, y); return (-lx, ly, -hp.TT / 2)


def key_xy(r, i):
    """front texture pixel centre of key i in row r (rows 0-2 = 10/10/10 keys, row 3 = bottom row start)"""
    return (52 + i * 89.6 + 39.8, 1352 + r * 100 + 41)


def rotm(rx, ry, rz):
    """Fusion Transform3D rotation (order XYZ: X applied first)"""
    import numpy as np
    a, b, g = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])
    return Z @ Y @ X


def world(pt, rot=(0, 0, 0), pos=(0, 0, 0), scale=1.0):
    import numpy as np
    v = rotm(*rot) @ (np.array(pt, float) * scale) + np.array(pos, float)
    return tuple(float(x) for x in v)


def keyat(keys, t):
    """value of eased [(frame, value)] keys (numbers or tuples) at frame t (same smoothstep as ease_expr)"""
    if not isinstance(keys, list): return keys
    keys = sorted(keys, key=lambda k: k[0])
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / float(max(t1 - t0, 1e-3)); k = k * k * (3 - 2 * k)
            if isinstance(a, tuple): return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))
            return a + (b - a) * k
    return keys[-1][1]


# ----------------------------------------------------------------- expressions
def flick_in(t0):
    """e-ink partial refresh: on 2 frames, almost off 1 frame, then on"""
    return 'iif(time<%s,0,iif(time<%s,1,iif(time<%s,0.15,1)))' % (num(t0), num(t0 + 2), num(t0 + 3))


def flick(t0, t1=None):
    e = flick_in(t0)
    if t1 is None: return e
    return '(%s*iif(time>=%s,0,iif(time>=%s,0.25,1)))' % (e, num(t1), num(t1 - 1))


def chop(expr, fps=10):
    """e-ink choppy motion: replace `time` in an expression by time quantised to `fps`"""
    q = 30 // fps
    return expr.replace('time', '(floor(time/%d)*%d)' % (q, q))


class Pg:
    """one page (scene) of Video 1"""
    def __init__(self, k, logo=False, header=True, base=None):
        s = scene(k); self.s = s; self.c = s.c; self.k = k; self.N = s.n
        self.hp = HPL if logo else HPA
        self.cams = {}
        c = self.c; c.g('Kertas_Latar')
        self.img = s.loader('L_Kertas', base or 'paper.png')
        if base is None:
            self.img = s.layer(self.img, 'GridSwiss', 'grid.png', blend=0.6)
        if header:
            c.g('Header_Halaman'); self.img = s.layer(self.img, 'Header', 'hdr_%02d.png' % k, center=(0.5, py(104)))

    # ---------------- timing
    def w(self, txt, occ=1, end=False):
        return self.s.w(txt, occ, end)

    def sfx(self, key, f, rel=-8, maxdur=None, offset=None):
        self.s.sfx(key, f, rel, maxdur, offset)

    # ---------------- 2D layers (all update self.img)
    def lay(self, name, tex, center=(0.5, 0.5), size=None, blend=None, angle=None, grp=None, apply=None):
        if grp: self.c.g(grp)
        self.img = self.s.layer(self.img, name, tex, center=center, size=size, blend=blend, angle=angle, apply=apply)
        return self.img

    def pop(self, name, tex, center, t0, t1=None, size=1.0, grp=None, angle=None, dur=8):
        self.img = pop(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, angle=angle, dur=dur)
        return self.img

    def fade(self, name, tex, center, t0, t1=None, size=1.0, dx=0.0, dy=0.0, grp=None, d=6, blend=1.0, angle=None):
        self.img = fadein(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, d=d, dx=dx, dy=dy, blend=blend, angle=angle)
        return self.img

    def ink(self, name, tex, center, t0, t1=None, size=1.0, grp=None, angle=None):
        """e-ink style appearance (refresh flicker in/out)"""
        return self.lay(name, tex, center=center, size=size, blend=flick(t0, t1), angle=angle, grp=grp or name)

    def cap(self, j, t0, t1=None, y=1600, x=62):
        """caption j of this scene: inverted refresh frame, blank, then the caption (bottom left)"""
        fn = 'a%02d_cap%d.png' % (self.k, j); w, h = tsize(fn)
        cen = (px(x + w / 2.0), py(y))
        g = 'Caption_%d' % j; self.c.g(g)
        t1x = '' if t1 is None else '*iif(time<%s,1,0)' % num(t1 - 1)
        self.img = self.s.layer(self.img, 'Cap%dInv' % j, fn.replace('.png', '_inv.png'), center=cen,
                                blend='(%s%s)' % (on(t0, t0 + 2), '' if t1 is None else '+' + on(t1 - 1, t1)))
        self.img = self.s.layer(self.img, 'Cap%d' % j, fn, center=cen, blend='(%s%s)' % (on(t0 + 3), t1x))
        self.sfx('click5', t0, -16)
        return self.img

    def live(self, name, center, size, expr, color=INK, blend=None, font='Arial', style='Bold', anchor=0, grp=None):
        self.img = live(self.s, self.img, grp or name, name, center, size, expr, color=color, font=font, style=style, blend=blend, anchor=anchor)
        return self.img

    def count(self, name, center, size, v_expr, suffix='', prefix='', color=INK, blend='1', grp=None):
        """live counting number with Indonesian thousands dot: one Text+ below 1000, another from 1000 up"""
        g = grp or name
        lo = '(%s*iif(floor(%s)<1000,1,0))' % (blend, v_expr); hi = '(%s*iif(floor(%s)>=1000,1,0))' % (blend, v_expr)
        self.live(name + 'Kecil', center, size, numfmt(v_expr, suffix=suffix, prefix=prefix), color=color, blend=lo, grp=g)
        return self.live(name + 'Ribu', center, size, numfmt(v_expr, thousands=True, suffix=suffix, prefix=prefix), color=color, blend=hi, grp=g)

    def needle(self, name, tex, center, size, angle, pivot, blend=None, grp=None):
        """PNG rotated around `pivot` (its own 0..1 coords, e.g. a gauge needle base) then placed at center"""
        c = self.c; c.g(grp or name); L = self.s.loader('L_' + name, tex)
        xf = c.add('Transform', name + 'Putar', {'Input': Conn(L), 'Pivot': pivot, 'Angle': Expr(angle) if isinstance(angle, str) else angle})
        self.img = place(self.s, self.img, name, xf, center=center, size=size, blend=blend)
        return self.img

    def fill(self, name, tex, w, h, frac, center, size, blend=None, grp=None, down=False):
        """tex (w x h) shown only up to `frac` (0..1 expression) of its height, rising from the bottom (clip canvas)"""
        c = self.c; c.g(grp or name); L = self.s.loader('L_' + name, tex)
        cr = clip(self.s, name, w, h, L, P('0.5', '(-0.5+%s)' % frac))
        self.img = place(self.s, self.img, name + 'Isi', cr, center=center, size=size, blend=blend)
        return self.img

    def reveal_down(self, name, tex, w, h, frac, x, top, size, blend=None, grp=None):
        """tex shown from its top edge down to `frac` (0..1) of its height, top edge fixed at pixel row `top`
        (receipt being printed): Crop keeps the top part, the merge centre follows the growing height"""
        c = self.c; c.g(grp or name); L = self.s.loader('L_' + name, tex)
        f = 'max(0.002,%s)' % frac
        cr = c.add('Crop', name + 'Crop', {'Input': Conn(L), 'XSize': w, 'YSize': Expr('(%s*%d)' % (f, h)),
                                            'YOffset': Expr('((1-%s)*%d)' % (f, h))})
        cen = P(num(x), '(1-(%s+%s*%s)/%d)' % (num(top), f, num(h * size / 2.0), H))
        self.img = place(self.s, self.img, name, cr, center=cen, size=size, blend=blend)
        return self.img

    def tone(self, color=(0.88, 0.87, 0.85), grp='Nada_Tegang'):
        """darker paper for the weaknesses part (multiply)"""
        c = self.c; c.g(grp); n = bg(c, grp + 'Warna', W, H, color=color)
        self.img = merge(c, grp + 'M', self.img, n, apply='Multiply')
        return self.img

    # ---------------- screen content (829 x 1106 images)
    def screen(self, name, items, ghost=0.0, grp=None):
        """items [(t_start, tex)]: screen texture switching at hard cuts (e-ink). ghost: old frame stays visible."""
        s = self.s; c = self.c; c.g(grp or name)
        img = s.loader('L_' + name + '0', items[0][1])
        for i, (t, tex) in enumerate(items[1:], 1):
            nxt = items[i + 2][0] if i + 2 < len(items) else None
            bl = on(t, nxt)
            if ghost:
                t_end = items[i + 1][0] if i + 1 < len(items) else t + 6
                bl = '(%s*iif(time<%s,%s,1))' % (bl, num(t_end), num(1 - ghost))
            img = s.layer(img, '%s%d' % (name, i), tex, blend=bl)
        return img

    def on_screen(self, scr, name, tex, center=(0.5, 0.5), size=None, blend=None, grp=None):
        """2D layer composited INTO the screen texture (moves with the 3D phone). center in screen coords."""
        if grp: self.c.g(grp)
        return self.s.layer(scr, name, tex, center=center, size=size, blend=blend)

    # ---------------- 3D phone
    def phone(self, name='HP', screen=None, pos=None, rot=None, scale=None, hp=None, extra_front=None, extra_back=None, back=None):
        s = self.s; c = self.c; hp = hp or self.hp
        front = None
        if screen is not None:
            c.g(name + '_Layar')
            Lf = s.loader('L_' + name + 'Depan', hp.front)
            front = merge(c, name + 'LayarM', Lf, screen, center=SCR_C)
        b = body(s, hp, name, front=front, back=back, extra_front=extra_front, extra_back=extra_back)
        c.g(name)
        return move(s, b, pos=pos, rot=rot, scale=scale, name=name + 'Gerak')

    def cam(self, pos, tgt, flen=35, name='Kamera_3D'):
        self.cams[name] = (pos, tgt, flen)
        return cam(self.s, pos, tgt, flen=flen, grp=name)

    def at(self, pt, t, name='Kamera_3D'):
        """Fusion screen coords of world point pt at frame t (static helper for placing 2D labels)"""
        pos, tgt, flen = self.cams[name]
        return proj(keyat(pos, t), keyat(tgt, t), pt, flen)

    def pxsize(self, L, z, flen=35):
        """screen pixels covered by a world length L seen at distance z"""
        return L / (2.0 * z * TH35 * 35.0 / flen) * H

    def render(self, nodes, cm, name='R3D', shadow=0.42, off=(0.012, -0.018), soft=26, blend=None):
        s = self.s; c = self.c
        r = render(s, name, nodes, cm, grp='Render_3D' if name == 'R3D' else 'Render_' + name)
        if shadow:
            c.g('Bayangan_' + name)
            k = bc(c, name + 'ShK', r, gain=0.0)
            bl = blur(c, name + 'ShBlur', k, soft)
            tr = xform(c, name + 'ShGeser', bl, center=(0.5 + off[0], 0.5 + off[1]))
            m = merge(c, name + 'ShM', self.img, tr, blend=shadow)
            if blend is not None: c.set(m, 'Blend', Expr('(%s*%s)' % (num(shadow), blend)))
            self.img = m
        c.g('Render_3D' if name == 'R3D' else 'Render_' + name)
        self.img = merge(c, name + 'M', self.img, r)
        if blend is not None: c.set(self.img, 'Blend', Expr(blend))
        return r

    # ---------------- transitions
    def refresh(self, t0, grp='Refresh_EInk', strength=1.0):
        """full e-ink refresh: black 2 frames, noise 1 frame, white 1 frame"""
        s = self.s; c = self.c; c.g(grp)
        blk = bg(c, grp + 'Hitam', W, H, color=INK)
        m = merge(c, grp + 'HitamM', self.img, blk); c.set(m, 'Blend', Expr('(%s*%s)' % (num(strength), on(t0, t0 + 2))))
        m = s.layer(m, grp + 'Noise', 'refresh_noise.png', blend='(%s*0.85)' % on(t0 + 2, t0 + 3))
        wht = bg(c, grp + 'Putih', W, H, color=(0.97, 0.965, 0.95))
        m2 = merge(c, grp + 'PutihM', m, wht); c.set(m2, 'Blend', Expr('(0.7*%s)' % on(t0 + 3, t0 + 4)))
        self.img = m2
        self.sfx('glitch1', t0, -14)
        return m2

    def page_out(self, t0, d=14, nxt=None):
        """3D page turn at the end of the scene: the finished page lifts from its left edge and flips over, the next
        page (paper + grid + header nxt) is underneath. Starts at t0, takes d frames."""
        s = self.s; c = self.c; c.g('Balik_Halaman')
        D = 5.0; PHp = 2 * D * TH35; PWp = PHp * W / float(H)
        und = s.loader('L_PgBawah', 'paper.png')
        und = s.layer(und, 'PgBawahGrid', 'grid.png', blend=0.6)
        if nxt: und = s.layer(und, 'PgBawahHdr', 'hdr_%02d.png' % nxt, center=(0.5, py(104)))
        back = s.loader('L_PgBelakang', 'paper.png')
        pr = '%s' % sm('(time-%s)/%s' % (num(t0), num(d)))
        f = plane(c, 'PgDepan', PWp, PHp, pos=(PWp / 2, 0, 0), img=self.img)
        b = plane(c, 'PgBelakangP', PWp, PHp, pos=(PWp / 2, 0, -0.002), rot=(0, 180, 0), img=back)
        shade = '(1-0.28*sin(%s*3.14159))' % pr
        for p_ in (f, b):
            for ch in ('Red', 'Green', 'Blue'): c.set(p_, 'MtlStdInputs.Diffuse.Color.' + ch, Expr(shade))
        hinge = merge3d(c, 'PgEngsel', [f, b])
        xf = c.add('Transform3D', 'PgPutar', {'SceneInput': Conn(hinge), 'Transform3DOp.Translate.X': -PWp / 2,
                                               'Transform3DOp.Rotate.Y': Expr('(-178*%s)' % pr)})
        cm = camera(c, 'PgCam', 35, (0, 0, D), (0, 0, 0))
        r = render3d(c, 'PgRender', merge3d(c, 'PgScene', [xf, cm]), W, H)
        k = bc(c, 'PgShK', r, gain=0.0); bl = blur(c, 'PgShBlur', k, 30)
        u = merge(c, 'PgShM', und, bl, blend=0.35)
        u = merge(c, 'PgKomp', u, r)
        self.img = merge(c, 'PgSwitch', self.img, u); c.set(self.img, 'Blend', Expr(on(t0)))
        self.sfx('page', t0 - 2, -9)
        return self.img

    def done(self):
        finish(self.s, self.img)
        return save_scene(self.s)
