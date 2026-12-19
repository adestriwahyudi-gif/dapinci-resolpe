# gaya_pixel.py - "Cahaya Kontak" style kit for the Google Pixel 11 Pro cinematic Short: dark cinematic stage, the drawn
# 3D Pixel 11 Pro (front/back/sides + raised camera bar module), HiLight LED glow planes on the bar + a 2D bloom that
# follows the LED, leader-line labels (bold title + light sub-line: rule from the Blender cinematic analysis), captions
# with one accent keyword, Fluent 3D emoji props, live counters. Scene scripts (adegan_pixel.py) only describe what happens.
# Every node sits in a named Fusion group (adez), Renderer3D on the GPU (fgen.RENDERER3D), grading on the Color page.
import math, os
from k2d import *
from PIL import Image as _PI
import lupa as _lupa
import prep_pixel as PP

K = 3.0 / 152.7                                     # scene units per mm (phone height = 3 units)
CAP_Y = 1450                                        # caption centre (px from top): middle 60 %, above the Shorts UI
CAP_SIZE = 0.86
ACC = {'biru': (0.298, 0.553, 1.0), 'pink': (1.0, 0.373, 0.635), 'hijau': (0.239, 0.863, 0.518), 'kuning': (1.0, 0.788, 0.235),
       'ungu': (0.655, 0.482, 1.0), 'merah': (1.0, 0.302, 0.302), 'peach': (1.0, 0.698, 0.588), 'putih': (1.0, 1.0, 1.0)}


def mkhp(warna='canyon', logo=False):
    return HP(71.9, 152.7, 8.4, 9.5, 'pv_front_%s.png' % warna, 'pv_back_%s%s.png' % (warna, '' if logo else '_anon'),
              'pv_frame_%s.png' % warna, 'pv_side_l_%s.png' % warna, 'pv_side_r_%s.png' % warna, 'pv_top_%s.png' % warna,
              'pv_bottom_%s.png' % warna)


LATAR_W = os.environ.get('LATAR_WIN', TEXW[:-4] + 'latar/' if TEXW.endswith('tex/') else B + 'latar/')   # footage plates
HPA = mkhp('canyon')                                 # no G until scene 13 ("Ini Google Pixel 11 Pro")
SCR_C = (0.5, 0.5)                                   # screen centre on the front texture (symmetric bezel)
BAR_W, BAR_H, BAR_Z = PP.BAR_W * K, PP.BAR_H * K, PP.BAR_Z * K
BAR_TEX = (PP.TW / 2.0, PP.mm(PP.BAR_Y0 + PP.BAR_H / 2))                       # bar centre on the back texture (px)
FLASH_TEX = (PP.mm(PP.BAR_X0 + PP.FLASH[0]), BAR_TEX[1])
LENS_TEX = {k: (PP.mm(PP.BAR_X0 + x), BAR_TEX[1]) for k, x, r in PP.LENS}
OLD_FLASH_TEX = (PP.mm(PP.BAR_X0 + 53.0), PP.mm(PP.BAR_Y0 + PP.BAR_H / 2 - 3.7))   # previous generation (scene 5)
OLD_SENSOR_TEX = (PP.mm(PP.BAR_X0 + 53.0), PP.mm(PP.BAR_Y0 + PP.BAR_H / 2 + 3.9))
LED_SPAN = 16.0 * K                                  # hl_led_*.png covers 16 mm


def tsize(fn):
    return _PI.open(TEX + fn).size


def loc_back(x, y, hp=HPA, bar=False, lift=0.0):
    """back-texture pixel -> body-local point on the back (bar=True: on top of the raised bar)"""
    lx, ly = hp.tex_px(x, y); z = -hp.TT / 2 - (BAR_Z if bar else 0) - lift
    return (-lx, ly, z)


def loc_front(x, y, hp=HPA):
    lx, ly = hp.tex_px(x, y); return (lx, ly, hp.TT / 2)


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


_LR = _lupa.LuaRuntime()
_LENV = _LR.execute('local E = {}; for k,v in pairs(math) do E[k]=v end; '
                    'E.iif = function(c,a,b) if c and c ~= 0 then return a else return b end end; return E')
_LMK = _LR.eval('function(src, E) local f = load("return function(time) return " .. src .. " end", "e", "t", E); return f() end')
_LC = {}


def lua_at(expr, t):
    f = _LC.get(expr)
    if f is None: f = _LC[expr] = _LMK(expr, _LENV)
    return float(f(float(t)))


def keyat(keys, t):
    """value of a motion spec at frame t: number, expression string (Lua), or [(frame, value)] eased keys"""
    if isinstance(keys, str): return lua_at(keys, t)
    if not isinstance(keys, list): return keys
    keys = sorted(keys, key=lambda k: k[0])
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / float(max(t1 - t0, 1e-3)); k = k * k * (3 - 2 * k)
            if isinstance(a, tuple): return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))
            return a + (b - a) * k
    return keys[-1][1]


def vec_at(spec, t, default=(0, 0, 0)):
    if spec is None: return default
    return tuple(keyat(v, t) if v is not None else d for v, d in zip(spec, default))


def ease(t0, d):
    return sm('(time-%s)/%s' % (num(t0), num(max(d, 1))))


def frz(expr, tmax):
    import re as _re
    return _re.sub(r'\btime\b', 'min(time,%s)' % num(tmax), expr)


def lin_expr(keys):
    """piecewise LINEAR through [(frame, value)] (dense samples of a tracked point)"""
    keys = sorted(keys)
    s = num(keys[0][1])
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if abs(vb - va) < 1e-9: continue
        s += '+(%s)*%s' % (num(vb - va), clamp01('(time-%s)/%s' % (num(ta), num(max(tb - ta, 1e-3)))))
    return '(%s)' % s


def simplify(samples, tol):
    """drop samples that linear interpolation reproduces within tol (Douglas-Peucker on (t, v...))"""
    if len(samples) <= 2: return samples
    t0, v0 = samples[0]; t1, v1 = samples[-1]
    worst, wi = -1, -1
    for i in range(1, len(samples) - 1):
        t, v = samples[i]; k = (t - t0) / float(t1 - t0)
        err = max(abs(v[j] - (v0[j] + (v1[j] - v0[j]) * k)) for j in range(len(v)))
        if err > worst: worst, wi = err, i
    if worst <= tol: return [samples[0], samples[-1]]
    return simplify(samples[:wi + 1], tol)[:-1] + simplify(samples[wi:], tol)


class Px:
    """one scene of the Pixel 11 Pro Short"""
    def __init__(self, k, warna='canyon', logo=False, base='bg_gelap.png'):
        s = scene(k); self.s = s; self.c = s.c; self.k = k; self.N = s.n
        self.warna = warna; self.logo = logo
        self.cams = {}; self.poses = {}
        c = self.c; c.g('Latar_Panggung')
        self.img = s.loader('L_Latar', base)

    # ---------------- timing / sound
    def w(self, txt, occ=1, end=False):
        return self.s.w(txt, occ, end)

    def sfx(self, key, f, rel=-8, maxdur=None, offset=None):
        self.s.sfx(key, max(0, f), rel, maxdur, offset)

    # ---------------- 2D layers
    def lay(self, name, tex, center=(0.5, 0.5), size=None, blend=None, angle=None, grp=None, apply=None):
        if grp: self.c.g(grp)
        self.img = self.s.layer(self.img, name, tex, center=center, size=size, blend=blend, angle=angle, apply=apply)
        return self.img

    def pop(self, name, tex, center, t0, t1=None, size=1.0, grp=None, angle=None, dur=8, out=5):
        self.img = pop(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, angle=angle, dur=dur, out=out)
        return self.img

    def fade(self, name, tex, center, t0, t1=None, size=1.0, dx=0.0, dy=0.0, grp=None, d=6, blend=1.0, angle=None, apply=None):
        self.img = fadein(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, d=d, dx=dx, dy=dy, blend=blend,
                          angle=angle, apply=apply)
        return self.img

    def frames(self, name, pattern, items, center=(0.5, 0.5), size=None, grp=None, hold_last=True, blend=None, angle=None):
        c = self.c; c.g(grp or name)
        for i, (t, k) in enumerate(items):
            t1 = items[i + 1][0] if i + 1 < len(items) else None
            bl = on(t, t1 if (t1 is not None or not hold_last) else None)
            if blend is not None: bl = '(%s*%s)' % (bl, blend)
            self.img = self.s.layer(self.img, '%s%d' % (name, i), pattern % k, center=center, size=size, blend=bl, angle=angle)
        return self.img

    def needle(self, name, tex, center, size, angle, pivot=(0.5, 0.5), blend=None, grp=None):
        c = self.c; c.g(grp or name); L = self.s.loader('L_' + name, tex)
        xf = c.add('Transform', name + 'Putar', {'Input': Conn(L), 'Pivot': pivot, 'Angle': Expr(angle) if isinstance(angle, str) else angle})
        self.img = place(self.s, self.img, name, xf, center=center, size=size, blend=blend)
        return self.img

    def wipe_in(self, name, tex, center, size, t0, d, t1=None, grp=None, blend=None, vertical=False, upto=1.0, frac=None):
        """tex revealed left -> right (vertical=True: bottom -> top) over d frames, up to the fraction `upto` of the
        texture (center = where the WHOLE texture would sit). frac = own 0..1 expression instead of the eased ramp."""
        c = self.c; c.g(grp or name); w, h = tsize(tex)
        fr = 'max(0.002,%s)' % (frac if frac is not None else ('%s*%s' % (num(upto), sm('(time-%s)/%s' % (num(t0), num(d))))
                                                              if upto != 1.0 else sm('(time-%s)/%s' % (num(t0), num(d)))))
        L = self.s.loader('L_' + name, tex)
        if vertical:
            cr = c.add('Crop', name + 'Isi', {'Input': Conn(L), 'XSize': w, 'YSize': Expr('(%s*%d)' % (fr, h))})
            cy = '(%s-%s+%s*%s)' % (num(center[1]), num(h * size / 2.0 / H), fr, num(h * size / 2.0 / H))
            cen = P(num(center[0]), cy)
        else:
            cr = c.add('Crop', name + 'Isi', {'Input': Conn(L), 'XSize': Expr('(%s*%d)' % (fr, w)), 'YSize': h})
            cx = '(%s-%s+%s*%s)' % (num(center[0]), num(w * size / 2.0 / W), fr, num(w * size / 2.0 / W))
            cen = P(cx, num(center[1]))
        bl = on(t0, t1) if blend is None else '(%s*%s)' % (on(t0, t1), blend)
        self.img = place(self.s, self.img, name, cr, center=cen, size=size, blend=bl)
        return self.img

    def emoji(self, name, stem, center, t0, t1=None, size=0.5, angle=None, wob=0.0, dur=8, grp=None):
        """Fluent 3D emoji popping in; center = pixel (x, y) tuple or Point expression; wob = wobble (deg)"""
        a = angle
        if wob: a = '(%s+%s)' % (num(angle or 0), swing(t0, wob, 14, 0.5))
        cen = center if isinstance(center, str) else (px(center[0]), py(center[1]))
        return self.pop(name, 'em_%s.png' % stem, cen, t0, t1, size=size, angle=a, dur=dur, grp=grp or 'Emoji_' + name)

    def cap(self, j, t0, t1=None, y=None, size=None, fn=None, x=540):
        """caption j of this scene (white + accent keyword, baked outline + shadow): pops in, tiny drift up, fades out"""
        fn = fn or 'a%02d_cap%d.png' % (self.k, j)
        y = CAP_Y if y is None else y; size = CAP_SIZE if size is None else size
        nm = fn[:-4].replace('a%02d_' % self.k, '').capitalize()
        cen = P(num(px(x)), '(%s+%s*0.006)' % (num(py(y)), ease(t0, 40)))
        sz = '(%s*(0.72+0.28*%s))' % (num(size), pop_expr(t0, 7))
        bl = '(%s%s)' % (ease(t0, 3), '' if t1 is None else '*' + outk(t1, 4))
        self.lay('Teks_' + nm, fn, center=cen, size=sz, blend=bl, grp='Teks_Layar_%s' % nm)
        return self.img

    # ---------------- 3D phone
    def phone(self, name='HP', screen=None, pos=None, rot=None, scale=None, warna=None, logo=None, leds=(), bar='baru',
              opacity=None, chain=None):
        """body + raised camera bar + HiLight LED planes. leds = [(colour, opacity expr)]. chain = extra outer moves
        [(pos, rot)] (pivots: a fall around an edge). The motion is remembered for track()."""
        s = self.s; c = self.c; warna = warna or self.warna
        hp = mkhp(warna, self.logo if logo is None else logo)
        c.g(name + '_Layar')
        Lf = s.loader('L_' + name + 'Depan', hp.front)
        front = merge(c, name + 'LayarM', Lf, screen, center=SCR_C) if screen is not None else Lf
        front = s.layer(front, name + 'Kaca', 'pv_glass.png')
        c.g(name + '_Camera_Bar')
        bp = self.bar_parts(name, hp, warna, bar)
        c.g(name + '_HiLight')
        lp = [self.led_plane(name, hp, col, op, i) for i, (col, op) in enumerate(leds)]
        b = body(s, hp, name, front=front, extra_back=bp + lp, opacity=opacity)
        c.g(name)
        node = move(s, b, pos=pos, rot=rot, scale=scale, name=name + 'Gerak')
        for i, (p2, r2) in enumerate(chain or []):
            node = move(s, node, pos=p2, rot=r2, name=name + 'Poros%d' % (i + 1))
        self.poses[name] = [(pos, rot, scale)] + [(p2, r2, None) for p2, r2 in (chain or [])]
        return node

    def bar_parts(self, name, hp, warna, bar='baru', layers=5):
        s = self.s; c = self.c
        cx, cy, _ = loc_back(*BAR_TEX, hp=hp)
        z0 = -hp.TT / 2
        Lr = s.loader('L_%sBarRim' % name, 'pv_bar_rim_%s.png' % warna)
        Lc = s.loader('L_%sBarCap' % name, ('pv_bar_lama_%s.png' if bar == 'lama' else 'pv_bar_%s.png') % warna)
        out = []
        for k in range(layers):
            z = z0 - BAR_Z * (k + 1) / float(layers + 1)
            out.append(plane(c, '%sBarR%d' % (name, k), BAR_W, BAR_H, pos=(cx, cy, z), rot=(0, 180, 0), img=Lr))
        out.append(plane(c, name + 'BarCapP', BAR_W, BAR_H, pos=(cx, cy, z0 - BAR_Z), rot=(0, 180, 0), img=Lc))
        return out

    def led_plane(self, name, hp, col, op, i=0):
        s = self.s; c = self.c
        x, y, z = loc_back(*FLASH_TEX, hp=hp, bar=True, lift=0.004 + 0.0015 * i)
        L = s.loader('L_%sLed_%s' % (name, col), 'hl_led_%s.png' % col)
        p_ = plane(c, '%sLed_%s' % (name, col), LED_SPAN, LED_SPAN, pos=(x, y, z), rot=(0, 180, 0), img=L)
        c.set(p_, 'MtlStdInputs.Diffuse.Opacity', Expr(op) if isinstance(op, str) else op)
        return p_

    def wpt(self, name, pt, t):
        """world position of body-local point pt of phone `name` at frame t"""
        v = pt
        for pos, rot, scale in self.poses[name]:
            sc = keyat(scale, t) if scale is not None else 1.0
            v = world(v, vec_at(rot, t), vec_at(pos, t), sc)
        return v

    def facing(self, name, t, side=-1, cam='Kamera_3D'):
        """cosine between the back (side=-1) or front (side=1) normal of phone `name` and the direction to the camera"""
        import numpy as np
        o = np.array(self.wpt(name, (0, 0, 0), t)); n = np.array(self.wpt(name, (0, 0, side * 1.0), t)) - o
        v = np.array(keyat(self.cams[cam][0], t), float) - o
        return float(n @ v / (np.linalg.norm(n) * np.linalg.norm(v)))

    def vis(self, name, t0=0, t1=None, side=-1, k=3.0):
        """0..1 expression: how much the back (front) of phone `name` faces the camera (fades 2D glows on the far side)"""
        t1 = self.N if t1 is None else t1
        return self.track_num(lambda t: min(max(self.facing(name, t, side) * k, 0.0), 1.0), t0, t1, tol=0.01)

    # ---------------- camera / projection
    def cam(self, pos, tgt, flen=35, name='Kamera_3D'):
        self.cams[name] = (pos, tgt, flen)
        return cam(self.s, pos, tgt, flen=flen, grp=name)

    def at(self, pt, t, name='Kamera_3D'):
        pos, tgt, flen = self.cams[name]
        return proj(keyat(pos, t), keyat(tgt, t), pt, flen)

    def atpx(self, pt, t, name='Kamera_3D'):
        x, y = self.at(pt, t, name); return (x * W, (1 - y) * H)

    def depth(self, pt, t, name='Kamera_3D'):
        import numpy as np
        pos, tgt, flen = self.cams[name]
        p_, g = np.array(keyat(pos, t), float), np.array(keyat(tgt, t), float)
        f = g - p_; f /= np.linalg.norm(f)
        return float((np.array(pt, float) - p_) @ f), TH35 * 35.0 / flen

    def mm_px(self, pt, t, mm_, name='Kamera_3D'):
        """on-screen pixels of a length of mm_ millimetres facing the camera at world point pt"""
        z, th = self.depth(pt, t, name)
        return mm_ * K / (z * th) * 960.0

    def track_xy(self, fn, t0, t1, step=2, tol=0.0006):
        """(x_expr, y_expr) following fn(t) -> (x, y) Fusion coords, sampled densely and simplified"""
        ts = list(range(int(t0), int(t1) + 1, step))
        if ts[-1] != int(t1): ts.append(int(t1))
        smp = simplify([(t, fn(t)) for t in ts], tol)
        if len(smp) == 1 or all(abs(a - b) < 1e-6 for a, b in zip(smp[0][1], smp[-1][1])) and len(smp) == 2:
            return num(smp[0][1][0]), num(smp[0][1][1])
        return lin_expr([(t, v[0]) for t, v in smp]), lin_expr([(t, v[1]) for t, v in smp])

    def track(self, fn, t0, t1, step=2, tol=0.0006):
        """Point expression following fn(t) -> (x, y) Fusion coords"""
        return P(*self.track_xy(fn, t0, t1, step, tol))

    def track_num(self, fn, t0, t1, step=2, tol=0.002):
        ts = list(range(int(t0), int(t1) + 1, step))
        if ts[-1] != int(t1): ts.append(int(t1))
        smp = simplify([(t, (fn(t),)) for t in ts], tol)
        if len(smp) == 2 and abs(smp[0][1][0] - smp[1][1][0]) < 1e-6: return num(smp[0][1][0])
        return lin_expr([(t, v[0]) for t, v in smp])

    def follow_xy(self, name, pt, t0=0, t1=None, dx=0, dy=0):
        """(x_expr, y_expr) of a body-local point of phone `name` on screen (+ pixel offset, dy > 0 = down)"""
        t1 = self.N if t1 is None else t1
        return self.track_xy(lambda t: (self.at(self.wpt(name, pt, t), t)[0] + dx / float(W),
                                        self.at(self.wpt(name, pt, t), t)[1] - dy / float(H)), t0, t1)

    def follow(self, name, pt, t0=0, t1=None, dx=0, dy=0):
        """Point expression of a body-local point of phone `name` on screen (+ pixel offset)"""
        return P(*self.follow_xy(name, pt, t0, t1, dx, dy))

    # ---------------- light
    def bloom(self, name, phone, col, op, t0=0, t1=None, mm_=34.0, pt=None, grp=None, tex=None):
        """2D glow sprite (hl_soft_<col>) on the LED of `phone`, size from the camera distance, Screen blend"""
        t1 = self.N if t1 is None else t1
        pt = pt or loc_back(*FLASH_TEX, bar=True)
        tex = tex or 'hl_soft_%s.png' % col; tw = tsize(tex)[0]
        cen = self.follow(phone, pt, t0, t1)
        sz = self.track_num(lambda t: self.mm_px(self.wpt(phone, pt, t), t, mm_) / tw, t0, t1)
        self.lay('Bloom_%s_%s' % (name, col), tex, center=cen, size=sz, blend=op, apply='Screen', grp=grp or 'Cahaya_HiLight')
        return self.img

    def pool(self, name, col, op, center_px, size, grp=None):
        """coloured light pool on the table (2D, Screen)"""
        return self.lay('Genangan_%s_%s' % (name, col), 'hl_pool_%s.png' % col, center=(px(center_px[0]), py(center_px[1])), size=size,
                        blend=op, apply='Screen', grp=grp or 'Genangan_Cahaya')

    def table(self, name='Meja', y=0.0, size=10.0, z=0.0, opacity=1.0):
        """dark glass table (3D plane at height y, soft edges); opacity < 1 lets the footage plate show through the glass"""
        c = self.c; c.g(name)
        L = self.s.loader('L_' + name, 'meja_pudar.png')
        return plane(c, name + 'P', size, size, pos=(0, y, z), rot=(-90, 0, 0), img=L, opacity=opacity)

    # ---------------- labels (leader line + dot + two-line label)
    def label(self, key, anchor, t0, t1=None, dx=160, dy=-120, size=1.0, grp=None, tex=None):
        """anchor: Point expression (follow()) or pixel tuple. The label sits at anchor + (dx, dy) px; the line grows from
        the dot to the label; the label fades/slides in. Label left edge at the line end when dx > 0, right edge when dx < 0."""
        c = self.c; g = grp or 'Label_' + key.capitalize(); c.g(g)
        tex = tex or 'lbl_%s.png' % key; lw, lh = tsize(tex)
        if isinstance(anchor, tuple): ax, ay = num(px(anchor[0])), num(py(anchor[1]))
        else:
            m = re.match(r'^Point\((.*)\)$', anchor); body_ = m.group(1)
            depth_, cut = 0, None
            for i, ch in enumerate(body_):
                depth_ += {'(': 1, ')': -1}.get(ch, 0)
                if ch == ',' and depth_ == 0: cut = i; break
            ax, ay = body_[:cut], body_[cut + 1:]
        L_ = math.hypot(dx, dy); ang = -math.degrees(math.atan2(dy, dx))
        fade_out = '' if t1 is None else '*' + outk(t1, 5)
        # dot
        self.img = self.s.layer(self.img, 'Titik_' + key, 'titik.png', center=P(ax, ay),
                                size='(0.42*%s%s)' % (pop_expr(t0, 6), fade_out), blend=on(t0, t1))
        # line (white, grows from the dot)
        tw, th_ = tsize('garis.png')
        fr = 'max(0.002,%s)' % sm('(time-%s)/%s' % (num(t0 + 2), num(6)))
        Ld = self.s.loader('L_Garis_' + key, 'garis.png')
        cr = c.add('Crop', 'Garis_%sPjg' % key, {'Input': Conn(Ld), 'XSize': Expr('(%s*%d)' % (fr, tw)), 'YSize': th_})
        cx = '(%s+%s*%s)' % (ax, fr, num(dx / 2.0 / W)); cy = '(%s-%s*%s)' % (ay, fr, num(dy / 2.0 / H))
        self.img = place(self.s, self.img, 'Garis_' + key, cr, center=P(cx, cy), size=L_ / float(tw), blend='(0.9*%s%s)' % (on(t0 + 2, t1), fade_out),
                         angle=ang)
        # label
        e = ease(t0 + 6, 7)
        sgn = 1 if dx >= 0 else -1
        lx = '(%s+%s+%s*(1-%s))' % (ax, num((dx + sgn * (lw * size / 2.0 - 18 * size)) / W), num(sgn * 0.02), e)
        ly = '(%s+%s)' % (ay, num(-dy / float(H)))
        self.img = self.s.layer(self.img, 'Label_' + key, tex, center=P(lx, ly), size=size, blend='(%s%s)' % (e, fade_out))
        return self.img

    def thread(self, name, p0, p1, t0, d=7, t1=None, tex='garis.png', grp=None, alpha=0.9):
        """thin light thread growing from pixel p0 to p1 (contact chip -> LED)"""
        c = self.c; c.g(grp or name); tw, th_ = tsize(tex)
        L_ = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); ang = -math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        fr = 'max(0.002,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        Ld = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Pjg', {'Input': Conn(Ld), 'XSize': Expr('(%s*%d)' % (fr, tw)), 'YSize': th_})
        cx = '(%s+%s*%s)/%d' % (num(p0[0]), fr, num((p1[0] - p0[0]) / 2.0), W)
        cy = '1-(%s+%s*%s)/%d' % (num(p0[1]), fr, num((p1[1] - p0[1]) / 2.0), H)
        bl = '(%s*%s%s)' % (num(alpha), on(t0), '' if t1 is None else '*' + outk(t1, 5))
        self.img = place(self.s, self.img, name, cr, center=P(cx, cy), size=L_ / float(tw), blend=bl, angle=ang)
        return self.img

    # ---------------- live numbers
    def count(self, name, center, size, t0, d, v0, v1, fmt='%d', suffix='', prefix='', color=(1, 1, 1), grp=None, blend=None,
              thousands_at=None, style='Bold'):
        """number counting v0 -> v1 (eased) from t0 over d frames. thousands_at: switch to "1.234" style above 999"""
        val = '(%s+(%s)*%s)' % (num(v0), num(v1 - v0), ease(t0, d))
        g = grp or 'Angka_' + name
        cen = center if isinstance(center, str) else (px(center[0]), py(center[1]))
        if thousands_at:
            lo = '(%s*iif(%s<1000,1,0))' % (blend or '1', val); hi = '(%s*iif(%s>=1000,1,0))' % (blend or '1', val)
            self.img = live(self.s, self.img, g, name + 'Kecil', cen, size, numfmt(val, fmt, False, suffix, prefix), color=color, blend=lo, style=style)
            self.img = live(self.s, self.img, g, name + 'Besar', cen, size, numfmt(val, fmt, True, suffix, prefix), color=color, blend=hi, style=style)
        else:
            self.img = live(self.s, self.img, g, name, cen, size, numfmt(val, fmt, False, suffix, prefix), color=color, blend=blend, style=style)
        return self.img

    # ---------------- rendering / stage
    def screen(self, name, items, grp=None):
        """items [(t_start, tex)] screen textures switching at hard cuts; (t, tex, d) cross-fades over d frames"""
        s = self.s; c = self.c; c.g(grp or name)
        img = s.loader('L_' + name + '0', items[0][1])
        for i, it in enumerate(items[1:], 1):
            t, tex = it[0], it[1]; d = it[2] if len(it) > 2 else 0
            nxt = items[i + 1][0] if i + 1 < len(items) else None
            bl = on(t, nxt) if not d else '(%s%s)' % (ease(t, d), '' if nxt is None else '*' + on(0, nxt))
            img = s.layer(img, '%s%d' % (name, i), tex, blend=bl)
        return img

    def led_only(self, name, leds, warna=None):
        """the HiLight LED planes of phone `name` alone (same pose), for a separate bright render over a darkened phone"""
        s = self.s; c = self.c; hp = mkhp(warna or self.warna)
        c.g(name + '_HiLight')
        lp = [self.led_plane(name + 'X', hp, col, op, i) for i, (col, op) in enumerate(leds)]
        node = merge3d(c, name + 'LedSaja', lp)
        for i, (pos, rot, scale) in enumerate(self.poses[name]):
            node = move(s, node, pos=pos, rot=rot, scale=scale, name=name + 'LedGerak%d' % i)
        return node

    def render(self, nodes, cm, name='R3D', blend=None, xf=None, gain=None, apply=None):
        """gain: expression darkening the render (teaser look); apply='Screen' for light-only renders"""
        s = self.s; c = self.c
        g = 'Render_3D' if name == 'R3D' else 'Render_' + name
        r = render(s, name, nodes, cm, grp=g)
        if gain is not None:
            r = bc(c, name + 'Gelap', r); c.set(r, 'Gain', Expr(gain) if isinstance(gain, str) else gain)
        if xf:
            r = c.add('Transform', name + 'Geser', {'Input': Conn(r), 'Center': Expr(xf[0], (0.5, 0.5)) if isinstance(xf[0], str) else xf[0],
                                                     'Size': Expr(xf[1]) if isinstance(xf[1], str) else xf[1]})
        c.g(g)
        self.img = merge(c, name + 'M', self.img, r, apply=apply)
        if blend is not None: c.set(self.img, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
        return r

    def spot(self, t0=0, strength=0.55, x=540, y=760, size=1.0, tex='sorot.png', grp='Lampu_Sorot', blend=None):
        bl = '(%s*%s)' % (num(strength), ease(t0, 8)) if blend is None else blend
        self.lay('Sorot', tex, center=(px(x), py(y)), size=size, blend=bl, apply='Screen', grp=grp)
        return self.img

    def rim(self, name, p0, p1, t0, d=24, size=1.0, strength=0.9, grp='Rim_Light'):
        """warm rim-light streak travelling from pixel p0 to p1 (along the bar edge), Screen"""
        x = '(%s+(%s)*%s)' % (num(p0[0]), num(p1[0] - p0[0]), ease(t0, d)); y = '(%s+(%s)*%s)' % (num(p0[1]), num(p1[1] - p0[1]), ease(t0, d))
        bl = '(%s*%s*%s)' % (num(strength), cl('(time-%s)/4' % num(t0)), cl('(%s-time)/6' % num(t0 + d + 6)))
        ang = -math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        self.lay('Rim_' + name, 'rim_garis.png', center=P('(%s/%d)' % (x, W), '(1-%s/%d)' % (y, H)), size=size, blend=bl, angle=ang,
                 apply='Screen', grp=grp)
        return self.img

    def latar(self, layer, gain=0.5, sat=1.0, soft=0.0, blend=1.0, apply=None, zoom=0.05, drift=(0.0, 0.0), grp=None, gain_expr=None):
        """real footage (Pustaka Footage, Mixkit) from 04_Edit/latar/aNN_<layer>/ (540x960 JPG sequence, latar_pixel.PLAN):
        darkened (gain/sat), softened (soft = blur), slow push-in (zoom over the scene) + drift. layer: plate / plate2 /
        haze / dust (haze and dust are usually apply='Screen'). adez 2026-12-06: no empty backgrounds."""
        import latar_pixel as LP
        c = self.c; s = self.s
        nm = {'plate': 'Latar_Footage', 'plate2': 'Latar_Footage_2', 'haze': 'Kabut_Asap', 'dust': 'Debu_Melayang'}[layer]
        c.g(grp or nm)
        n = LP.frames(self.k, layer, self.N)
        L = s.seq('L_' + nm, LATAR_W + LP.folder(self.k, layer) + '/f_0000.jpg', n)
        x = bc(c, nm + 'Atur', L, gain=gain, sat=sat)
        if gain_expr is not None: c.set(x, 'Gain', Expr(gain_expr))
        if soft: x = blur(c, nm + 'Lembut', x, soft)
        lin_ = 'min(time/%s,1)' % num(max(self.N - 1, 1))
        sz = '(2*(1+%s*%s))' % (num(zoom), lin_)
        cen = P('(0.5+%s*%s)' % (num(drift[0]), lin_), '(0.5+%s*%s)' % (num(drift[1]), lin_))
        self.img = place(s, self.img, nm, x, center=cen, size=sz, blend=blend if isinstance(blend, str) or blend != 1.0 else None,
                         apply=apply)
        return self.img

    def vignette(self, strength=1.0, t0=None, grp='Vignet'):
        bl = num(strength) if t0 is None else '(%s*%s)' % (num(strength), ease(t0, 10))
        return self.lay('Vignet', 'vig.png', blend=bl, grp=grp)

    def flash(self, t0, peak=0.85, d=8, grp='Kilat', color=(1, 1, 1)):
        self.img = flash(self.s, self.img, t0, peak=peak, d=d, grp=grp + '_%d' % t0, color=color)
        return self.img

    def from_black(self, t0=0, d=8, grp='Muncul_Dari_Gelap'):
        self.img = fade_from(self.s, self.img, t0, t0 + d, grp=grp)
        return self.img

    def to_black(self, t0, t1, grp='Gelap_Akhir'):
        self.img = fade_to(self.s, self.img, t0, t1, grp=grp)
        return self.img

    def shake2d(self, t0, amp=0.006, d=10, grp='Guncang'):
        """whole frame shakes (impact) - a tiny overscan hides the edges"""
        c = self.c; c.g(grp)
        xf = c.add('Transform', grp + '_%d' % t0, {'Input': Conn(self.img), 'Size': 1.02,
                                                   'Center': Expr(P('(0.5+%s)' % shake(t0, amp, d), '(0.5+%s)' % shake(t0 + 1, amp * 0.6, d)), (0.5, 0.5))})
        self.img = xf
        return xf

    def done(self):
        finish(self.s, self.img)
        return save_scene(self.s)
