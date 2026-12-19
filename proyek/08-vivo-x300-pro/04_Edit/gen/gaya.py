# gaya.py - "Viewfinder ZEISS" style kit for Video 4 (vivo X300 Pro + Telephoto Extender Kit): we watch through a
# photographer's viewfinder. Warm charcoal stage with a golden light leak, the viewfinder HUD (corner brackets, camera
# data row, exposure scale) always sharp on top, AF boxes that lock in amber, a rolling focal-length scale, blue
# anamorphic flares, and three transitions: aperture iris (section changes), rack focus (scene cuts), shutter blink.
# 3D: the phone (front screen + punch hole, back with the big round raised module, sides), the extender lens (shaded
# polygon tubes + coated front glass) that docks on the periscope lens, and the camera grip on the bottom end.
# Scene scripts (adegan.py) only describe what happens.
import math, random
import numpy as np
from k2d import *
from PIL import Image as _PI

WARM = (0.949, 0.933, 0.902); AMBER = (1.0, 0.698, 0.235); BLUE = (0.24, 0.48, 1.0); RED = (0.91, 0.282, 0.235)
GREYC = (0.66, 0.63, 0.59)
HPV = HP(75.48, 161.98, 7.99, 8.5, 'vx_front.png', 'vx_back.png', 'vx_frame.png', 'vx_side.png', 'vx_side_btn.png', 'vx_top.png', 'vx_bottom.png')
K = HPV.k; PW = HPV.PW; PH = HPV.PH; TT = HPV.TT
SW, SH = 958, 2104
MOD_C = (0.0, HPV.tex_px(500, 530)[1]); MOD_D = 768 / 1000.0 * PW; BUMP = 3.5 * K
ZM = -TT / 2 - BUMP                                  # module top surface (back side is -Z)
LENS = {'tele': (-148, -151), 'main': (148, -151), 'wide': (-148, 151), 'aux': (148, 151)}
# extender (mm -> units): adapter ring around the module, tube + front barrel on the periscope axis
RING_R, RING_L = 33 * K, 6.5 * K
TUBE_R, TUBE_L = 20 * K, 52 * K
BAR_R, BAR_L = 24 * K, 40 * K
EXT_LEN = RING_L + TUBE_L + BAR_L
# grip (camera handle on the bottom end, landscape)
HPG = HP(78.0, 42.0, 36.0, 9.0, 'grip_front.png', 'grip_back.png', 'grip_frame.png', 'grip_bottom.png', 'grip_top.png', 'grip_plain.png',
         'grip_end.png', PH=42.0 * K)
GRIP_C = (0.0, -PH / 2 - HPG.PH / 2 + 0.03, TT / 2 - HPG.TT / 2)


def tsize(fn):
    return _PI.open(TEX + fn).size


def ex_(v):
    if isinstance(v, (int, float)): return num(v)
    if isinstance(v, str): return v
    return ease_expr(v)


def rotm(rx, ry, rz):
    a, b, g = (math.radians(v) for v in (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])
    return Z @ Y @ X


def world(pt, rot=(0, 0, 0), pos=(0, 0, 0), scale=1.0):
    v = rotm(*rot) @ (np.array(pt, float) * scale) + np.array(pos, float)
    return tuple(float(x) for x in v)


def keyat(keys, t, default=0.0):
    if keys is None or isinstance(keys, str): return default
    if not isinstance(keys, list): return keys
    keys = sorted(keys, key=lambda k: k[0])
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / float(max(t1 - t0, 1e-3)); k = k * k * (3 - 2 * k)
            if isinstance(a, tuple): return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))
            return a + (b - a) * k
    return keys[-1][1]


def back_px(x, y):
    """back texture pixel (as seen from behind) -> phone-local point on the back surface"""
    lx, ly = HPV.tex_px(x, y); return (-lx, ly, -TT / 2)


def lens_pt(name, z=None):
    """centre of a lens opening on top of the module (phone-local)"""
    dx, dy = LENS[name]; lx, ly = HPV.tex_px(500 + dx, 530 + dy)
    return (-lx, ly, ZM if z is None else z)


def front_pt(x, y):
    lx, ly = HPV.tex_px(x, y); return (lx, ly, TT / 2)


PUNCH = front_pt(500, 21 + 58)
TELE = lens_pt('tele')
EXT_FRONT = (TELE[0], TELE[1], ZM - EXT_LEN)        # centre of the extender's front glass (attached)
SHUTTER = (GRIP_C[0] + HPG.PW / 2 + 3.0 * K, GRIP_C[1], GRIP_C[2] - HPG.TT * 0.12)   # top of the grip's shutter button
TRIPOD = (GRIP_C[0] - HPG.PW / 2, GRIP_C[1], GRIP_C[2])                              # tripod thread (grip -X face)


def lin_expr(keys):
    """piecewise LINEAR expression through [(frame, value)] (dense tracking keys: no stop at every key)"""
    keys = sorted(keys); s = num(keys[0][1])
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if abs(vb - va) < 1e-9: continue
        s += '+(%s)*min(max((time-%s)/%s,0),1)' % (num(vb - va), num(ta), num(max(tb - ta, 1e-3)))
    return '(%s)' % s


def shade(theta, light=math.radians(125)):
    c = max(0.0, math.cos(theta - light))
    return min(1.25, 0.32 + 0.72 * c ** 1.2 + 0.45 * c ** 40)


class Pg:
    """one scene of Video 4"""
    def __init__(self, k, leak=True, dust=True, tense=False, hud=True, vig=True):
        s = scene(k); self.s = s; self.c = s.c; self.k = k; self.N = s.n
        self.cams = {}; self.rigs = {}; self.blur = []; self.iris = []; self.hud = hud; self.vig = vig
        c = self.c; c.g('Latar_Panggung')
        self.img = s.loader('L_Latar', 'bg.png')
        if leak: self.img = s.layer(self.img, 'CahayaSenja', 'leak.png', blend='(0.8+0.2*sin(time*0.045))', apply='Screen')
        if tense: c.g('Nada_Kekurangan'); self.img = s.layer(self.img, 'Merah', 'red_vig.png', blend=0.9)
        if dust: self.dust()

    # ---------------- timing
    def w(self, txt, occ=1, end=False):
        return self.s.w(txt, occ, end)

    def sfx(self, key, f, rel=-8, maxdur=None, offset=None):
        self.s.sfx(key, max(0, f), rel, maxdur, offset)

    # ---------------- stage
    def dust(self, n=12, seed=11, grp='Debu_Cahaya_Senja', blend=0.5):
        rng = random.Random(seed + self.k); c = self.c; c.g(grp)
        for i in range(n):
            x0 = rng.uniform(0.1, 0.9); y0 = rng.uniform(0.0, 1.0); sp = rng.uniform(0.0004, 0.0011)
            ph = rng.uniform(0, 6.28); amp = rng.uniform(0.01, 0.03); sz = rng.uniform(0.5, 1.5)
            cx = '(%s+%s*sin(time*0.03+%s))' % (num(x0), num(amp), num(ph))
            cy = '(0.15+(((%s+time*%s)*1000)%%850)/1000)' % (num(y0 * 0.85), num(sp))
            bl = '(%s*(0.5+0.5*sin(time*0.08+%s)))' % (num(blend), num(ph * 2))
            self.img = self.s.layer(self.img, 'Debu%d' % i, 'dust.png', center=P(cx, cy), size=sz, blend=bl, apply='Screen')
        return self.img

    # ---------------- 2D layers
    def lay(self, name, tex, center=(0.5, 0.5), size=None, blend=None, angle=None, grp=None, apply=None):
        self.c.g(grp or name)
        self.img = self.s.layer(self.img, name, tex, center=center, size=size, blend=blend, angle=angle, apply=apply)
        return self.img

    def pop(self, name, tex, center, t0, t1=None, size=1.0, grp=None, angle=None, dur=8):
        self.img = pop(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, angle=angle, dur=dur)
        return self.img

    def fade(self, name, tex, center, t0, t1=None, size=1.0, dx=0.0, dy=0.0, grp=None, d=6, blend=1.0, angle=None):
        self.img = fadein(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, d=d, dx=dx, dy=dy, blend=blend, angle=angle)
        return self.img

    def focus(self, name, tex, center, t0, t1=None, d=8, size=1.0, grp=None, dy=-0.008, sound='focus', blur0=14):
        """viewfinder entrance: fades in while racking from blurred to sharp and settling up by dy; fades out before t1"""
        c = self.c; c.g(grp or name)
        e = sm('(time-%s)/%s' % (num(t0), num(d)))
        L = self.s.loader('L_' + name, tex)
        b = blur(c, name + 'Fokus', L, 0); c.set(b, 'XBlurSize', Expr('(%s*(1-%s))' % (num(blur0), e)))
        cen = center if isinstance(center, str) else P('(%s)' % num(center[0]), '(%s+%s*(1-%s))' % (num(center[1]), num(dy), e))
        bl = e if t1 is None else '(%s*%s)' % (e, outk(t1, 5))
        self.img = place(self.s, self.img, name, b, center=cen, size=size, blend=bl)
        if sound: self.sfx(sound, t0 - 1, -20, 1.0)
        return self.img

    def cap(self, j, t0, t1=None, bottom=1780):
        """caption j of this scene (viewfinder info plate), racks into focus near the bottom"""
        fn = 'a%02d_cap%d.png' % (self.k, j); w, h = tsize(fn)
        self.sfx('wh1', t0 - 2, -18)
        return self.focus('Cap%d' % j, fn, (0.5, py(bottom - h / 2.0)), t0, t1, d=8, grp='Caption_%d' % j, sound=None)

    def live(self, name, center, size, expr, color=WARM, blend=None, font='Century Gothic', style='Bold', anchor=0, grp=None, tracking=None):
        self.img = live(self.s, self.img, grp or name, name, center, size, expr, color=color, font=font, style=style, blend=blend,
                        anchor=anchor, tracking=tracking)
        return self.img

    def count(self, name, center, size, v_expr, suffix='', prefix='', color=WARM, blend=None, grp=None, anchor=0, style='Bold', font='Century Gothic',
              millions=False):
        """counting number; Indonesian thousands dot from 1000 up (two Text+ switched by Blend); millions=True for
        values >= 1.000.000 (single layer, 3 groups)"""
        if millions:
            v = 'floor(%s)' % v_expr
            body = 'string.format("%%d.%%03d.%%03d", floor(%s/1000000), floor(%s/1000)%%1000, %s%%1000)' % (v, v, v)
            return self.live(name, center, size, 'Text(%s..%s..%s)' % (lua_str(prefix), body, lua_str(suffix)), color=color, blend=blend,
                             grp=grp or name, anchor=anchor, style=style, font=font)
        lo = 'iif(floor(%s)<1000,1,0)' % v_expr; hi = 'iif(floor(%s)>=1000,1,0)' % v_expr
        b0 = lo if blend is None else '(%s*%s)' % (lo, blend); b1 = hi if blend is None else '(%s*%s)' % (hi, blend)
        self.live(name + 'A', center, size, numfmt(v_expr, suffix=suffix, prefix=prefix), color=color, blend=b0, grp=grp or name, anchor=anchor, style=style, font=font)
        self.live(name + 'B', center, size, numfmt(v_expr, thousands=True, suffix=suffix, prefix=prefix), color=color, blend=b1, grp=grp or name,
                  anchor=anchor, style=style, font=font)
        return self.img

    def line(self, name, p0, p1, t0, d=8, tex='line_w.png', t1=None, grp=None, blend=None, tw=1000, th=24):
        """straight hairline from pixel p0 to p1 drawn over d frames (texture cropped to length, never scaled thin);
        tw/th = texture size (also used for the water jet)"""
        c = self.c; c.g(grp or name)
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); ang = -math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        fr = 'max(0.002,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        Ld = self.s.loader('L_' + name, tex)
        k = max(1.0, L / float(tw)); Lp = L / k
        cr = c.add('Crop', name + 'Pjg', {'Input': Conn(Ld), 'XSize': Expr('max(1,%s*%s)' % (fr, num(Lp))), 'YSize': th})
        cx = '(%s+%s*%s)/%d' % (num(p0[0]), fr, num((p1[0] - p0[0]) / 2.0), W)
        cy = '1-(%s+%s*%s)/%d' % (num(p0[1]), fr, num((p1[1] - p0[1]) / 2.0), H)
        bl = on(t0) if t1 is None else '(%s*%s)' % (on(t0), outk(t1, 5))
        if blend is not None: bl = '(%s*%s)' % (bl, blend)
        self.img = place(self.s, self.img, name, cr, center=P(cx, cy), size=k, blend=bl, angle=ang)
        return self.img

    def frames(self, name, pattern, items, center=(0.5, 0.5), size=None, grp=None, blend=None, t_end=None):
        """PNG switching: items [(t, index)] -> pattern % index shown from t to the next item"""
        c = self.c; c.g(grp or name)
        for i, (t, k) in enumerate(items):
            t1 = items[i + 1][0] if i + 1 < len(items) else t_end
            bl = on(t, t1)
            if blend is not None: bl = '(%s*%s)' % (bl, blend)
            self.img = self.s.layer(self.img, '%s%d' % (name, i), pattern % k, center=center, size=size, blend=bl)
        return self.img

    def wipe(self, name, tex, left, cy, t0, t1=None, d=12, size=1.0, grp=None, sound='wh1'):
        """tex revealed from its left edge (pixel x `left`, centre pixel y `cy`) over d frames"""
        c = self.c; c.g(grp or name); w, h = tsize(tex)
        fr = 'max(0.003,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        L = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Sapu', {'Input': Conn(L), 'XSize': Expr('(%d*%s)' % (w, fr)), 'YSize': h})
        cen = P('((%s+%s*%s)/%d)' % (num(left), fr, num(w * size / 2.0), W), num(py(cy)))
        bl = on(t0) if t1 is None else '(%s*%s)' % (on(t0), outk(t1, 6))
        self.img = place(self.s, self.img, name, cr, center=cen, size=size, blend=bl)
        if sound: self.sfx(sound, t0 - 2, -18)
        return self.img

    def rise(self, name, tex, cx, bottom, t0, d=14, t1=None, grp=None, size=1.0, hgt=None):
        """tex revealed from its bottom edge upwards (bar charts, fills); bottom = pixel y of the bottom edge;
        hgt = final visible height in texture pixels (default: all)"""
        c = self.c; c.g(grp or name); w, h = tsize(tex); h = hgt or h
        fr = 'max(0.003,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        L = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Naik', {'Input': Conn(L), 'YOffset': 0, 'XSize': w, 'YSize': Expr('(%d*%s)' % (h, fr))})
        cen = P(num(px(cx)), '(1-(%s-%s*%s)/%d)' % (num(bottom), fr, num(h * size / 2.0), H))
        bl = on(t0) if t1 is None else '(%s*%s)' % (on(t0), outk(t1, 6))
        self.img = place(self.s, self.img, name, cr, center=cen, size=size, blend=bl)
        return self.img

    def ring(self, center, t0, tex='ring_a.png', until=None, size=1.0, grp='Cincin'):
        self.img = ring2d(self.s, self.img, grp, center, t0, tex, period=30, n=3, gap=10, size=size, until=until)
        return self.img

    def flash(self, t0, peak=0.35, d=8, grp=None, color=(1.0, 0.96, 0.9)):
        self.img = flash(self.s, self.img, t0, peak=peak, d=d, grp=grp or 'Kilat_%d' % t0, color=color)
        return self.img

    def blink(self, t0, sound=True):
        """shutter blink: a short white frame + shutter sound"""
        self.flash(t0, peak=0.7, d=4, grp='Kedip_Rana_%d' % t0)
        if sound: self.sfx('click_cam', t0 - 1, -8)
        return self.img

    # ---------------- viewfinder widgets
    def af(self, name, center, t0, tlock, t1=None, size=0.7, lock_col='af_a.png', sound=True):
        """AF box: white brackets hunt (shrink with a small wobble) from t0, lock amber at tlock; gone before t1"""
        c = self.c; c.g(name)
        e = sm('(time-%s)/%s' % (num(t0), num(max(2, tlock - t0))))
        sz = '(%s*(1.6-0.6*%s+0.04*sin((time-%s)*1.7)*(1-%s)))' % (num(size), e, num(t0), e)
        ob = on(t0) if t1 is None else '(%s*%s)' % (on(t0), outk(t1, 4))
        self.img = self.s.layer(self.img, name + 'Putih', 'af_w.png', center=center, size=sz, blend='(%s*iif(time<%s,1,0))' % (ob, num(tlock)))
        lk = '(%s*%s)' % (on(tlock), '1' if t1 is None else outk(t1, 4))
        self.img = self.s.layer(self.img, name + 'Kunci', lock_col, center=center, size='(%s*(1+0.12*exp(-(time-%s)/2)*%s))' % (num(size), num(tlock), on(tlock)), blend=lk)
        if sound: self.sfx('focus', t0, -18, 1.2); self.sfx('beep11', tlock, -16)
        return self.img

    def dial(self, name, mm0, mm1, t0, d=24, t1=None, y=1600, ta=None):
        """focal-length scale rolling from mm0 to mm1 (log), amber index + live mm readout; appears at ta (default t0-6)"""
        c = self.c; c.g(name); ta = t0 - 6 if ta is None else ta
        Wd, Hd = tsize('dial_scale.png')
        e = sm('(time-%s)/%s' % (num(t0), num(d)))
        a0 = math.log2(mm0 / 14.0); a1 = math.log2(mm1 / 14.0)
        xs = '(300+520*(%s+%s*%s))' % (num(a0), num(a1 - a0), e)
        bl = inout(ta, t1, 6, 5)
        self.img = self.s.layer(self.img, name + 'Plat', 'dial_plate.png', center=(0.5, py(y)), blend=bl)
        L = self.s.loader('L_' + name + 'Skala', 'dial_scale.png')
        cr = c.add('Crop', name + 'Jendela', {'Input': Conn(L), 'XOffset': Expr('(%s-440)' % xs), 'XSize': 880, 'YSize': Hd})
        self.img = place(self.s, self.img, name + 'Skala', cr, center=(0.5, py(y + 10)), blend=bl)
        self.img = self.s.layer(self.img, name + 'Indeks', 'dial_index.png', center=(0.5, py(y - 62)), blend=bl)
        mmv = '(14*2^(%s+%s*%s))' % (num(a0), num(a1 - a0), e)
        self.live(name + 'Angka', (px(1000), py(y - 50)), 0.034, 'Text(string.format("%%d mm", floor(%s+0.5)))' % mmv, color=AMBER,
                  blend=bl, font='Consolas', style='Bold', anchor=1, grp=name)
        self.sfx('click3', t0, -18); self.sfx('tick', t0 + 2, -24, max(0.3, d / 30.0 - 0.1))
        return self.img

    def flare(self, center, t0, d=26, strength=0.9, grp=None, ghosts=True, sound=True):
        """blue anamorphic flare at a screen point (Fusion coords or Point expression) with ghosts on the mirror line"""
        c = self.c; c.g(grp or 'Flare_%d' % t0)
        env = '(%s*%s*sin(min(max((time-%s)/%s,0),1)*3.14159))' % (num(strength), on(t0), num(t0), num(d))
        self.img = self.s.layer(self.img, 'FlareGaris%d' % t0, 'flare_h.png', center=center, size='(0.9+0.4*min(max((time-%s)/%s,0),1))' % (num(t0), num(d)),
                                blend=env, apply='Screen')
        if ghosts and not isinstance(center, str):
            for i, (k, tex, sz) in enumerate(((0.55, 'flare_ghost.png', 0.6), (1.35, 'flare_ring.png', 1.2), (1.8, 'flare_ghost.png', 0.9))):
                gx = 0.5 + (0.5 - center[0]) * k; gy = 0.5 + (0.5 - center[1]) * k
                self.img = self.s.layer(self.img, 'FlareHantu%d_%d' % (t0, i), tex, center=(gx, gy), size=sz, blend='(0.7*%s)' % env, apply='Screen')
        if sound: self.sfx('spark7', t0, -20)
        return self.img

    # ---------------- 3D phone, extender, grip
    def screen(self, name, items, extra=None):
        """screen content switching: items [(t, 'scr_xxx.png')]; extra(c, img) may merge live overlays (SW x SH)"""
        s = self.s; c = self.c; c.g(name + '_Isi_Layar')
        img = s.loader('L_%sLayar0' % name, items[0][1])
        for i, (t, fn) in enumerate(items[1:], 1):
            nxt = items[i + 1][0] if i + 1 < len(items) else None
            img = s.layer(img, '%sLayar%d' % (name, i), fn, blend=on(t, nxt))
        if extra: img = extra(c, img)
        return img

    def screen_text(self, img, name, center, size, expr, color=WARM, font='Century Gothic', style='Regular', blend=None, anchor=0):
        """live text on the phone screen (screen pixel centre)"""
        c = self.c
        t = text(c, name, '', SW, SH, center=(center[0] / float(SW), 1 - center[1] / float(SH)), size=size, color=color, expr=expr, font=font, style=style,
                 anchor=anchor)
        m = merge(c, name + 'M', img, t)
        if blend is not None: c.set(m, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
        return m

    def tube(self, name, r, L, z0, center, tex, n=28, cap=None, cap_r=None):
        """shaded polygon tube along -Z from z0 (phone-local), axis at center (x, y); cap texture at the far end"""
        s = self.s; c = self.c; parts = []
        Lt = s.loader('L_' + name + 'Sisi', tex)
        wf = 2 * r * math.sin(math.pi / n) * 1.04; ap = r * math.cos(math.pi / n)
        for i in range(n):
            th = 2 * math.pi * i / n; b = shade(th)
            parts.append(plane(c, '%sSisi%d' % (name, i), wf, L, pos=(center[0] + ap * math.cos(th), center[1] + ap * math.sin(th), z0 - L / 2),
                               rot=(90, 0, math.degrees(th) + 90), img=Lt, color=(b, b, b)))
        if cap:
            Lc = s.loader('L_' + name + 'Tutup', cap)
            parts.append(plane(c, name + 'Tutup', 2 * (cap_r or r), 2 * (cap_r or r), pos=(center[0], center[1], z0 - L - 0.002), rot=(0, 180, 0), img=Lc))
        return parts

    def extender(self, name='Lensa'):
        """the extender lens in phone-local coordinates (attached position): adapter ring + tube + barrel + glass"""
        c = self.c; c.g(name + '_Lensa_Tele')
        z1 = -TT / 2 - 0.004
        parts = self.tube(name + 'Cincin', RING_R, RING_L, z1, MOD_C, 'ext_ring.png', n=32)
        Lf = self.s.loader('L_' + name + 'CincinMuka', 'ext_ring_face.png')
        parts.append(plane(c, name + 'CincinMuka', 2 * RING_R, 2 * RING_R, pos=(MOD_C[0], MOD_C[1], z1 - RING_L - 0.002), rot=(0, 180, 0), img=Lf))
        z2 = z1 - RING_L
        parts += self.tube(name + 'Tabung', TUBE_R, TUBE_L, z2 + 0.01, TELE[:2], 'ext_tube.png', n=28)
        parts += self.tube(name + 'Laras', BAR_R, BAR_L, z2 - TUBE_L + 0.01, TELE[:2], 'ext_barrel.png', n=28, cap='ext_front.png', cap_r=BAR_R)
        return merge3d(c, name + 'Lensa', parts)

    def grip(self, name='Grip', press=None):
        """camera grip in phone-local coordinates (attached position on the bottom end); shutter on its +X face"""
        s = self.s; c = self.c
        g = body(s, HPG, name + '_Grip', layers=14)
        c.g(name + '_Tombol_Jepret')
        Lr = s.loader('L_' + name + 'TombolRim', 'grip_shutter_rim.png'); Lc = s.loader('L_' + name + 'TombolCap', 'grip_shutter.png')
        d = 13 * K; hgt = 3.0 * K; x0 = HPG.PW / 2; parts = [g]
        stack = merge3d(c, name + 'TombolSusun',
                        [plane(c, '%sTombolR%d' % (name, k), d, d, pos=(x0 + hgt * (k + 1) / 5.0, 0, 0), rot=(0, 90, 0), img=Lr) for k in range(4)]
                        + [plane(c, name + 'TombolAtas', d, d, pos=(x0 + hgt, 0, 0), rot=(0, 90, 0), img=Lc)])
        dz = '(0-(%s)*%s)' % (ex_(press), num(hgt * 0.75)) if press is not None else 0
        self.shutter = move(s, stack, pos=(dz, 0, -HPG.TT * 0.12), name=name + 'TombolTekan')
        parts.append(self.shutter)
        out = merge3d(c, name + 'GripRakit', parts)
        return move(s, out, pos=GRIP_C, name=name + 'GripPasang')

    def phone(self, name='HP', scr=None, logo=False, pos=None, rot=None, scale=None, ext=None, ext_spin=None, grip=None, post=None, layers=6,
              opacity=None, press=None):
        """the phone. scr = screen node (screen()); ext = None (no lens) or offset along -Z: number/expression/[(f, v)]
        (0 = attached); ext_spin = twist about the lens axis (deg); grip = None or offset along -Y (0 = attached).
        Local frame: screen towards +Z, top +Y; the back (module) faces -Z (rotate Y 180 to look at it)."""
        s = self.s; c = self.c
        c.g(name + '_Layar')
        F = s.loader('L_%sDepan' % name, HPV.front)
        if scr is not None: F = merge(c, name + 'LayarM', F, scr)
        F = s.layer(F, name + 'KacaDepan', 'vx_front_glass.png')
        c.g(name + '_Punggung')
        Bk = s.loader('L_%sBelakang' % name, 'vx_back_logo.png' if logo else 'vx_back.png')
        c.g(name + '_Modul_Kamera')
        ext_b = disc_stack(s, name + 'Modul', 'vx_cam_rim.png', 'vx_cam_cap_logo.png' if logo else 'vx_cam_cap.png', MOD_D, BUMP, MOD_C, -TT / 2, layers=5)
        extra = []
        if ext is not None:
            e = self.extender(name)
            if ext_spin is not None:
                e = move(s, e, pos=(-TELE[0], -TELE[1], 0), name=name + 'LensaPusat')
                e = move(s, e, pos=(TELE[0], TELE[1], 0), rot=(0, 0, ext_spin), name=name + 'LensaPutar')
            extra.append(move(s, e, pos=(0, 0, '(0-(%s))' % ex_(ext)) if ext != 0 else None, name=name + 'LensaGeser'))
        if grip is not None:
            gp = self.grip(name, press)
            extra.append(move(s, gp, pos=(0, '(0-(%s))' % ex_(grip)) if grip != 0 else None, name=name + 'GripGeser'))
        b = body(s, HPV, name + '_Bodi', front=F, back=Bk, layers=layers, extra_back=ext_b + extra, opacity=opacity)
        c.g(name)
        out = move(s, b, pos=pos, rot=rot, scale=scale, name=name + 'Gerak')
        for i, (p2, r2) in enumerate(post or []):
            out = move(s, out, pos=p2, rot=r2, name=name + 'Gerak%d' % (i + 2))
        self.rigs[name] = dict(pos=pos, rot=rot, scale=scale, post=post or [])
        return out

    def wpt(self, name, pt, t):
        """world position at frame t of a phone-local point"""
        r = self.rigs[name]
        sc = keyat(r['scale'], t, 1.0) if r['scale'] is not None else 1.0
        rot = tuple(keyat(x, t) for x in (r['rot'] or (0, 0, 0))); pos = tuple(keyat(x, t) for x in (r['pos'] or (0, 0, 0)))
        v = world(pt, rot, pos, sc)
        for p2, r2 in r['post']:
            v = world(v, tuple(keyat(x, t) for x in (r2 or (0, 0, 0))), tuple(keyat(x, t) for x in (p2 or (0, 0, 0))))
        return v

    def cam(self, pos, tgt, flen=35, name='Kamera_3D'):
        if not isinstance(pos, list): pos = [(0, pos)]
        if not isinstance(tgt, list): tgt = [(0, tgt)]
        self.cams[name] = (pos, tgt, flen)
        return cam(self.s, pos, tgt, flen=flen, grp=name)

    def at(self, pt, t, name='Kamera_3D'):
        pos, tgt, flen = self.cams[name]
        return proj(keyat(pos, t), keyat(tgt, t), pt, flen)

    def atpx(self, pt, t, name='Kamera_3D'):
        x, y = self.at(pt, t, name); return (x * W, (1 - y) * H)

    def track(self, pt, name='Kamera_3D'):
        pos, tgt, flen = self.cams[name]
        return proj_expr(pos, tgt, pt, flen)

    def trackpx(self, pt, dx=0, dy=0, name='Kamera_3D'):
        pos, tgt, flen = self.cams[name]
        ts = sorted(set([t for t, _ in pos] + [t for t, _ in tgt]))
        pts = [(t, proj(keyat(pos, t), keyat(tgt, t), pt, flen)) for t in ts]
        ox, oy = dx / float(W), -dy / float(H)
        if len(pts) == 1: return P(num(pts[0][1][0] + ox), num(pts[0][1][1] + oy))
        return P(ease_expr([(t, v[0] + ox) for t, v in pts]), ease_expr([(t, v[1] + oy) for t, v in pts]))

    def scr(self, pt, t, name='HP', cam='Kamera_3D'):
        """pixel position (x, y from top) at frame t of a phone-local point of rig `name`"""
        return self.atpx(self.wpt(name, pt, t), t, cam)

    def follow(self, pt, t0, t1, step=6, dx=0, dy=0, name='HP', cam='Kamera_3D'):
        """Point expression tracking a phone-local point (object + camera animation), dense linear keys t0..t1"""
        ts = list(range(int(t0), int(t1), step)) + [int(t1)]
        pts = [(t, self.at(self.wpt(name, pt, t), t, cam)) for t in ts]
        ox, oy = dx / float(W), -dy / float(H)
        return P(lin_expr([(t, v[0] + ox) for t, v in pts]), lin_expr([(t, v[1] + oy) for t, v in pts]))

    def render(self, nodes, cm, name='R3D', halo=0.14, blend=None, refl=None, offset=None):
        """3D render merged onto the stage; halo = warm glow behind; refl = (floor_y, strength, node) mirrored copy"""
        s = self.s; c = self.c
        g = 'Render_3D' if name == 'R3D' else 'Render_' + name
        r = render(s, name, nodes, cm, grp=g)
        if refl:
            c.g('Pantulan_' + name)
            ri, bl = mirror(s, name, refl[2], refl[0], blend=refl[1], cm=cm)
            ri = blur(c, name + 'PantulBlur', ri, 6)
            m = merge(c, name + 'PantulM', self.img, ri, blend=bl)
            if offset: c.set(m, 'Center', Expr(offset, (0.5, 0.5)))
            if blend is not None: c.set(m, 'Blend', Expr('(%s*%s)' % (num(bl), blend)))
            self.img = m
        if halo:
            c.g('Cahaya_' + name)
            k = bc(c, name + 'HaloK', r, gain=0.0, bright=1.0)
            k = cc_tint(c, name + 'HaloWarna', k, r=1.0, g=0.78, b=0.5)
            bl = blur(c, name + 'HaloBlur', k, 70)
            m = merge(c, name + 'HaloM', self.img, bl, blend=halo)
            if offset: c.set(m, 'Center', Expr(offset, (0.5, 0.5)))
            if blend is not None: c.set(m, 'Blend', Expr('(%s*%s)' % (num(halo), blend)))
            self.img = m
        c.g(g)
        self.img = merge(c, name + 'M', self.img, r)
        if offset: c.set(self.img, 'Center', Expr(offset, (0.5, 0.5)))
        if blend is not None: c.set(self.img, 'Blend', Expr(blend))
        return r

    def sheen(self, rnode, t0, d=22, name='Kilau'):
        """warm light streak sweeping across the rendered object only (render alpha as mask)"""
        c = self.c; c.g(name + '_%d' % t0); L = self.s.loader('L_%s%d' % (name, t0), 'streak.png')
        cx = slide(t0, d, -0.8, 1.8)
        m = merge(c, '%s%dM' % (name, t0), self.img, L, apply='Screen'); c.set(m, 'Center', Expr(P(cx, '0.5'), (0.5, 0.5)))
        c.set(m, 'EffectMask', Conn(rnode)); c.set(m, 'Blend', Expr('(0.75*%s*iif(time<%s,1,0))' % (on(t0), num(t0 + d))))
        self.img = m
        self.sfx('spark3', t0, -22)
        return m

    # ---------------- transitions (applied in done(), HUD stays sharp)
    def focus_out(self, d=7, sound=True):
        t0 = self.N - d
        self.blur.append('(40*%s)' % sm('(time-%s)/%s' % (num(t0), num(d))))
        if sound: self.sfx('focus', t0 - 1, -20, 0.8)

    def focus_in(self, d=9):
        self.blur.append('(40*(1-%s))' % sm('time/%s' % num(d)))

    def iris_out(self, d=10, sound=True):
        t0 = self.N - d; self.iris.append((t0, d, -1))
        if sound: self.sfx('click_cam', t0 + d - 4, -8); self.sfx('wh2', t0 - 2, -18)

    def iris_in(self, d=10, sound=True):
        self.iris.append((0, d, 1))
        if sound: self.sfx('wh1', 0, -18)

    def done(self):
        c = self.c; s = self.s
        if self.blur:
            c.g('Transisi_Tarik_Fokus')
            b = blur(c, 'TarikFokus', self.img, 0); c.set(b, 'XBlurSize', Expr('(%s)' % '+'.join(self.blur))); self.img = b
        if self.vig: c.g('Vinyet_Jendela_Bidik'); self.img = s.layer(self.img, 'VinyetJB', 'vf_vig.png')
        if self.hud: c.g('HUD_Jendela_Bidik'); self.img = s.layer(self.img, 'HUD', 'hud_%02d.png' % self.k)
        for (t0, d, sgn) in self.iris:
            c.g('Transisi_Iris_%s' % ('Buka' if sgn > 0 else 'Tutup'))
            for i in range(d + 1):
                k = int(round(12 * i / float(d))) if sgn > 0 else int(round(12 * (1 - i / float(d))))
                t = t0 + i; t1 = t + 1 if (i < d or sgn > 0) else None
                if sgn > 0 and i == d: break
                self.img = s.layer(self.img, 'Iris%s%d' % ('B' if sgn > 0 else 'T', i), 'iris_%02d.png' % k, blend=on(t, t1))
        finish(s, self.img)
        return save_scene(s)
