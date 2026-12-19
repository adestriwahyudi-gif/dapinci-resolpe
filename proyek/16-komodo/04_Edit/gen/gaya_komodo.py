# gaya_komodo.py - style kit for the Komodo Short (Adalah.67 animal-science look, studied 2026-12-15):
# photo plate (Rinca/Komodo) with a slow camera drift + cloud shadow + dust (living background, adez's rule), photoreal
# animal cut-outs with a light puppet rig (head / tail swing) and cartoon half-lid eyes, white hand-drawn doodles that
# "boil", and the narration as text cards at the top (no voice-over). Every asset in its own named Fusion group,
# grading happens on the Color page (no LUT / grain here).
import json, os
from k2d import *
import hewan_komodo as HK

CAP_Y = 345                     # caption centre (px from top), like the reference (~18 %)
KARTU = json.load(open(G + 'kartu.json', encoding='utf-8'))
_TS = {}


def tsize(fn):
    if fn not in _TS:
        from PIL import Image as _I
        _TS[fn] = _I.open(TEX + fn).size
    return _TS[fn]


def ease(t0, d):
    return sm('(time-%s)/%s' % (num(t0), num(max(d, 1))))


def lin(t0, t1):
    return cl('(time-%s)/%s' % (num(t0), num(max(t1 - t0, 1))))


def wob(amp, w, ph=0.0):
    return '(%s*sin(time*%s+%s))' % (num(amp), num(w), num(ph))


def boil(amp, k=0):
    """hand-drawn jitter: a new random-ish value every 4 frames"""
    return '(%s*sin(floor(time/4)*%s+%s))' % (num(amp), num(2.39 + 0.17 * k), num(1.3 * k))


def scene_k(k):
    for n, N, st in json.load(open(G + 'scenes.json')):
        if n == k:
            s = Scene(N, None, st); s.k = k; return s
    raise KeyError(k)


class Ko:
    def __init__(self, k):
        s = scene_k(k); self.s = s; self.c = s.c; self.k = k; self.N = s.n; self.st = s.st
        self.cards = [dict(c, a=c['f0'] - s.st, b=c['f1'] - s.st) for c in KARTU if c['scene'] == k]
        self.img = None; self.eye_loaders = None; self.cam = None

    # ------------------------------------------------------------ timing
    def card(self, i):
        """local (start, end) frame of card i (global card number)"""
        for c in self.cards:
            if c['i'] == i: return c['a'], c['b']
        raise KeyError(i)

    def sfx(self, key, f, rel=-8, maxdur=None, offset=None):
        self.s.sfx(key, max(0, int(f)), rel, maxdur, offset)

    # ------------------------------------------------------------ background
    def plate(self, tex, fit='cover', focus=(0.5, 0.5), zoom=(1.04, 1.12), pan=(0.0, 0.0), blur=0.0, gain=1.0, sat=1.0,
              tint=None, name='Latar_Foto', t0=0, t1=None, base=None):
        """photo plate filling the 1080x1920 frame; focus = point of the photo (0..1 from top-left) at the frame centre,
        zoom/pan animate from t0 to t1 (slow push = living camera)."""
        c = self.c; s = self.s; c.g(name)
        tw, th = tsize(tex)
        L = s.loader('L_' + name, tex); x = L
        if gain != 1.0 or sat != 1.0: x = bc(c, name + 'Atur', x, gain=gain, sat=sat)
        if tint: x = cc_tint(c, name + 'Warna', x, *tint)
        if blur: x = blur_(c, name + 'Blur', x, blur)
        cov = max(W / float(tw), H / float(th)) if fit == 'cover' else min(W / float(tw), H / float(th))
        e = sm('(time-%s)/%s' % (num(t0), num(max((t1 or self.N) - t0, 1))))
        z = '(%s*(%s+%s*%s))' % (num(cov), num(zoom[0]), num(zoom[1] - zoom[0]), e)
        # focus point -> frame centre; Merge Center = where the photo centre lands
        # focus offset, clamped so the photo always covers the whole frame (no black edge)
        dx = '(0.5-%s-%s*%s)*%s*%s/%d' % (num(focus[0]), num(pan[0]), e, num(tw), z, W)
        dy = '(0.5-%s-%s*%s)*%s*%s/%d' % (num(focus[1]), num(pan[1]), e, num(th), z, H)
        lx = '((%s*%s/%d-1)/2)' % (num(tw), z, W); ly = '((%s*%s/%d-1)/2)' % (num(th), z, H)
        fx = '(0.5+max(-%s,min(%s,%s)))' % (lx, lx, dx)
        fy = '(0.5-max(-%s,min(%s,%s)))' % (ly, ly, dy)
        cv = base or bg(c, name + 'Dasar', W, H, color=(0.05, 0.05, 0.05))
        m = merge(c, name + 'M', cv, x); c.set(m, 'Center', Expr(P(fx, fy), (0.5, 0.5))); c.set(m, 'Size', Expr(z))
        if t1 is not None or t0:
            c.set(m, 'Blend', Expr(on(t0, t1)))
        self.img = m
        self.pl = {'tw': tw, 'th': th, 'z': z, 'fx': fx, 'fy': fy, 't0': t0, 't1': t1}
        return m

    def plate_pt(self, u, v):
        """Fusion (x, y) expressions of photo point (u, v) (0..1 from top-left) of the last plate, following its push"""
        p = self.pl
        return ('(%s+%s*%s*%s/%d)' % (p['fx'], num(u - 0.5), num(p['tw']), p['z'], W),
                '(%s-%s*%s*%s/%d)' % (p['fy'], num(v - 0.5), num(p['th']), p['z'], H))

    def plate_eye(self, grp, u, v, dm, look=('0', '0'), lid='0.3', pupil='1', k=1.9):
        """cartoon eye stuck on a plate's real eye at photo point (u, v); dm = real eye diameter in photo px"""
        c = self.c; p = self.pl
        en = self.eye(grp, look=look, lid=lid, pupil=pupil); c.g(grp)
        x, y = self.plate_pt(u, v)
        m = merge(c, grp + 'M', self.img, en)
        c.set(m, 'Center', Expr(P(x, y), (0.5, 0.5))); c.set(m, 'Size', Expr('(%s*%s*%s/220)' % (num(dm), num(k), p['z'])))
        if p['t1'] is not None or p['t0']: c.set(m, 'Blend', Expr(on(p['t0'], p['t1'])))
        self.img = m
        return m

    def atmos(self, cloud=0.22, dust=0.8, warm=True):
        """drifting cloud shadow + two parallax layers of floating dust (Screen)"""
        c = self.c; s = self.s
        if cloud:
            c.g('Bayang_Awan')
            gt = '(time+%d)' % self.st
            cen = P('(0.15+%s*0.0011)' % gt, '(0.62-%s*0.0002)' % gt)
            self.img = s.layer(self.img, 'Bayang_Awan', 'awan_bayang.png', center=cen, size=1.9, blend=num(cloud))
        if dust:
            c.g('Debu_Melayang')
            for k, (sp, bl) in enumerate(((0.00035, dust), (0.0008, dust * 0.7))):
                gt = '(time+%d)' % self.st
                cen = P('(0.5+%s*%s+%s)' % (gt, num(sp), wob(0.004, 0.05 + 0.02 * k, k)), '(0.5+%s*%s)' % (gt, num(sp * 0.6)))
                self.img = s.layer(self.img, 'Debu_%d' % k, 'debu_%d.png' % k, center=cen, size=1.25 + 0.15 * k,
                                   blend='(%s*(0.75+0.25*sin(time*0.21+%d)))' % (num(bl), k), apply='Screen')
        return self.img

    # ------------------------------------------------------------ cartoon eye
    def eye(self, grp, look=('0', '0'), lid='0.32', pupil='1'):
        """220 px cartoon eye: white + pupil (look -1..1) + flat grey lid (0 open .. 1 shut), all clipped to the white"""
        c = self.c; s = self.s; c.g('Mata_Kartun')
        if not self.eye_loaders:
            self.eye_loaders = (s.loader('L_Mata_Putih', 'mata_putih.png'), s.loader('L_Mata_Pupil', 'mata_pupil.png'),
                                s.loader('L_Mata_Kelopak', 'mata_kelopak.png'))
        Lw, Lp, Ll = self.eye_loaders
        c.g(grp)
        m1 = merge(c, grp + 'Pupil', Lw, Lp, op='Atop')
        c.set(m1, 'Center', Expr(P('(0.5+0.17*(%s))' % look[0], '(0.5+0.17*(%s))' % look[1]), (0.5, 0.5)))
        if pupil != '1': c.set(m1, 'Size', Expr(pupil))
        m2 = merge(c, grp + 'Kelopak', m1, Ll, op='Atop')
        c.set(m2, 'Center', Expr(P('0.5', '(1.5-min(max(%s,0),1))' % lid), (0.5, 1.5)))
        return m2

    @staticmethod
    def blinks(times, base='0.32', d=5):
        """lid expression: base closure plus quick blinks at the given local frames"""
        parts = ['max(0,1-abs(time-%s)/%s)' % (num(t + d / 2.0), num(d / 2.0)) for t in times]
        if not parts: return base
        return '(%s+(1-%s)*min(1,%s))' % (base, base, '+'.join(parts))

    # ------------------------------------------------------------ animals
    def animal(self, name, grp, x, y, width, flip=False, eyes=None, head=None, tail=None, body_ang='0', breathe=0.008,
               shadow=0.55, blend=None, size_mul='1', shadow_dy=0.0, tongue=None, extra=None):
        """photoreal cut-out on the frame: (x, y) = px position of the feet centre, width px.
        eyes = list of dicts {look:(lx,ly), lid:expr, pupil:expr, k:size multiplier} one per eye in hewan_komodo.H
        head / tail = angle expressions for rigged cut-outs."""
        c = self.c; s = self.s; inf = HK.info(name); w, h = inf['w'], inf['h']
        c.g(grp)
        rig = 'pivot_kepala' in inf and (head is not None or tail is not None)

        def put_eyes(img):
            for j, (ex_, ey_, dm) in enumerate(inf['eyes']):
                e = (eyes or [{}])[min(j, len(eyes or [{}]) - 1)]
                if e is None: continue
                en = self.eye('%s_Mata%d' % (grp, j + 1), look=e.get('look', ('0', '0')), lid=e.get('lid', '0.32'),
                              pupil=e.get('pupil', '1'))
                c.g(grp)
                m = merge(c, '%sMata%dM' % (grp, j + 1), img, en, center=(ex_ / w, 1 - ey_ / float(h)), size=dm * e.get('k', 2.4) / 220.0)
                img = m
            return img

        if rig:
            Lb = s.loader('L_%s_Badan' % grp, 'h_%s_badan.png' % name)
            Lh = s.loader('L_%s_Kepala' % grp, 'h_%s_kepala.png' % name)
            Lt = s.loader('L_%s_Ekor' % grp, 'h_%s_ekor.png' % name)
            pk = inf['pivot_kepala']; pe = inf['pivot_ekor']
            # Fusion Transform: Pivot only sets the rotation point, Center stays 0.5 (Center would move the piece)
            t = c.add('Transform', grp + 'EkorGerak', {'Input': Conn(Lt), 'Pivot': (pe[0] / w, 1 - pe[1] / h),
                                                        'Angle': Expr(tail or '0')})
            body = merge(c, grp + 'BadanM', t, Lb)
            hd = put_eyes(Lh) if eyes is not None else Lh
            if tongue: hd = tongue(hd, w, h)
            hx = c.add('Transform', grp + 'KepalaGerak', {'Input': Conn(hd), 'Pivot': (pk[0] / w, 1 - pk[1] / h),
                                                           'Angle': Expr(head or '0')})
            img = merge(c, grp + 'KepalaM', body, hx)
        else:
            L = s.loader('L_%s' % grp, 'h_%s.png' % name)
            img = put_eyes(L) if eyes is not None else L
            if tongue: img = tongue(img, w, h)
        if extra: img = extra(img, w, h)
        fy = inf['feet'] / float(h)
        # idle: breathing (scale y about the feet) + body tilt
        bx = c.add('Transform', grp + 'Napas', {'Input': Conn(img), 'Pivot': (0.5, 1 - fy), 'Center': (0.5, 0.5),
                                                  'UseSizeAndAspect': 1, 'Size': 1,
                                                  'Aspect': Expr('(1+%s)' % wob(breathe, 0.16, self.k)) if breathe else 1,
                                                  'Angle': Expr(body_ang), 'FlipHoriz': 1 if flip else 0})
        sc = '(%s*%s)' % (num(width / float(w)), size_mul)
        # feet point (x, y) -> where the canvas centre goes
        cx = '(%s/%d)' % (x, W) if isinstance(x, str) else num(x / float(W))
        cy = '(1-(%s)/%d+(%s-0.5)*%s*%d/%d)' % (y if isinstance(y, str) else num(y), H, num(fy), sc, h, H)
        if shadow:
            c.g(grp + '_Bayangan')
            sw = width * 0.85 / 800.0
            sh_c = P(cx, '(1-(%s)/%d-%s)' % (y if isinstance(y, str) else num(y), H, num(shadow_dy)))
            self.img = s.layer(self.img, grp + '_Bayangan', 'bayangan.png', center=sh_c,
                               size='(%s*%s)' % (num(sw), size_mul), blend=blend if blend else num(shadow))
            c.g(grp)
        m = merge(c, grp + 'M', self.img, bx)
        c.set(m, 'Center', Expr(P(cx, cy), (0.5, 0.5))); c.set(m, 'Size', Expr(sc))
        if blend: c.set(m, 'Blend', Expr(blend))
        self.img = m
        return m

    # ------------------------------------------------------------ doodles / graphics
    def doodle(self, name, tex, x, y, size=1.0, t0=0, t1=None, angle=0, jitter=True, grp=None, how='pop', d=7,
               blend='1', apply=None, k=0, wipe_dir='x'):
        """PNG doodle at px (x, y). how = pop (elastic), fade, wipe (revealed left->right / bottom->top over d frames)"""
        c = self.c; s = self.s; c.g(grp or 'Doodle_' + name)
        L = s.loader('L_' + name, tex); n = L
        if jitter:
            n = c.add('Transform', name + 'Gores', {'Input': Conn(L), 'Angle': Expr('(%s+%s)' % (angle if isinstance(angle, str) else num(angle), boil(1.2, k))),
                                                     'Size': Expr('(1+%s)' % boil(0.012, k + 3))})
        elif angle:
            n = c.add('Transform', name + 'Putar', {'Input': Conn(L), 'Angle': Expr(angle) if isinstance(angle, str) else angle})
        if isinstance(x, str) or isinstance(y, str):
            # mixed: numbers above 2 are pixels, smaller ones are already Fusion coordinates
            xs = x if isinstance(x, str) else num(px(x) if abs(x) > 2 else x)
            ys = y if isinstance(y, str) else num(py(y) if abs(y) > 2 else y)
            cen = P(xs, ys)
        else:
            cen = (px(x), py(y))
        if isinstance(cen, tuple):
            cen_v = cen
        bl = '(%s*%s)' % (blend, on(t0, t1))
        if how == 'pop':
            sz = '(%s*%s%s)' % (size if isinstance(size, str) else num(size), pop_expr(t0, d), '' if t1 is None else '*' + outk(t1, 4))
        else:
            sz = size if isinstance(size, str) else num(size)
        if how == 'fade':
            bl = '(%s*%s%s)' % (blend, ease(t0, d), '' if t1 is None else '*' + outk(t1, 5))
        if how == 'wipe':
            tw, th = tsize(tex)
            cv = bg(c, name + 'Kanvas', tw, th, alpha=0.0)
            e = ease(t0, d)
            if wipe_dir == 'x':
                mk = c.add('RectangleMask', name + 'Sapuan', {'MaskWidth': tw, 'MaskHeight': th, 'UseFrameFormatSettings': 0,
                            'PixelAspect': (1, 1), 'Center': Expr(P('(-0.55+1.1*%s)' % e, '0.5'), (0.5, 0.5)), 'Width': 1.1,
                            'Height': 1.2, 'SoftEdge': 0.05})
            else:
                mk = c.add('RectangleMask', name + 'Sapuan', {'MaskWidth': tw, 'MaskHeight': th, 'UseFrameFormatSettings': 0,
                            'PixelAspect': (1, 1), 'Center': Expr(P('0.5', '(-0.55+1.1*%s)' % e), (0.5, 0.5)), 'Width': 1.2,
                            'Height': 1.1, 'SoftEdge': 0.05})
            n = merge(c, name + 'Tampak', cv, n); c.set(n, 'EffectMask', Conn(mk))
            if t1 is not None: bl = '(%s*%s*%s)' % (blend, on(t0, t1), outk(t1, 5))
        m = merge(c, name + 'M', self.img, n, apply=apply)
        c.set(m, 'Center', Expr(cen) if isinstance(cen, str) else cen)
        c.set(m, 'Size', Expr(sz) if isinstance(sz, str) else sz)
        c.set(m, 'Blend', Expr(bl))
        self.img = m
        return m

    def label(self, name, tex, x, y, t0, t1=None, size=1.0, grp=None):
        return self.doodle(name, tex, x, y, size=size, t0=t0, t1=t1, jitter=False, grp=grp or 'Label_' + name, d=6)

    # ------------------------------------------------------------ camera + captions + finish
    def camera(self, zoom=('1', '1'), center=('0.5', '0.5'), shake_at=(), angle='0', grp='Kamera'):
        """whole scene (not the captions) through one Transform: push / pan / shakes"""
        c = self.c; c.g(grp)
        sx = '+'.join(['0'] + [shake(t, a, 10) for t, a in shake_at])
        sy = '+'.join(['0'] + ['(%s*0.7)' % shake(t + 1, a, 10) for t, a in shake_at])
        self.img = c.add('Transform', 'Kamera_Gerak', {'Input': Conn(self.img), 'Size': Expr(zoom[0] if zoom[0] == zoom[1] else zoom[0]),
                                                        'Center': Expr(P('(%s+%s)' % (center[0], sx), '(%s+%s)' % (center[1], sy)), (0.5, 0.5)),
                                                        'Angle': Expr(angle)})
        return self.img

    def captions(self, skip=(), snd='teks'):
        """text cards of this scene: elastic pop in at the card start, quick fade at its end (+ a soft pop sound)"""
        c = self.c; s = self.s; c.g('Teks_Narasi')
        for cd in self.cards:
            if cd['i'] in skip: continue
            a, b = cd['a'], cd['b']
            if snd: self.sfx(snd, a, -20)
            last = cd is self.cards[-1]
            bl = '(%s*%s)' % (on(a, None if last else b), '1' if last else outk(b, 3))
            sz = '(0.86+0.14*%s)' % pop_expr(a, 7)
            self.img = s.layer(self.img, 'Kartu_%02d' % cd['i'], 'kartu_%02d.png' % cd['i'], center=(0.5, py(CAP_Y)), size=sz, blend=bl)
        return self.img

    def word_pops(self, i, n, gap, sfx=None):
        """card i shown word by word (kartu_ii_j.png), one word every `gap` frames"""
        c = self.c; s = self.s; c.g('Teks_Narasi')
        a, b = self.card(i)
        for j in range(n):
            t = a + j * gap
            sz = '(0.7+0.3*%s)' % pop_expr(t, 6)
            self.img = s.layer(self.img, 'Kartu_%02d_%d' % (i, j), 'kartu_%02d_%d.png' % (i, j), center=(0.5, py(CAP_Y)),
                               size=sz, blend='(%s*%s)' % (on(t, b), outk(b, 3)))
            if sfx: self.sfx(sfx[0], t, sfx[1])
        return self.img

    def vignette(self, strength=0.8):
        self.c.g('Vinyet')
        self.img = self.s.layer(self.img, 'Vinyet', 'vinyet.png', blend=num(strength))
        return self.img

    def flash(self, t0, peak=0.7, d=8, color=(1, 1, 1)):
        self.img = flash(self.s, self.img, t0, peak, d, 'Kilat_%d' % t0, color)
        return self.img

    def done(self):
        finish(self.s, self.img)
        return self


def blur_(c, name, inp, size):
    return c.add('Blur', name, {'Input': Conn(inp), 'XBlurSize': size})
