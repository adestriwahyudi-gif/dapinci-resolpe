# gaya.py - "Glyph Dot Matrix" style kit for Video 2 (Nothing Phone (4a) Pro): black dot-grid stage + HUD, the 3D phone
# (front/back/sides, raised camera island whose 137-LED matrix really lights up), dot-matrix captions revealed column by
# column like an LED board, live numbers seen through a dot screen, LED flash cuts, red dot-wipe transitions.
# Scene scripts (adegan.py) only describe what happens.
import math
from k2d import *
from PIL import Image as _PI

WHITE = (0.949, 0.949, 0.933); RED = (0.843, 0.098, 0.129); GREY = (0.55, 0.55, 0.55); BLK = (0.04, 0.04, 0.043)
SIDES = ('np_frame.png', 'np_side_l.png', 'np_side_r.png', 'np_top.png', 'np_bottom.png')


def _hp(back):
    return HP(76.62, 163.66, 7.95, 11, 'np_front.png', back, *SIDES)


HPA = _hp('np_back_anon.png')         # no name on the back until scene 15 (identity reveal)
HPL = _hp('np_back.png')
SCR_C = (0.5, 0.5)                    # screen centre on the front texture (equal bezels)
IS_X, IS_Y, IS_W, IS_H = 60, 36, 880, 632
MXC = (657 / 880.0, 1 - 236 / 632.0)  # matrix centre inside the island texture (Fusion coords)
ISL_H_MM = 1.5                        # island height above the back


def tsize(fn):
    return _PI.open(TEX + fn).size


# ----------------------------------------------------------------- body-local landmarks (scene units)
def loc_front(x, y, hp=HPA):
    lx, ly = hp.tex_px(x, y); return (lx, ly, hp.TT / 2)


def loc_back(x, y, hp=HPA, island=False):
    """back texture pixel -> body-local point (island=True: on top of the raised island)"""
    lx, ly = hp.tex_px(x, y); z = -hp.TT / 2 - (ISL_H_MM * hp.k if island else 0)
    return (-lx, ly, z)


MATRIX_PX = (IS_X + 657, IS_Y + 236)      # matrix centre on the back texture
PERI_PX = (IS_X + 274, IS_Y + 440)        # periscope pill centre
MAIN_PX = (IS_X + 206, IS_Y + 176)        # main camera


def rotm(rx, ry, rz):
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
    if not isinstance(keys, list): return keys
    keys = sorted(keys, key=lambda k: k[0])
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / float(max(t1 - t0, 1e-3)); k = k * k * (3 - 2 * k)
            if isinstance(a, tuple): return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))
            return a + (b - a) * k
    return keys[-1][1]


def led_steps(expr, n):
    """quantise a 0..1 ramp into n LED steps"""
    return steps(expr, n)


class Pg:
    """one scene of Video 2"""
    def __init__(self, k, logo=False, hud=True, base='bg.png', tense=False):
        s = scene(k); self.s = s; self.c = s.c; self.k = k; self.N = s.n
        self.hp = HPL if logo else HPA
        self.cams = {}; self.hud = hud
        c = self.c; c.g('Latar_Titik')
        self.img = s.loader('L_Latar', base)
        if tense: self.tone()
        if hud:
            c.g('HUD'); self.img = s.layer(self.img, 'HUD', 'hud_%02d.png' % k, center=(0.5, py(110)))

    # ---------------- timing
    def w(self, txt, occ=1, end=False):
        return self.s.w(txt, occ, end)

    def sfx(self, key, f, rel=-8, maxdur=None, offset=None):
        self.s.sfx(key, f, rel, maxdur, offset)

    # ---------------- 2D layers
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

    def blinkin(self, name, tex, center, t0, t1=None, size=1.0, grp=None, angle=None):
        """LED style appearance: on 2 frames, off 1, on (and the reverse at t1)"""
        e = 'iif(time<%s,0,iif(time<%s,1,iif(time<%s,0.2,1)))' % (num(t0), num(t0 + 2), num(t0 + 3))
        if t1 is not None: e = '(%s*iif(time>=%s,0,iif(time>=%s,0.3,1)))' % (e, num(t1), num(t1 - 1))
        return self.lay(name, tex, center=center, size=size, blend=e, angle=angle, grp=grp or name)

    def scan(self, name, tex, x, top, t0, t1=None, size=1.0, d=10, cols=None, grp=None, blend=None):
        """LED board reveal: tex shown column by column from its left edge (pixel x, top edge pixel `top`) over d frames"""
        c = self.c; c.g(grp or name); w, h = tsize(tex)
        n = cols or max(6, int(w / 30))
        fr = 'max(0.002,%s)' % led_steps('min(max((time-%s)/%s,0),1)' % (num(t0), num(d)), n)
        L = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Kolom', {'Input': Conn(L), 'XSize': Expr('(%s*%d)' % (fr, w)), 'YSize': h})
        cen = P('((%s+%s*%s)/%d)' % (num(x), fr, num(w * size / 2.0), W), num(py(top + h * size / 2.0)))
        bl = on(t0, t1) if blend is None else '(%s*%s)' % (on(t0, t1), blend)
        self.img = place(self.s, self.img, name, cr, center=cen, size=size, blend=bl)
        return self.img

    def cap(self, j, t0, t1=None, bottom=1800, x=56):
        """caption j of this scene (small label + dot-matrix keyword), LED column reveal, bottom-left"""
        fn = 'a%02d_cap%d.png' % (self.k, j); w, h = tsize(fn)
        self.scan('Cap%d' % j, fn, x, bottom - h, t0, t1, d=9, grp='Caption_%d' % j)
        self.sfx('click5', t0, -18)
        return self.img

    def live(self, name, center, size, expr, color=WHITE, blend=None, font='Arial', style='Bold', anchor=0, grp=None):
        self.img = live(self.s, self.img, grp or name, name, center, size, expr, color=color, font=font, style=style, blend=blend, anchor=anchor)
        return self.img

    def dotlive(self, name, center, size, exprs, color=WHITE, blend=None, pitch=12, grp=None, anchor=0):
        """live text seen through a dot screen (LED look): exprs = [(text_expr, blend_expr_or_None)] on one black
        canvas -> Multiply dot grid -> Screen onto the image"""
        c = self.c; c.g(grp or name)
        cv = bg(c, name + 'Hitam', W, H, color=(0, 0, 0))
        for i, (ex_, bl) in enumerate(exprs):
            t = text(c, name + 'T%d' % i, '', W, H, center=center if not isinstance(center, str) else (0.5, 0.5), size=size, color=color,
                     expr=ex_, font='Arial', style='Bold', anchor=anchor)
            if isinstance(center, str): c.set(t, 'Center', Expr(center, (0.5, 0.5)))
            cv = merge(c, name + 'TM%d' % i, cv, t)
            if bl is not None: c.set(cv, 'Blend', Expr(bl))
        dg = self.s.loader('L_' + name + 'Titik', 'dg%d.png' % pitch)
        m = merge(c, name + 'Kali', cv, dg, apply='Multiply')
        self.img = merge(c, name + 'Layar', self.img, m, apply='Screen')
        if blend is not None: c.set(self.img, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
        return self.img

    def dotcount(self, name, center, size, v_expr, suffix='', prefix='', color=WHITE, blend=None, pitch=12, grp=None, anchor=0):
        """counting number in dots; Indonesian thousands dot from 1000 up (two Text+ switched by Blend)"""
        lo = 'iif(floor(%s)<1000,1,0)' % v_expr; hi = 'iif(floor(%s)>=1000,1,0)' % v_expr
        return self.dotlive(name, center, size, [(numfmt(v_expr, suffix=suffix, prefix=prefix), lo),
                                                 (numfmt(v_expr, thousands=True, suffix=suffix, prefix=prefix), hi)],
                            color=color, blend=blend, pitch=pitch, grp=grp, anchor=anchor)

    def needle(self, name, tex, center, size, angle, pivot, blend=None, grp=None):
        c = self.c; c.g(grp or name); L = self.s.loader('L_' + name, tex)
        xf = c.add('Transform', name + 'Putar', {'Input': Conn(L), 'Pivot': pivot, 'Angle': Expr(angle) if isinstance(angle, str) else angle})
        self.img = place(self.s, self.img, name, xf, center=center, size=size, blend=blend)
        return self.img

    def fill(self, name, tex, w, h, frac, center, size, blend=None, grp=None):
        """tex (w x h) shown only up to `frac` (0..1 expression) of its height, rising from the bottom"""
        c = self.c; c.g(grp or name); L = self.s.loader('L_' + name, tex)
        cr = clip(self.s, name, w, h, L, P('0.5', '(-0.5+%s)' % frac))
        self.img = place(self.s, self.img, name + 'Isi', cr, center=center, size=size, blend=blend)
        return self.img

    def frames(self, name, pattern, items, center=(0.5, 0.5), size=None, grp=None, hold_last=True, blend=None):
        """PNG frame switching (LED steps): items [(t, index)] -> pattern % index shown from t to the next item"""
        c = self.c; c.g(grp or name)
        for i, (t, k) in enumerate(items):
            t1 = items[i + 1][0] if i + 1 < len(items) else None
            bl = on(t, t1 if (t1 is not None or not hold_last) else None)
            if blend is not None: bl = '(%s*%s)' % (bl, blend)
            self.img = self.s.layer(self.img, '%s%d' % (name, i), pattern % k, center=center, size=size, blend=bl)
        return self.img

    def tone(self, grp='Nada_Kekurangan'):
        """weaknesses part: red edge glow"""
        self.c.g(grp); self.img = self.s.layer(self.img, grp + 'Merah', 'red_vig.png', blend=0.85)
        return self.img

    def line(self, name, p0, p1, t0, d=8, tex='line_w.png', thick=1.0, t1=None, grp=None):
        """straight line from pixel p0 to p1 drawn over d frames (grows from p0)"""
        c = self.c; c.g(grp or name)
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); ang = -math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        fr = 'max(0.002,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        Ld = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Pjg', {'Input': Conn(Ld), 'XSize': Expr('(%s*1000)' % fr), 'YSize': 8})
        cx = '(%s+%s*%s)/%d' % (num(p0[0]), fr, num((p1[0] - p0[0]) / 2.0), W)
        cy = '1-(%s+%s*%s)/%d' % (num(p0[1]), fr, num((p1[1] - p0[1]) / 2.0), H)
        m = place(self.s, self.img, name, cr, center=P(cx, cy), size=L / 1000.0, blend=on(t0, t1), angle=ang)
        if thick != 1.0: pass
        self.img = m
        return m

    # ---------------- phone screen + glyph matrix
    def screen(self, name, items, grp=None):
        """items [(t_start, tex)]: screen texture switching at hard cuts"""
        s = self.s; c = self.c; c.g(grp or name)
        img = s.loader('L_' + name + '0', items[0][1])
        for i, (t, tex) in enumerate(items[1:], 1):
            nxt = items[i + 1][0] if i + 1 < len(items) else None
            img = s.layer(img, '%s%d' % (name, i), tex, blend=on(t, nxt))
        return img

    def on_screen(self, scr, name, tex, center=(0.5, 0.5), size=None, blend=None, grp=None):
        if grp: self.c.g(grp)
        return self.s.layer(scr, name, tex, center=center, size=size, blend=blend)

    def glyph(self, name, items, grp=None):
        """island cap texture with the LED matrix: items [(t0, t1 or None, pattern[, blend_expr])] -> mx_<pattern>.png"""
        s = self.s; c = self.c; c.g(grp or name)
        img = s.loader('L_' + name + 'Pulau', 'np_island.png')
        for i, it in enumerate(items):
            t0, t1, p = it[:3]
            bl = on(t0, t1) if len(it) < 4 else '(%s*%s)' % (on(t0, t1), it[3])
            img = s.layer(img, '%s_%s%d' % (name, p, i), 'mx_%s.png' % p, center=MXC, blend=bl)
        return img

    def island(self, name, cap, hp):
        """raised camera island on the back: 4 rim layers + cap (all facing -Z like the back plane)"""
        c = self.c; c.g(name + '_Pulau')
        lx, ly = hp.tex_px(IS_X + IS_W / 2.0, IS_Y + IS_H / 2.0)
        w = IS_W / 1000.0 * hp.PW; h = IS_H / 1000.0 * hp.PW; hh = ISL_H_MM * hp.k; z0 = -hp.TT / 2
        Lr = self.s.loader('L_' + name + 'Rim', 'np_island_rim.png'); out = []
        for k in range(4):
            out.append(plane(c, name + 'IsR%d' % k, w, h, pos=(-lx, ly, z0 - hh * (k + 1) / 5.0), rot=(0, 180, 0), img=Lr))
        out.append(plane(c, name + 'IsCap', w, h, pos=(-lx, ly, z0 - hh), rot=(0, 180, 0), img=cap))
        return out

    def phone(self, name='HP', screen=None, pos=None, rot=None, scale=None, hp=None, glyph=None, back=None):
        s = self.s; c = self.c; hp = hp or self.hp
        c.g(name + '_Layar')
        Lf = s.loader('L_' + name + 'Depan', hp.front)
        front = merge(c, name + 'LayarM', Lf, screen, center=SCR_C) if screen is not None else Lf
        front = s.layer(front, name + 'Kaca', 'np_glass.png')
        cap = glyph if glyph is not None else s.loader('L_' + name + 'PulauMati', 'np_island.png')
        isl = self.island(name, cap, hp)
        b = body(s, hp, name, front=front, back=back, extra_back=isl)
        c.g(name)
        return move(s, b, pos=pos, rot=rot, scale=scale, name=name + 'Gerak')

    def cam(self, pos, tgt, flen=35, name='Kamera_3D'):
        self.cams[name] = (pos, tgt, flen)
        return cam(self.s, pos, tgt, flen=flen, grp=name)

    def at(self, pt, t, name='Kamera_3D'):
        pos, tgt, flen = self.cams[name]
        return proj(keyat(pos, t), keyat(tgt, t), pt, flen)

    def atpx(self, pt, t, name='Kamera_3D'):
        x, y = self.at(pt, t, name); return (x * W, (1 - y) * H)

    def pxsize(self, L, z, flen=35):
        return L / (2.0 * z * TH35 * 35.0 / flen) * H

    def render(self, nodes, cm, name='R3D', halo=0.10, blend=None, refl=None, scrim=True):
        """3D render merged onto the stage; halo = faint white glow behind (separation on black);
        refl = (floor_y, strength): mirrored copy below; scrim = dark top/bottom bands over the render so counters and
        captions stay readable on the white phone (HUD drawn again above it)"""
        s = self.s; c = self.c
        g = 'Render_3D' if name == 'R3D' else 'Render_' + name
        r = render(s, name, nodes, cm, grp=g)
        if refl:
            c.g('Pantulan_' + name)
            ri, bl = mirror(s, name, refl[2] if len(refl) > 2 else nodes[0], refl[0], blend=refl[1], cm=cm)
            m = merge(c, name + 'PantulM', self.img, ri, blend=bl); self.img = m
        if halo:
            c.g('Cahaya_' + name)
            k = bc(c, name + 'HaloK', r, gain=0.0, bright=1.0)
            bl = blur(c, name + 'HaloBlur', k, 60)
            m = merge(c, name + 'HaloM', self.img, bl, blend=halo)
            if blend is not None: c.set(m, 'Blend', Expr('(%s*%s)' % (num(halo), blend)))
            self.img = m
        c.g(g)
        self.img = merge(c, name + 'M', self.img, r)
        if blend is not None: c.set(self.img, 'Blend', Expr(blend))
        if scrim:
            c.g('Scrim_Teks'); self.img = self.s.layer(self.img, name + 'Scrim', 'scrim.png')
            if self.hud: self.img = self.s.layer(self.img, name + 'HUD2', 'hud_%02d.png' % self.k, center=(0.5, py(110)))
        return r

    def sheen(self, rnode, t0, d=24, name='Kilau'):
        """light streak sweeping across the rendered phone only (render alpha as mask)"""
        c = self.c; c.g(name); L = self.s.loader('L_' + name, 's06_sheen.png')
        cx = slide(t0, d, -0.7, 1.7)
        m = merge(c, name + 'M', self.img, L, apply='Screen'); c.set(m, 'Center', Expr(P(cx, '0.5'), (0.5, 0.5)))
        c.set(m, 'EffectMask', Conn(rnode)); c.set(m, 'Blend', Expr('(%s*iif(time<%s,1,0))' % (on(t0), num(t0 + d))))
        self.img = m
        return m

    # ---------------- transitions
    def flash(self, t0, strength=0.8, grp='Kedip_LED', sound=True):
        """LED flash cut: bright dot grid for 2 frames"""
        self.c.g(grp)
        self.img = self.s.layer(self.img, grp + '%d' % t0, 'flash_dots.png', blend='(%s*%s)' % (num(strength), on(t0, t0 + 2)))
        if sound: self.sfx('glitch1', t0, -16)
        return self.img

    def dw_out(self, t0, grp='Dot_Wipe_Keluar'):
        """red dots grow over 8 frames from t0 until the frame is solid red (stays red after)"""
        self.c.g(grp)
        for k in range(8):
            bl = on(t0 + k, t0 + k + 1) if k < 7 else on(t0 + 7)
            self.img = self.s.layer(self.img, 'DwOut%d' % k, 'dw_%02d.png' % k, blend=bl)
        self.sfx('wh5', t0 - 3, -10)
        return self.img

    def dw_in(self, grp='Dot_Wipe_Masuk'):
        """scene starts solid red, the red dots shrink away over 8 frames"""
        self.c.g(grp)
        for k in range(8):
            self.img = self.s.layer(self.img, 'DwIn%d' % k, 'dw_%02d.png' % (7 - k), blend=on(k, k + 1))
        return self.img

    def done(self):
        finish(self.s, self.img)
        return save_scene(self.s)
