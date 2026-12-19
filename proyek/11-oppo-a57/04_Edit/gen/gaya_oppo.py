# gaya_oppo.py - "Blueprint Kenapa" style kit for the OPPO A57 Short (Mie Tek Tech explainer format studied 2026-12-07):
# navy stage + scrolling blueprint grid over dimmed real footage (adez: no empty backgrounds), one centre picture band
# (y 470..1330) with a slow push-in, hairline frame, section chip + giant ghost word above it, word-synced ALL CAPS
# captions below it, badges / counters on top. Scene scripts (adegan_oppo.py) only describe what happens.
# Every node sits in a named Fusion group (adez), Renderer3D on the GPU (fgen.RENDERER3D), grading on the Color page.
import os
from k2d import *
from PIL import Image as _PI
import prep_aset_oppo as PA

BAND_Y = PA.BAND_Y; BW, BH = PA.BW, PA.BH; KB = PA.KB
CAP_Y = 1446                     # caption centre: just under the band, above the Shorts title area
CAP_MAXW = 860                   # visible caption width cap (right-side Shorts buttons)
CHIP_Y = 404; GHOST_Y = 262; NOTE_XY = (900, 1300)
LATAR_W = os.environ.get('LATAR_WIN', TEXW[:-4] + 'latar/' if TEXW.endswith('tex/') else B + 'latar/')
PROMO_W = os.environ.get('PROMO_WIN', TEXW[:-4] + 'promo/' if TEXW.endswith('tex/') else B + 'promo/')


def tsize(fn):
    return _PI.open(TEX + fn).size


def ease(t0, d):
    return sm('(time-%s)/%s' % (num(t0), num(max(d, 1))))


def bob(amp=0.004, w=0.18, ph=0.0):
    return '(%s*sin(time*%s+%s))' % (num(amp), num(w), num(ph))


class Op:
    """one scene of the OPPO A57 Short"""
    def __init__(self, k):
        s = scene(k); self.s = s; self.c = s.c; self.k = k; self.N = s.n; self.st = s.st
        self.c.g('Latar_Navy')
        self.img = s.loader('L_Latar', 'bg_navy.png')

    # ---------------- timing / sound
    def w(self, txt, occ=1, end=False):
        return self.s.w(txt, occ, end)

    def sfx(self, key, f, rel=-8, maxdur=None, offset=None):
        self.s.sfx(key, max(0, f), rel, maxdur, offset)

    # ---------------- stage: footage plate, blueprint grid, particles
    def latar(self, layer, gain=0.5, sat=1.0, soft=0.0, blend=1.0, apply=None, zoom=0.05, drift=(0.0, 0.0), grp=None, gain_expr=None,
              tint=None):
        """real footage (Pustaka Footage, Mixkit) from 04_Edit/latar/aNN_<layer>/ (540x960 JPG sequence, latar_oppo.PLAN)"""
        import latar_oppo as LP
        c = self.c; s = self.s
        nm = {'plate': 'Latar_Footage', 'dust': 'Partikel_Melayang'}[layer]
        c.g(grp or nm)
        n = LP.frames(self.k, layer, self.N)
        L = s.seq('L_' + nm, LATAR_W + LP.folder(self.k, layer) + '/f_0000.jpg', n)
        x = bc(c, nm + 'Atur', L, gain=gain, sat=sat)
        if gain_expr is not None: c.set(x, 'Gain', Expr(gain_expr))
        if tint: x = cc_tint(c, nm + 'Warna', x, *tint)
        if soft: x = blur(c, nm + 'Lembut', x, soft)
        lin_ = 'min(time/%s,1)' % num(max(self.N - 1, 1))
        sz = '(2*(1+%s*%s))' % (num(zoom), lin_)
        cen = P('(0.5+%s*%s)' % (num(drift[0]), lin_), '(0.5+%s*%s)' % (num(drift[1]), lin_))
        self.img = place(s, self.img, nm, x, center=cen, size=sz, blend=blend if isinstance(blend, str) or blend != 1.0 else None,
                         apply=apply)
        return self.img

    def grid(self, strength=1.0, speed=0.7):
        """blueprint grid drifting up continuously across the cuts (global frame = scene start + time)"""
        g = '(((time+%d)*%s)%%240)' % (self.st, num(speed))
        return self.lay('Grid', 'grid.png', center=P('0.5', '(0.5+%s/1920)' % g), blend=num(strength), grp='Grid_Blueprint')

    def stage(self, plate_gain=0.30, plate_sat=0.8, plate_soft=2.0, tint=(0.75, 0.9, 1.25), dust=0.5, grid=1.0, plate_expr=None):
        self.latar('plate', gain=plate_gain, sat=plate_sat, soft=plate_soft, apply='Screen', zoom=0.06, tint=tint, gain_expr=plate_expr)
        self.grid(grid)
        if dust: self.latar('dust', gain=0.9, soft=1.0, apply='Screen', blend=dust, zoom=0.03, drift=(0.0, 0.01))
        return self.img

    # ---------------- picture band
    def band(self, src, t0=0, t1=None, zoom=0.07, focus=(0.0, 0.0), punch=0.05, gain=1.0, sat=1.0, tint=None, soft=0.0, seq=None,
             name='Pita_Gambar', size_mul=1.0, frame=True, shade=True, blend=None, gain_expr=None):
        """picture in the centre band: src = band texture (1210x963, 12 % oversize) or None with seq=(first, length, start)
        for a JPG sequence (promo cut). Slow push-in towards focus (fraction of the band), a small punch at t0."""
        c = self.c; s = self.s; c.g(name)
        if seq:
            L = s.seq('L_' + name, seq[0], seq[1], seq[2] if len(seq) > 2 else 0); tw = seq[3] if len(seq) > 3 else int(BW * KB)
        else:
            L = s.loader('L_' + name, src); tw = tsize(src)[0]
        x = L
        if gain != 1.0 or sat != 1.0 or gain_expr:
            x = bc(c, name + 'Atur', x, gain=gain, sat=sat)
            if gain_expr: c.set(x, 'Gain', Expr(gain_expr))
        if tint: x = cc_tint(c, name + 'Warna', x, *tint)
        if soft: x = blur(c, name + 'Lembut', x, soft)
        lin_ = cl('(time-%s)/%s' % (num(t0), num(max((t1 or self.N) - t0, 1))))
        base = BW / float(tw) * size_mul
        sz = '(%s*(1+%s*%s)*(1+%s*(1-%s)))' % (num(base), num(zoom), lin_, num(punch), ease(t0, 7))
        cen = P('(0.5-%s*%s)' % (num(focus[0]), lin_), '(0.5+%s*%s)' % (num(focus[1]), lin_))
        self.bandp = (lin_, ease(t0, 7), zoom, punch, focus)
        cv = clip(s, name, BW, BH, x, cen, sz)
        if shade: cv = merge(c, name + 'Bayang', cv, s.loader('L_' + name + 'Bayang', 'band_shade.png'))
        bl = on(t0, t1) if blend is None else blend
        self.img = place(s, self.img, name, cv, center=(0.5, py(BAND_Y)), blend=bl)
        if frame: self.lay(name + 'Bingkai', 'band_frame.png', center=(0.5, py(BAND_Y)), blend=bl, grp=name)
        return self.img

    def band_pt(self, u, v):
        """Point expression of a band-texture point (u, v = 0..1 from the top left) as the band pushes in"""
        lin_, e, zoom, punch, focus = self.bandp
        m = '((1+%s*%s)*(1+%s*(1-%s)))' % (num(zoom), lin_, num(punch), e)
        X = '(0.5-%s*%s+%s*%s)' % (num(focus[0]), lin_, num(u - 0.5), m)
        Y = '(0.5+%s*%s-%s*%s)' % (num(focus[1]), lin_, num(v - 0.5), m)
        return P(X, '(%s+(%s-0.5)*%s)' % (num(py(BAND_Y)), Y, num(BH / float(H))))

    def band_split(self, left, right, t0=0, t1=None, d=8, name='Pita_Dua_Warna', zoom=0.06):
        """two half-band pictures (540x860 each, 12 % oversize) sliding in from both sides, thin divider"""
        c = self.c; s = self.s; c.g(name)
        hw = 540
        out = []
        for side, src in (('Kiri', left), ('Kanan', right)):
            L = s.loader('L_%s%s' % (name, side), src); tw = tsize(src)[0]
            lin_ = cl('(time-%s)/%s' % (num(t0), num(max((t1 or self.N) - t0, 1))))
            sz = '(%s*(1+%s*%s))' % (num(hw / float(tw)), num(zoom), lin_)
            out.append(clip(s, name + side, hw, BH, L, (0.5, 0.5), sz))
        e = ease(t0, d)
        cl_ = merge(c, name + 'Isi', bg(c, name + 'Dasar', BW, BH, alpha=0.0), out[0], center=Expr(P('(0.25-0.5*(1-%s))' % e, '0.5'), (0.25, 0.5)))
        cl_ = merge(c, name + 'Isi2', cl_, out[1], center=Expr(P('(0.75+0.5*(1-%s))' % e, '0.5'), (0.75, 0.5)))
        cl_ = merge(c, name + 'Bayang', cl_, s.loader('L_' + name + 'Bayang', 'band_shade.png'))
        bl = on(t0, t1)
        self.img = place(s, self.img, name, cl_, center=(0.5, py(BAND_Y)), blend=bl)
        self.lay(name + 'Garis', 'glow.png', center=(0.5, py(BAND_Y)), size='(0.06*%s)' % e, blend=bl, grp=name)
        self.lay(name + 'Bingkai', 'band_frame.png', center=(0.5, py(BAND_Y)), blend=bl, grp=name)
        return self.img

    # ---------------- 2D layers
    def lay(self, name, tex, center=(0.5, 0.5), size=None, blend=None, angle=None, grp=None, apply=None):
        if grp: self.c.g(grp)
        self.img = self.s.layer(self.img, name, tex, center=center, size=size, blend=blend, angle=angle, apply=apply)
        return self.img

    def pop(self, name, tex, center, t0, t1=None, size=1.0, grp=None, angle=None, dur=8, out=5):
        cen = center if isinstance(center, str) or (isinstance(center, tuple) and max(center) <= 1.5) else (px(center[0]), py(center[1]))
        self.img = pop(self.s, self.img, grp or name, name, tex, cen, t0, t1, size=size, angle=angle, dur=dur, out=out)
        return self.img

    def fade(self, name, tex, center, t0, t1=None, size=1.0, dx=0.0, dy=0.0, grp=None, d=6, blend=1.0, angle=None, apply=None):
        cen = center if isinstance(center, str) or max(center) <= 1.5 else (px(center[0]), py(center[1]))
        self.img = fadein(self.s, self.img, grp or name, name, tex, cen, t0, t1, size=size, d=d, dx=dx, dy=dy, blend=blend,
                          angle=angle, apply=apply)
        return self.img

    def emoji(self, name, stem, center, t0, t1=None, size=0.9, angle=None, wob=0.0, dur=8, grp=None, float_=True):
        """Fluent 3D emoji (256 px) popping in at pixel center (x, y); wob = wobble (deg); float_ = gentle bob"""
        a = angle
        if wob: a = '(%s+%s)' % (num(angle or 0), swing(t0, wob, 14, 0.5))
        if isinstance(center, str): cen = center
        else:
            fy = bob(0.004, 0.16, center[0] * 0.01) if float_ else '0'
            cen = P(num(px(center[0])), '(%s+%s)' % (num(py(center[1])), fy))
        return self.pop(name, 'em_%s.png' % stem, cen, t0, t1, size=size, angle=a, dur=dur, grp=grp or 'Emoji_' + name)

    def slide_in(self, name, tex, center, t0, t1=None, frm=(0, -0.06), d=7, size=1.0, grp=None, angle=None):
        """PNG slides from an offset (Fusion units) into pixel center with an ease, fades out before t1"""
        e = ease(t0, d); cx, cy = px(center[0]), py(center[1])
        cen = P('(%s+%s*(1-%s))' % (num(cx), num(frm[0]), e), '(%s+%s*(1-%s))' % (num(cy), num(frm[1]), e))
        bl = '(%s%s)' % (ease(t0, 3), '' if t1 is None else '*' + outk(t1, 4))
        return self.lay(name, tex, center=cen, size=size, blend=bl, grp=grp or name, angle=angle)

    def chip(self, tex, t0=0, t1=None):
        """section chip above the band: slides down + fades in"""
        return self.slide_in('Chip_Bagian', tex, (540, CHIP_Y), t0, t1, frm=(0, 0.03), d=8, grp='Chip_Bagian')

    def ghost(self, tex, t0=0, drift=0.02):
        """giant faint word in the top zone (behind everything in front), slow sideways drift"""
        e = ease(t0, 10); lin_ = 'min(time/%s,1)' % num(max(self.N - 1, 1))
        cen = P('(0.5+%s-%s*%s)' % (num(drift / 2), num(drift), lin_), num(py(GHOST_Y)))
        return self.lay('Teks_Raksasa', tex, center=cen, size='(0.94+0.06*%s)' % e, blend=e, grp='Teks_Raksasa')

    def note(self, t0, t1=None):
        """'*klaim pabrikan' footnote at the band's lower right"""
        return self.fade('Catatan_Klaim', 'catatan_klaim.png', NOTE_XY, t0, t1, d=6, grp='Catatan_Klaim')

    def needle(self, name, tex, center, size, angle, pivot=(0.5, 0.5), blend=None, grp=None):
        c = self.c; c.g(grp or name); L = self.s.loader('L_' + name, tex)
        xf = c.add('Transform', name + 'Putar', {'Input': Conn(L), 'Pivot': pivot, 'Angle': Expr(angle) if isinstance(angle, str) else angle})
        self.img = place(self.s, self.img, name, xf, center=center, size=size, blend=blend)
        return self.img

    def wipe_in(self, name, tex, center, size, t0, d, t1=None, grp=None, blend=None, vertical=False, upto=1.0, frac=None):
        """tex revealed left -> right (vertical: bottom -> top) over d frames (center = where the WHOLE texture sits)"""
        c = self.c; c.g(grp or name); w, h = tsize(tex)
        fr = 'max(0.002,%s)' % (frac if frac is not None else ('%s*%s' % (num(upto), ease(t0, d)) if upto != 1.0 else ease(t0, d)))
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

    def count(self, name, center, size, t0, d, v0, v1, fmt='%d', suffix='', prefix='', color=(1, 1, 1), grp=None, blend=None,
              thousands_at=None, style='Bold'):
        val = '(%s+(%s)*%s)' % (num(v0), num(v1 - v0), ease(t0, d))
        g = grp or 'Angka_' + name
        cen = center if isinstance(center, str) else (px(center[0]), py(center[1]))
        ol = (0.06, (0.03, 0.06, 0.14), 1.0)
        if thousands_at:
            lo = '(%s*iif(%s<1000,1,0))' % (blend or '1', val); hi = '(%s*iif(%s>=1000,1,0))' % (blend or '1', val)
            self.img = live(self.s, self.img, g, name + 'Kecil', cen, size, numfmt(val, fmt, False, suffix, prefix), color=color, blend=lo, style=style, outline=ol)
            self.img = live(self.s, self.img, g, name + 'Besar', cen, size, numfmt(val, fmt, True, suffix, prefix), color=color, blend=hi, style=style, outline=ol)
        else:
            self.img = live(self.s, self.img, g, name, cen, size, numfmt(val, fmt, False, suffix, prefix), color=color, blend=blend, style=style, outline=ol)
        return self.img

    def livetext(self, name, center, size, expr, color=(1, 1, 1), blend=None, grp=None, style='Bold'):
        cen = center if isinstance(center, str) else (px(center[0]), py(center[1]))
        self.img = live(self.s, self.img, grp or 'Angka_' + name, name, cen, size, expr, color=color, blend=blend, style=style,
                        outline=(0.06, (0.03, 0.06, 0.14), 1.0))
        return self.img

    # ---------------- captions (word-synced chunks from prep_aset_oppo.CAPS)
    def caps(self, y=CAP_Y, until=None):
        items = PA.CAPS.get(self.k, [])
        ts = []
        for j, it in enumerate(items):
            occ = it[3] if len(it) > 3 else 1
            ts.append(max(0, self.w(it[0], occ) - 1))
        for j, t0 in enumerate(ts):
            t1 = ts[j + 1] if j + 1 < len(ts) else until
            fn = 'cap_%02d_%d.png' % (self.k, j)
            w_ = tsize(fn)[0] - 68
            base = min(1.0, CAP_MAXW / float(w_))
            sz = '(%s*(0.86+0.14*%s))' % (num(base), pop_expr(t0, 5))
            bl = on(t0, t1)
            self.lay('Caption_%d' % (j + 1), fn, center=P(num(px(540)), num(py(y))), size=sz, blend=bl, grp='Caption_%d' % (j + 1))
        return self.img

    # ---------------- phone front on a 3D plane (slow turn, adez's rule)
    def phone_front(self, tex='hp_depan_kunci.png', roty=(-16, 12), rotx=(4, 0), t0=0, t1=None, y=BAND_Y, height=760, name='HP_Depan',
                    gain=1.0, tint=None, blend=None):
        """official A57 front frame + drawn screen on a plane, turning slowly around Y (roty from -> to over the scene)"""
        c = self.c; s = self.s; c.g(name)
        tw, th = tsize(tex); Z = 8.0
        ph = height / 1920.0 * 2 * 0.2125 * Z; pw = ph * tw / float(th)
        L = s.loader('L_' + name, tex)
        lin_ = cl('(time-%s)/%s' % (num(t0), num(max((t1 or self.N) - t0, 1))))
        e = '(%s)' % ss(lin_)
        pl = plane(c, name + 'Bidang', pw, ph, img=L)
        mv = c.add('Transform3D', name + 'Putar', {'SceneInput': Conn(pl)})
        c.set(mv, 'Transform3DOp.Rotate.Y', Expr('(%s+(%s)*%s)' % (num(roty[0]), num(roty[1] - roty[0]), e)))
        c.set(mv, 'Transform3DOp.Rotate.X', Expr('(%s+(%s)*%s)' % (num(rotx[0]), num(rotx[1] - rotx[0]), e)))
        c.set(mv, 'Transform3DOp.Translate.Y', Expr('(%s*%s)' % (num(0.012), 'sin(time*0.11)')))
        cm = camera(c, name + 'Kamera', 35, (0, 0, Z), (0, 0, 0))
        r = render3d(c, name + 'Render', merge3d(c, name + 'Scene', [mv, cm]))
        if gain != 1.0: r = bc(c, name + 'Atur', r, gain=gain)
        if tint: r = cc_tint(c, name + 'Warna', r, *tint)
        sh = c.add('Transform', name + 'Geser', {'Input': Conn(r), 'Center': (0.5, py(y))})
        self.img = merge(c, name + 'M', self.img, sh)
        c.set(self.img, 'Blend', Expr(on(t0, t1) if blend is None else blend))
        return self.img

    # ---------------- finishing
    def vignette(self, strength=1.0, grp='Vignet'):
        return self.lay('Vignet', 'vig.png', blend=num(strength), grp=grp)

    def flash(self, t0, peak=0.85, d=8, grp='Kilat', color=(1, 1, 1)):
        self.img = flash(self.s, self.img, t0, peak=peak, d=d, grp=grp + '_%d' % t0, color=color)
        return self.img

    def tint_all(self, r, g, b, t0=0, d=6, grp='Warna_Malam'):
        """whole-frame colour wash (night / danger), eased in from t0"""
        c = self.c; c.g(grp)
        x = cc_tint(c, grp + 'CC', self.img, r, g, b)
        self.img = merge(c, grp + 'M', self.img, x); c.set(self.img, 'Blend', Expr(ease(t0, d)))
        return self.img

    def shake2d(self, t0, amp=0.006, d=10, grp='Guncang'):
        c = self.c; c.g(grp)
        xf = c.add('Transform', grp + '_%d' % t0, {'Input': Conn(self.img), 'Size': 1.02,
                                                   'Center': Expr(P('(0.5+%s)' % shake(t0, amp, d), '(0.5+%s)' % shake(t0 + 1, amp * 0.6, d)), (0.5, 0.5))})
        self.img = xf
        return xf

    def done(self):
        finish(self.s, self.img)
        return save_scene(self.s)
