# gaya.py - "Lipatan Premium" style kit for Video 3 (Samsung Galaxy Z TriFold): navy-to-black stage with a soft top
# spotlight and floating dust, the 3D tri-fold phone (3 panels, 2 hinges that really rotate in the real order: left panel
# first, camera panel last; inner 10" screen, 6.5" cover screen on the middle panel's back, camera pill on the right
# panel's back), glass cards that open from the centre like panels, thin Segoe UI Light numbers, silver streak cuts and
# the signature "lipat tiga" transition (the frame splits into three strips that fold onto the middle one and recede).
# Scene scripts (adegan.py) only describe what happens.
import math, random
import numpy as np
from k2d import *
from PIL import Image as _PI

WHITE = (0.933, 0.945, 0.961); SILVER = (0.784, 0.816, 0.855); GOLD = (0.839, 0.718, 0.494); CORAL = (0.886, 0.4, 0.353)
PH_MM = 159.2; PW_MM = 214.1 / 3
T_MM = {'A': 3.9, 'M': 4.0, 'C': 4.2}
SIDE = {'A': ('tf_side.png', 'tf_side_hinge.png'), 'M': ('tf_side_hinge.png', 'tf_side_hinge.png'),
        'C': ('tf_side_hinge.png', 'tf_side_btn.png')}


def _hp(p):
    return HP(PW_MM, PH_MM, T_MM[p], 2.2 if p == 'M' else 9.0, 'tf_front_%s.png' % p, 'tf_back_%s.png' % p, 'tf_frame_%s.png' % p,
              SIDE[p][0], SIDE[p][1], 'tf_top.png', 'tf_bottom_usb.png' if p == 'M' else 'tf_top.png')


HPS = {p: _hp(p) for p in 'AMC'}
K = HPS['M'].k; PW = HPS['M'].PW
TA, TM, TC = (HPS[p].TT for p in 'AMC')
ZA = TM / 2 + TA / 2                    # A's centre in front of M when folded
ZC = TM / 2 + TA + TC / 2               # C's centre on top of A when folded
BZ = int(2.4 * 1000 / PW_MM)            # inner screen bezel on the outer edges (texture px)
SCX = {'A': (BZ + 1000) / 2000.0, 'M': 0.5, 'C': (1000 - BZ) / 2000.0}   # screen content centre on each front texture
CAM_PX = (158, 358); LENS_DY = 205; CAM_H_MM = 1.8
TXH = 2231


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
    if keys is None: return default
    if isinstance(keys, str): return default
    if not isinstance(keys, list): return keys
    keys = sorted(keys, key=lambda k: k[0])
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / float(max(t1 - t0, 1e-3)); k = k * k * (3 - 2 * k)
            if isinstance(a, tuple): return tuple(a[i] + (b[i] - a[i]) * k for i in range(len(a)))
            return a + (b - a) * k
    return keys[-1][1]


def panel_pt(p, pt, aA=0.0, aC=0.0):
    """panel-local point -> rig-local point for the given fold angles (degrees)"""
    x, y, z = pt
    if p == 'M': return (x, y, z)
    if p == 'A':
        v = rotm(0, aA, 0) @ np.array([x - PW / 2, y, z]) + np.array([-PW / 2, 0, ZA * aA / 180.0])
    else:
        v = rotm(0, aC, 0) @ np.array([x + PW / 2, y, z]) + np.array([PW / 2, 0, ZC * (-aC) / 180.0])
    return tuple(float(a) for a in v)


def front_pt(p, x, y):
    """front texture pixel of panel p -> panel-local point on the inner screen"""
    lx, ly = HPS[p].tex_px(x, y); return (lx, ly, HPS[p].TT / 2)


def lens_pt(i):
    """lens i (0 top .. 2 bottom) on top of the camera pill, C-local"""
    lx, ly = HPS['C'].tex_px(CAM_PX[0], CAM_PX[1] + LENS_DY * (i - 1))
    return (-lx, ly, -TC / 2 - CAM_H_MM * K)


def cover_pt(x=500, y=1115):
    """cover screen texture pixel (as seen from behind) -> M-local point on the back"""
    lx, ly = HPS['M'].tex_px(x, y); return (-lx, ly, -TM / 2)


def fold_loop(t0, t1, period=24):
    """aA, aC expressions for a fold-unfold loop in the real order (A folds, C folds, C opens, A opens) between t0 and
    t1, open outside"""
    q = '((time-%s)/%d-floor((time-%s)/%d))' % (num(t0), period, num(t0), period)
    act = '(%s*iif(time<%s,1,0))' % (on(t0), num(t1))
    seg = lambda a, b: ss(clamp01('(%s-%s)/%s' % (q, num(a), num(b - a))))
    aA = '(180*%s*(%s-%s))' % (act, seg(0.0, 0.25), seg(0.75, 1.0))
    aC = '(-180*%s*(%s-%s))' % (act, seg(0.25, 0.5), seg(0.5, 0.75))
    return aA, aC


class Pg:
    """one scene of Video 3"""
    def __init__(self, k, hud=True, cone=True, dust=True, tense=False):
        s = scene(k); self.s = s; self.c = s.c; self.k = k; self.N = s.n
        self.cams = {}; self.rigs = {}
        c = self.c; c.g('Latar_Panggung')
        self.img = s.loader('L_Latar', 'bg.png')
        if cone: self.img = s.layer(self.img, 'Sorot', 'cone.png', blend='(0.85+0.15*sin(time*0.05))')
        if tense: self.tone()
        if dust: self.dust()
        if hud:
            c.g('HUD'); self.img = s.layer(self.img, 'HUD', 'hud_%02d.png' % k, center=(0.5, py(100)))

    # ---------------- timing
    def w(self, txt, occ=1, end=False):
        return self.s.w(txt, occ, end)

    def sfx(self, key, f, rel=-8, maxdur=None, offset=None):
        self.s.sfx(key, f, rel, maxdur, offset)

    # ---------------- stage
    def dust(self, n=14, seed=7, grp='Debu_Cahaya', blend=0.55):
        rng = random.Random(seed + self.k); c = self.c; c.g(grp)
        for i in range(n):
            x0 = rng.uniform(0.2, 0.8); y0 = rng.uniform(0.0, 1.0); sp = rng.uniform(0.0005, 0.0013)
            ph = rng.uniform(0, 6.28); amp = rng.uniform(0.008, 0.025); sz = rng.uniform(0.5, 1.4)
            cx = '(%s+%s*sin(time*0.035+%s))' % (num(x0), num(amp), num(ph))
            cy = '(0.25+(((%s+time*%s)*1000)%%750)/1000)' % (num(y0 * 0.75), num(sp))
            bl = '(%s*(0.55+0.45*sin(time*0.09+%s)))' % (num(blend), num(ph * 2))
            self.img = self.s.layer(self.img, 'Debu%d' % i, 'dust.png', center=P(cx, cy), size=sz, blend=bl, apply='Screen')
        return self.img

    def tone(self, grp='Nada_Kekurangan'):
        self.c.g(grp); self.img = self.s.layer(self.img, 'Koral', 'coral_vig.png', blend=0.9)
        return self.img

    # ---------------- 2D layers
    def lay(self, name, tex, center=(0.5, 0.5), size=None, blend=None, angle=None, grp=None, apply=None):
        if grp or True: self.c.g(grp or name)
        self.img = self.s.layer(self.img, name, tex, center=center, size=size, blend=blend, angle=angle, apply=apply)
        return self.img

    def pop(self, name, tex, center, t0, t1=None, size=1.0, grp=None, angle=None, dur=8):
        self.img = pop(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, angle=angle, dur=dur)
        return self.img

    def fade(self, name, tex, center, t0, t1=None, size=1.0, dx=0.0, dy=0.0, grp=None, d=6, blend=1.0, angle=None):
        self.img = fadein(self.s, self.img, grp or name, name, tex, center, t0, t1, size=size, d=d, dx=dx, dy=dy, blend=blend, angle=angle)
        return self.img

    def unfold(self, name, tex, center, t0, t1=None, d=10, size=1.0, grp=None, edges=True, blend=None, angle=None, sound='wh1'):
        """glass card / title opened from its centre like two panels (crop grows symmetric), silver hairlines riding the
        opening edges; fades out before t1"""
        c = self.c; c.g(grp or name); w, h = tsize(tex)
        fr = 'max(0.004,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        L = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Buka', {'Input': Conn(L), 'XOffset': Expr('(%d*(1-%s)/2)' % (w, fr)),
                                           'XSize': Expr('(%d*%s)' % (w, fr)), 'YSize': h})
        bl = on(t0) if t1 is None else '(%s*%s)' % (on(t0), outk(t1, 6))
        if blend is not None: bl = '(%s*%s)' % (bl, blend)
        self.img = place(self.s, self.img, name, cr, center=center, size=size, blend=bl, angle=angle)
        if edges and not isinstance(center, str):
            for sgn, nm in ((-1, 'Ki'), (1, 'Ka')):
                cx = '(%s+%s*%s*%s/%d)' % (num(center[0]), num(sgn), fr, num(w * size / 2.0), W)
                eb = '(%s*(1-%s)*0.9)' % (on(t0, t0 + d + 2), fr)
                self.img = self.s.layer(self.img, name + 'Tepi' + nm, 'line_s.png', center=P(cx, num(center[1])), size=h * size / 1000.0,
                                        angle=90, blend=eb)
        if sound: self.sfx(sound, max(0, t0 - 2), -16)
        return self.img

    def cap(self, j, t0, t1=None, bottom=1800, sound='wh1'):
        """caption j of this scene (glass panel, Cinzel keyword) opened from the centre, bottom of the frame"""
        fn = 'a%02d_cap%d.png' % (self.k, j); w, h = tsize(fn)
        return self.unfold('Cap%d' % j, fn, (0.5, py(bottom - h / 2.0)), t0, t1, d=10, grp='Caption_%d' % j, sound=sound)

    def live(self, name, center, size, expr, color=WHITE, blend=None, font='Segoe UI', style='Light', anchor=0, grp=None, tracking=None):
        self.img = live(self.s, self.img, grp or name, name, center, size, expr, color=color, font=font, style=style, blend=blend,
                        anchor=anchor, tracking=tracking)
        return self.img

    def count(self, name, center, size, v_expr, suffix='', prefix='', color=WHITE, blend=None, grp=None, anchor=0, style='Light'):
        """thin counting number; Indonesian thousands dot from 1000 up (two Text+ switched by Blend)"""
        lo = 'iif(floor(%s)<1000,1,0)' % v_expr; hi = 'iif(floor(%s)>=1000,1,0)' % v_expr
        b0 = lo if blend is None else '(%s*%s)' % (lo, blend); b1 = hi if blend is None else '(%s*%s)' % (hi, blend)
        self.live(name + 'A', center, size, numfmt(v_expr, suffix=suffix, prefix=prefix), color=color, blend=b0, grp=grp or name, anchor=anchor, style=style)
        self.live(name + 'B', center, size, numfmt(v_expr, thousands=True, suffix=suffix, prefix=prefix), color=color, blend=b1, grp=grp or name,
                  anchor=anchor, style=style)
        return self.img

    def line(self, name, p0, p1, t0, d=8, tex='line_s.png', t1=None, grp=None, blend=None):
        """straight hairline from pixel p0 to p1 drawn over d frames (grows from p0). The texture is cropped to the
        length (not scaled), so short lines keep their thickness (scaling a 1000 px hairline to 0.3 made it vanish)"""
        c = self.c; c.g(grp or name)
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); ang = -math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        fr = 'max(0.002,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        Ld = self.s.loader('L_' + name, tex)
        k = max(1.0, L / 1000.0); Lp = L / k
        cr = c.add('Crop', name + 'Pjg', {'Input': Conn(Ld), 'XSize': Expr('max(1,%s*%s)' % (fr, num(Lp))), 'YSize': 24})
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

    def ring(self, center, t0, tex='ring_g.png', until=None, size=1.0, grp='Cincin'):
        self.img = ring2d(self.s, self.img, grp, center, t0, tex, period=30, n=3, gap=10, size=size, until=until)
        return self.img

    def flash(self, t0, peak=0.35, d=8, grp=None):
        self.img = flash(self.s, self.img, t0, peak=peak, d=d, grp=grp or 'Kilat_%d' % t0, color=(0.93, 0.95, 1.0))
        return self.img

    # ---------------- phone
    def screens(self, name, items):
        """inner screen content switching per panel: items [(t, kind)] or [(t, {p: kind})] -> {p: node}
        (kind = 'home', 'apps', 'warn', 'xray0'..'xray4', 'crack' or None = off)"""
        s = self.s; c = self.c; out = {}
        for p in 'AMC':
            c.g(name + '_Isi_Layar_' + p)
            seq = [(t, (k.get(p) if isinstance(k, dict) else k)) for t, k in items]
            img = None
            for i, (t, kind) in enumerate(seq):
                nxt = seq[i + 1][0] if i + 1 < len(seq) else None
                fn = 'scr_in_%s_%s.png' % (kind, p) if kind else None
                if img is None:
                    img = s.loader('L_%sIsi%s0' % (name, p), fn or 'scr_in_home_%s.png' % p)
                    if not fn: img = bc(c, '%sMati%s' % (name, p), img, gain=0.0)
                    continue
                if fn is None:
                    blk = bc(c, '%sMati%s%d' % (name, p, i), s.loader('L_%sIsi%s%dS' % (name, p, i), 'scr_in_home_%s.png' % p), gain=0.0)
                    img = merge(c, '%sIsi%s%dM' % (name, p, i), img, blk); c.set(img, 'Blend', Expr(on(t, nxt)))
                else:
                    img = s.layer(img, '%sIsi%s%d' % (name, p, i), fn, blend=on(t, nxt))
            out[p] = img
        return out

    def cover(self, name, items):
        """cover screen content switching: items [(t, 'home' | 'black')]"""
        s = self.s; c = self.c; c.g(name + '_Layar_Luar')
        img = s.loader('L_%sCover0' % name, 'scr_cv_%s.png' % items[0][1])
        for i, (t, kind) in enumerate(items[1:], 1):
            nxt = items[i + 1][0] if i + 1 < len(items) else None
            img = s.layer(img, '%sCover%d' % (name, i), 'scr_cv_%s.png' % kind, blend=on(t, nxt))
        return img

    def trifold(self, name='HP', aA=0, aC=0, scr=None, cover=None, logo=False, pos=None, rot=None, scale=None, chip=None, post=None, layers=4):
        """the 3-panel phone. aA: left panel fold angle 0 (open) .. 180 (folded onto the middle); aC: camera panel
        0 .. -180 (folded on top). Numbers, expressions or [(f, v)] keys. scr = {p: node} (screens()), cover = node.
        Rig local frame: middle panel at the origin, inner screen towards +Z (front view of the open phone); folded, the
        cover screen faces -Z (rotate Y 180 to look at it) and the camera pill faces +Z.
        post: extra outer transforms [(pos, rot)] applied after pos/rot (e.g. lying on a table)."""
        s = self.s; c = self.c; nodes = {}
        for p in 'AMC':
            hp = HPS[p]
            c.g('%s_Panel%s_Muka' % (name, p))
            F = s.loader('L_%sDepan%s' % (name, p), hp.front)
            if scr is not None and scr.get(p) is not None:
                F = merge(c, '%sLayar%sM' % (name, p), F, scr[p], center=(SCX[p], 0.5))
            F = s.layer(F, '%sKaca%s' % (name, p), 'tf_glass_%s.png' % p)
            if p == 'M':
                Bk = s.loader('L_%sBelakangM' % name, 'tf_back_M.png')
                cv = cover if cover is not None else s.loader('L_%sCoverMati' % name, 'scr_cv_black.png')
                Bk = merge(c, name + 'CoverM', Bk, cv)
                Bk = s.layer(Bk, name + 'CoverKaca', 'tf_cover_glass.png')
            elif p == 'C':
                Bk = s.loader('L_%sBelakangC' % name, 'tf_back_C_logo.png' if logo else 'tf_back_C.png')
            else:
                Bk = s.loader('L_%sBelakangA' % name, 'tf_back_A.png')
            ext = None; extf = None
            if p == 'C':
                c.g(name + '_Pulau_Kamera')
                lx, ly = hp.tex_px(*CAM_PX)
                ext = disc_stack(s, name + 'Cam', 'tf_cam_rim.png', 'tf_cam_cap.png', 616 / 1000.0 * PW, CAM_H_MM * K, (-lx, ly), -hp.TT / 2, layers=4)
            if p == 'M' and chip is not None: extf = chip
            nodes[p] = body(s, hp, '%s_Panel%s' % (name, p), front=F, back=Bk, layers=layers, extra_back=ext, extra_front=extf)
        c.g(name + '_Engsel')
        aAe, aCe = ex_(aA), ex_(aC)
        iA = move(s, nodes['A'], pos=(-PW / 2, 0, 0), name=name + 'PusatKiri')
        oA = move(s, iA, pos=(-PW / 2, 0, '(%s*%s/180)' % (num(ZA), aAe)), rot=(0, aAe, 0), name=name + 'EngselKiri')
        iC = move(s, nodes['C'], pos=(PW / 2, 0, 0), name=name + 'PusatKanan')
        oC = move(s, iC, pos=(PW / 2, 0, '(%s*(0-(%s))/180)' % (num(ZC), aCe)), rot=(0, aCe, 0), name=name + 'EngselKanan')
        c.g(name)
        rig = merge3d(c, name + 'Rig', [oA, nodes['M'], oC])
        out = move(s, rig, pos=pos, rot=rot, scale=scale, name=name + 'Gerak')
        for i, (p2, r2) in enumerate(post or []):
            out = move(s, out, pos=p2, rot=r2, name=name + 'Gerak%d' % (i + 2))
        self.rigs[name] = dict(aA=aA, aC=aC, pos=pos, rot=rot, scale=scale, post=post or [])
        return out

    def wpt(self, name, p, pt, t, aA=None, aC=None):
        """world position at frame t of a panel-local point (fold angles from the rig keys unless given)"""
        r = self.rigs[name]
        a = keyat(r['aA'], t) if aA is None else aA; b = keyat(r['aC'], t) if aC is None else aC
        v = panel_pt(p, pt, a, b)
        sc = keyat(r['scale'], t, 1.0) if r['scale'] is not None else 1.0
        rot = tuple(keyat(x, t) for x in (r['rot'] or (0, 0, 0))); pos = tuple(keyat(x, t) for x in (r['pos'] or (0, 0, 0)))
        v = world(v, rot, pos, sc)
        for p2, r2 in r['post']:
            v = world(v, tuple(keyat(x, t) for x in (r2 or (0, 0, 0))), tuple(keyat(x, t) for x in (p2 or (0, 0, 0))))
        return v

    def track(self, pt, name='Kamera_3D'):
        """Point expression following the keyed camera for a fixed world point"""
        pos, tgt, flen = self.cams[name]
        return proj_expr(pos, tgt, pt, flen)

    def trackpx(self, pt, dx=0, dy=0, name='Kamera_3D'):
        """as track() with a pixel offset (dy down)"""
        pos, tgt, flen = self.cams[name]
        ts = sorted(set([t for t, _ in pos] + [t for t, _ in tgt]))
        pts = [(t, proj(keyat(pos, t), keyat(tgt, t), pt, flen)) for t in ts]
        ox, oy = dx / float(W), -dy / float(H)
        if len(pts) == 1: return P(num(pts[0][1][0] + ox), num(pts[0][1][1] + oy))
        return P(ease_expr([(t, v[0] + ox) for t, v in pts]), ease_expr([(t, v[1] + oy) for t, v in pts]))

    def wipe(self, name, tex, left, cy, t0, t1=None, d=12, size=1.0, grp=None, sound='wh1'):
        """tex revealed from its left edge (pixel x `left`, centre pixel y `cy`) over d frames"""
        c = self.c; c.g(grp or name); w, h = tsize(tex)
        fr = 'max(0.003,%s)' % sm('(time-%s)/%s' % (num(t0), num(d)))
        L = self.s.loader('L_' + name, tex)
        cr = c.add('Crop', name + 'Sapu', {'Input': Conn(L), 'XSize': Expr('(%d*%s)' % (w, fr)), 'YSize': h})
        cen = P('((%s+%s*%s)/%d)' % (num(left), fr, num(w * size / 2.0), W), num(py(cy)))
        bl = on(t0) if t1 is None else '(%s*%s)' % (on(t0), outk(t1, 6))
        self.img = place(self.s, self.img, name, cr, center=cen, size=size, blend=bl)
        if sound: self.sfx(sound, t0 - 2 if t0 >= 2 else 0, -18)
        return self.img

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

    def render(self, nodes, cm, name='R3D', halo=0.12, blend=None, refl=None, offset=None):
        """3D render merged onto the stage; halo = faint cool glow behind (separation on navy); refl = (floor_y, strength,
        node): mirrored copy under the phone; offset = Center expression moving the whole render in 2D"""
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
            k = cc_tint(c, name + 'HaloWarna', k, r=0.75, g=0.85, b=1.0)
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
        """silver light streak sweeping across the rendered phone only (render alpha as mask)"""
        c = self.c; c.g(name + '_%d' % t0); L = self.s.loader('L_%s%d' % (name, t0), 'streak.png')
        cx = slide(t0, d, -0.8, 1.8)
        m = merge(c, '%s%dM' % (name, t0), self.img, L, apply='Screen'); c.set(m, 'Center', Expr(P(cx, '0.5'), (0.5, 0.5)))
        c.set(m, 'EffectMask', Conn(rnode)); c.set(m, 'Blend', Expr('(0.8*%s*iif(time<%s,1,0))' % (on(t0), num(t0 + d))))
        self.img = m
        self.sfx('spark7', t0, -20)
        return m

    # ---------------- transitions
    def sweep_out(self, d=7, grp='Kilau_Potong_Keluar', sound=True):
        """silver streak enters before the cut (ends at the frame centre on the last frame)"""
        t0 = self.N - d; self.c.g(grp)
        self.img = self.s.layer(self.img, 'GoresKeluar', 'streak.png', center=P('(0.5+%s)' % slide(t0, d, -0.9, 0.0), '0.5'),
                                blend='(%s*0.9)' % on(t0), apply='Screen')
        if sound: self.sfx('spark3', t0 - 2, -18)
        return self.img

    def sweep_in(self, d=8, grp='Kilau_Potong_Masuk'):
        """the streak continues from the centre and leaves; a soft exposure lift at the cut"""
        self.c.g(grp)
        self.img = self.s.layer(self.img, 'GoresMasuk', 'streak.png', center=P('(0.5+%s)' % slide(0, d, 0.0, 0.9), '0.5'),
                                blend='(0.9*(1-%s))' % sm('time/%d' % d), apply='Screen')
        self.img = flash(self.s, self.img, 0, peak=0.18, d=6, grp=grp + '_Kilat', color=(0.9, 0.93, 1.0))
        return self.img

    def _tri(self, src, pre, aAe, aCe, ze, rye, ope):
        """the frame cut into three 360 px strips on planes that fill the view exactly (camera z 10), A folds onto M,
        C on top; returns the render merged over a fresh stage (blend = ope)"""
        c = self.c; s = self.s
        Hs = 2 * 10 * TH35; Ws = Hs * 360 / 1920.0
        Lb = s.loader('L_' + pre + 'Balik', 'tri_back.png'); st = {}
        for i, p in enumerate('AMC'):
            cr = c.add('Crop', pre + 'Potong' + p, {'Input': Conn(src), 'XOffset': 360 * i, 'XSize': 360, 'YSize': 1920})
            f = plane(c, pre + 'Muka' + p, Ws, Hs, img=cr)
            if p == 'M': st[p] = f; continue
            b = plane(c, pre + 'Punggung' + p, Ws, Hs, pos=(0, 0, -0.006), rot=(0, 180, 0), img=Lb)
            st[p] = merge3d(c, pre + 'Strip' + p, [f, b])
        A = move(s, st['A'], pos=(-Ws / 2, 0, 0), name=pre + 'PusatKiri')
        A = move(s, A, pos=(-Ws / 2, 0, '(0.012*%s/180)' % aAe), rot=(0, aAe, 0), name=pre + 'LipatKiri')
        C = move(s, st['C'], pos=(Ws / 2, 0, 0), name=pre + 'PusatKanan')
        C = move(s, C, pos=(Ws / 2, 0, '(0.024*(0-(%s))/180)' % aCe), rot=(0, aCe, 0), name=pre + 'LipatKanan')
        stk = merge3d(c, pre + 'Tumpuk', [A, st['M'], C])
        stk = move(s, stk, pos=(0, 0, ze), rot=(0, rye, 0), name=pre + 'Jauh')
        cm = camera(c, pre + 'Cam', 35, (0, 0, 10), (0, 0, 0))
        r = render3d(c, pre + 'R', merge3d(c, pre + 'Scene', [stk, cm]))
        fresh = s.loader('L_' + pre + 'Latar', 'bg.png'); fresh = s.layer(fresh, pre + 'Sorot', 'cone.png')
        sh = s.layer(fresh, pre + 'Bayang', 'tri_shadow.png', size='(1-0.6*%s)' % ('(0-%s)/14' % ze), blend=ope)
        out = merge(c, pre + 'M', sh, r); c.set(out, 'Blend', Expr(ope))
        return out

    def tri_out(self, t0=None, d=14, grp='Transisi_Lipat_Tiga_Keluar'):
        """end of a part: the frame folds into three (left strip first, right strip on top) and the stack recedes"""
        t0 = self.N - d if t0 is None else t0; self.c.g(grp)
        aA = '(180*%s)' % sm('(time-%s)/6' % num(t0)); aC = '(-180*%s)' % sm('(time-%s)/6' % num(t0 + 4))
        ze = '(-14*%s)' % sm('(time-%s)/6' % num(t0 + 8)); ry = '(28*%s)' % sm('(time-%s)/6' % num(t0 + 8))
        op = '(1-%s)' % sm('(time-%s)/4' % num(t0 + 10))
        out = self._tri(self.img, 'TriK', aA, aC, ze, ry, op)
        self.img = merge(self.c, 'TriKeluarM', self.img, out); self.c.set(self.img, 'Blend', Expr(on(t0)))
        self.sfx('page', t0, -10); self.sfx('switch', t0 + 6, -16); self.sfx('switch', t0 + 10, -16); self.sfx('wh2', t0 + 7, -14)
        return self.img

    def tri_in(self, d=12, grp='Transisi_Lipat_Tiga_Masuk'):
        """start of a part: a folded stack arrives and opens (right strip first, then left) into this scene"""
        self.c.g(grp)
        ze = '(-14*(1-%s))' % sm('time/6'); ry = '(-28*(1-%s))' % sm('time/6'); op = sm('time/3')
        aC = '(-180*(1-%s))' % sm('(time-4)/5'); aA = '(180*(1-%s))' % sm('(time-7)/5')
        out = self._tri(self.img, 'TriM', aA, aC, ze, ry, op)
        self.img = merge(self.c, 'TriMasukM', self.img, out); self.c.set(self.img, 'Blend', Expr('iif(time<%d,1,0)' % d))
        self.sfx('switch', 8, -16); self.sfx('switch', 11, -16)
        return self.img

    def done(self):
        finish(self.s, self.img)
        return save_scene(self.s)
