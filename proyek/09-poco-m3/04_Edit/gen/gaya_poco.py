# gaya_poco.py - "Panggung Kuning-Hitam" style kit for the funny POCO M3 Short: dark stage with yellow halftone corners,
# the drawn 3D POCO M3 (front/back/sides + raised camera island), white Poppins captions with one yellow keyword that
# pop in, a HUD of the three requirements (ticked one by one), a red "TAPI MASALAHNYA..." pill for the problem parts,
# Fluent 3D emoji props. Scene scripts (adegan_poco.py) only describe what happens.
import math
from k2d import *
from PIL import Image as _PI

WHITE = (0.965, 0.957, 0.933); YEL = (0.98, 0.808, 0.086); BLK = (0.055, 0.055, 0.063); RED = (0.91, 0.192, 0.184)
CAP_Y = 1450                       # caption centre (pixels from top), inside the middle 60 % and above the Shorts UI
CAP_SIZE = 0.82
HUD_Y = 205                        # requirement HUD (below the Shorts top bar)
HUD_SIZE = 1.0
MASALAH_Y = 348
MAS_SIZE = 1.0


def _hp(back, warna='kuning'):
    return HP(77.3, 162.3, 9.6, 8.6, 'pm_front_%s.png' % warna, back, 'pm_frame_%s.png' % warna, 'pm_side_l_%s.png' % warna,
              'pm_side_r_%s.png' % warna, 'pm_top_%s.png' % warna, 'pm_bottom_%s.png' % warna)


HPA = _hp('pm_back_kuning_anon.png')   # no POCO wordmark until scene 14 ("Ini POCO M3")
HPL = _hp('pm_back_kuning.png')
SCR_C = (0.5, 1 - (44 + 2004) / 2.0 / 2100)     # screen centre on the front texture (Fusion coords)
ISL_PX = ((123 + 408) / 2.0, (116 + 593) / 2.0)   # raised island centre on the back texture
ISL_H_MM = 1.3                                    # island height above the back
TOP_IR_PX = 0.42                                  # IR blaster position along the top edge (0 = left end seen from the front)


def tsize(fn):
    return _PI.open(TEX + fn).size


def loc_back(x, y, hp=HPA, island=False):
    lx, ly = hp.tex_px(x, y); z = -hp.TT / 2 - (ISL_H_MM * hp.k if island else 0)
    return (-lx, ly, z)


def loc_front(x, y, hp=HPA):
    lx, ly = hp.tex_px(x, y); return (lx, ly, hp.TT / 2)


def loc_top(frac, hp=HPA):
    """point on the top edge, frac 0..1 from the left end (front view)"""
    return ((frac - 0.5) * hp.PW, hp.PH / 2, 0)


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


def ease(t0, d):
    return sm('(time-%s)/%s' % (num(t0), num(max(d, 1))))


def frz(expr, tmax):
    """the same expression with time frozen at tmax (things that stop in mid air)"""
    import re as _re
    return _re.sub(r'\btime\b', 'min(time,%s)' % num(tmax), expr)


class Pg:
    """one scene of the POCO M3 Short"""
    def __init__(self, k, logo=False, base='bg.png', hud=None, masalah=None):
        """hud: None (no HUD) or (level, t_in) / (level_before, level_after, t_tick); masalah: None or (t0, t1)"""
        s = scene(k); self.s = s; self.c = s.c; self.k = k; self.N = s.n
        self.hp = HPL if logo else HPA
        self.cams = {}; self.hudspec = hud; self.masspec = masalah; self.hud_off = None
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

    def fade(self, name, tex, center, t0, t1=None, size=1.0, dx=0.0, dy=0.0, grp=None, d=6, blend=1.0, angle=None):
        self.img = fadein(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, d=d, dx=dx, dy=dy, blend=blend, angle=angle)
        return self.img

    def frames(self, name, pattern, items, center=(0.5, 0.5), size=None, grp=None, hold_last=True, blend=None, angle=None):
        """PNG frame switching: items [(t, index)] -> pattern % index shown from t to the next item"""
        c = self.c; c.g(grp or name)
        for i, (t, k) in enumerate(items):
            t1 = items[i + 1][0] if i + 1 < len(items) else None
            bl = on(t, t1 if (t1 is not None or not hold_last) else None)
            if blend is not None: bl = '(%s*%s)' % (bl, blend)
            self.img = self.s.layer(self.img, '%s%d' % (name, i), pattern % k, center=center, size=size, blend=bl, angle=angle)
        return self.img

    def needle(self, name, tex, center, size, angle, pivot=(0.5, 0.5), blend=None, grp=None):
        """texture turned around its own pivot (clock hands)"""
        c = self.c; c.g(grp or name); L = self.s.loader('L_' + name, tex)
        xf = c.add('Transform', name + 'Putar', {'Input': Conn(L), 'Pivot': pivot, 'Angle': Expr(angle) if isinstance(angle, str) else angle})
        self.img = place(self.s, self.img, name, xf, center=center, size=size, blend=blend)
        return self.img

    def wipe_in(self, name, tex, center, size, t0, d, t1=None, grp=None, blend=None):
        """tex revealed left to right over d frames (karaoke fill, beams)"""
        c = self.c; c.g(grp or name); w, h = tsize(tex)
        fr = 'max(0.002,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        L = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Isi', {'Input': Conn(L), 'XSize': Expr('(%s*%d)' % (fr, w)), 'YSize': h})
        cx = '(%s-%s+%s*%s)' % (num(center[0]), num(w * size / 2.0 / W), fr, num(w * size / 2.0 / W))
        bl = on(t0, t1) if blend is None else '(%s*%s)' % (on(t0, t1), blend)
        self.img = place(self.s, self.img, name, cr, center=P(cx, num(center[1])), size=size, blend=bl)
        return self.img

    def beam(self, name, p0, p1, t0, d=6, t1=None, tex='s09_sinar.png', grp=None, thick=1.0):
        """glowing line from pixel p0 to p1 growing from p0 over d frames"""
        c = self.c; c.g(grp or name); tw, th = tsize(tex)
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); ang = -math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        fr = 'max(0.002,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        Ld = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Pjg', {'Input': Conn(Ld), 'XSize': Expr('(%s*%d)' % (fr, tw)), 'YSize': th})
        cx = '(%s+%s*%s)/%d' % (num(p0[0]), fr, num((p1[0] - p0[0]) / 2.0), W)
        cy = '1-(%s+%s*%s)/%d' % (num(p0[1]), fr, num((p1[1] - p0[1]) / 2.0), H)
        flick = '(0.85+0.15*sin(time*1.7))'
        self.img = place(self.s, self.img, name, cr, center=P(cx, cy), size=L / float(tw), blend='(%s*%s)' % (on(t0, t1), flick), angle=ang)
        return self.img

    def emoji(self, name, stem, center_px, t0, t1=None, size=0.5, angle=None, wob=0.0, dur=8, grp=None):
        """Fluent 3D emoji popping in at a pixel position; wob = wobble amplitude in degrees"""
        a = angle
        if wob:
            a = '(%s+%s)' % (num(angle or 0), swing(t0, wob, 14, 0.5))
        return self.pop(name, 'em_%s.png' % stem, (px(center_px[0]), py(center_px[1])), t0, t1, size=size, angle=a, dur=dur, grp=grp or 'Emoji_' + name)

    def cap(self, j, t0, t1=None, y=None, size=None, fn=None, x=540):
        """caption j of this scene (white + yellow keyword, baked shadow): pops in, tiny drift up, fades out before t1"""
        fn = fn or 'a%02d_cap%d.png' % (self.k, j)
        y = CAP_Y if y is None else y; size = CAP_SIZE if size is None else size
        nm = fn[:-4].replace('a%02d_' % self.k, '').capitalize()
        cen = P(num(px(x)), '(%s+%s*0.006)' % (num(py(y)), ease(t0, 40)))
        sz = '(%s*(0.72+0.28*%s))' % (num(size), pop_expr(t0, 7))
        bl = '(%s%s)' % (ease(t0, 3), '' if t1 is None else '*' + outk(t1, 4))
        self.lay('Teks_' + nm, fn, center=cen, size=sz, blend=bl, grp='Teks_Layar_%s' % nm)
        return self.img

    # ---------------- HUD (the three requirements) and the problem pill
    def hud_layers(self):
        """drawn last (on top). hud=(level, t_in) slides in at t_in; hud=(a, b, t_tick) switches a -> b with a pop"""
        h = self.hudspec
        fo = None if self.hud_off is None else outk(self.hud_off + 6, 6)       # HUD + pill fade out from hud_off
        mul = lambda b: b if fo is None else (fo if b is None else '(%s*%s)' % (b, fo))
        if h:
            c = self.c; c.g('HUD_Syarat')
            if len(h) == 2:
                lv, t_in = h
                cy = '(%s+%s)' % (num(py(HUD_Y)), '0.09*(1-%s)' % ease(t_in, 8)) if t_in > 0 else num(py(HUD_Y))
                self.img = self.s.layer(self.img, 'HUD_%d' % lv, 'hud_%d.png' % lv, center=P('0.5', cy), size=HUD_SIZE,
                                        blend=mul(ease(t_in, 6) if t_in > 0 else None))
            else:
                a, b, tt = h
                self.img = self.s.layer(self.img, 'HUD_%d' % a, 'hud_%d.png' % a, center=(0.5, py(HUD_Y)), size=HUD_SIZE, blend=mul(on(0, tt)))
                self.img = self.s.layer(self.img, 'HUD_%d' % b, 'hud_%d.png' % b, center=(0.5, py(HUD_Y)),
                                        size='(%s*(0.9+0.1*%s))' % (num(HUD_SIZE), pop_expr(tt, 8)), blend=mul(on(tt)))
        m = self.masspec
        if m:
            t0, t1 = m
            c = self.c; c.g('Pil_Masalah')
            sz = '(%s*%s%s)' % (num(MAS_SIZE), pop_expr(t0, 8) if t0 > 0 else '1', '' if t1 is None else '*' + outk(t1, 5))
            self.img = self.s.layer(self.img, 'Masalah', 'hud_masalah.png', center=(0.5, py(MASALAH_Y)), size=sz,
                                    blend=mul(None if t1 is None else on(0, t1)))
        return self.img

    # ---------------- phone
    def phone(self, name='HP', screen=None, pos=None, rot=None, scale=None, hp=None, back=None, opacity=None):
        s = self.s; c = self.c; hp = hp or self.hp
        c.g(name + '_Layar')
        Lf = s.loader('L_' + name + 'Depan', hp.front)
        front = merge(c, name + 'LayarM', Lf, screen, center=SCR_C) if screen is not None else Lf
        front = s.layer(front, name + 'Kaca', 'pm_glass.png')
        c.g(name + '_Pulau_Kamera')
        lx, ly = hp.tex_px(*ISL_PX)
        isl = disc_stack(s, name + 'Pulau', 'pm_island_rim.png', 'pm_island.png', 480 / 1000.0 * hp.PW, ISL_H_MM * hp.k,
                         (-lx, ly), -hp.TT / 2, layers=4)
        b = body(s, hp, name, front=front, back=back, extra_back=isl, opacity=opacity)
        c.g(name)
        return move(s, b, pos=pos, rot=rot, scale=scale, name=name + 'Gerak')

    def screen(self, name, items, grp=None):
        """items [(t_start, tex)]: screen texture switching at hard cuts"""
        s = self.s; c = self.c; c.g(grp or name)
        img = s.loader('L_' + name + '0', items[0][1])
        for i, (t, tex) in enumerate(items[1:], 1):
            nxt = items[i + 1][0] if i + 1 < len(items) else None
            img = s.layer(img, '%s%d' % (name, i), tex, blend=on(t, nxt))
        return img

    def cam(self, pos, tgt, flen=35, name='Kamera_3D'):
        self.cams[name] = (pos, tgt, flen)
        return cam(self.s, pos, tgt, flen=flen, grp=name)

    def at(self, pt, t, name='Kamera_3D'):
        pos, tgt, flen = self.cams[name]
        return proj(keyat(pos, t), keyat(tgt, t), pt, flen)

    def atpx(self, pt, t, name='Kamera_3D'):
        x, y = self.at(pt, t, name); return (x * W, (1 - y) * H)

    def render(self, nodes, cm, name='R3D', halo=0.12, blend=None, xf=None, glow_col=None):
        """3D render merged onto the stage. halo = soft light behind the phone (rim light on the dark stage);
        xf = (center_expr, size_expr): 2D move of the whole render (jumps between podium blocks...)"""
        s = self.s; c = self.c
        g = 'Render_3D' if name == 'R3D' else 'Render_' + name
        r = render(s, name, nodes, cm, grp=g)
        if xf:
            r = c.add('Transform', name + 'Geser', {'Input': Conn(r), 'Center': Expr(xf[0], (0.5, 0.5)), 'Size': Expr(xf[1]) if isinstance(xf[1], str) else xf[1]})
        if halo:
            c.g('Cahaya_Belakang_' + name)
            k = bc(c, name + 'HaloK', r, gain=0.0, bright=1.0)
            if glow_col: k = cc_tint(c, name + 'HaloWarna', k, *glow_col)
            bl = blur(c, name + 'HaloBlur', k, 70)
            m = merge(c, name + 'HaloM', self.img, bl, blend=halo)
            if blend is not None: c.set(m, 'Blend', Expr('(%s*%s)' % (num(halo), blend)))
            self.img = m
        c.g(g)
        self.img = merge(c, name + 'M', self.img, r)
        if blend is not None: c.set(self.img, 'Blend', Expr(blend))
        return r

    # ---------------- stage helpers
    def spot(self, t0=0, strength=0.55, x=540, y=760, size=1.0, grp='Lampu_Sorot'):
        self.lay('Sorot', 'sorot.png', center=(px(x), py(y)), size=size, blend='(%s*%s)' % (num(strength), ease(t0, 8)), apply='Screen', grp=grp)
        return self.img

    def vignette(self, strength=1.0, t0=None, grp='Vignet'):
        bl = num(strength) if t0 is None else '(%s*%s)' % (num(strength), ease(t0, 10))
        return self.lay('Vignet', 'vig.png', blend=bl, grp=grp)

    def flash(self, t0, peak=0.85, d=8, grp='Kilat'):
        self.img = flash(self.s, self.img, t0, peak=peak, d=d, grp=grp + '_%d' % t0)
        return self.img

    def from_black(self, t0=0, d=8, grp='Muncul_Dari_Gelap'):
        self.img = fade_from(self.s, self.img, t0, t0 + d, grp=grp)
        return self.img

    def to_black(self, t0, t1, grp='Gelap_Akhir'):
        self.img = fade_to(self.s, self.img, t0, t1, grp=grp)
        return self.img

    def done(self):
        self.hud_layers()
        finish(self.s, self.img)
        return save_scene(self.s)
