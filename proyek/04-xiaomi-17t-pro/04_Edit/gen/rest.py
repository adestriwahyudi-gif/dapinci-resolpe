# rest.py - shared building blocks for the Xiaomi 17T Pro scenes (copied from the approved Huawei P30 Pro pipeline)
# 3D stage (floor grid, light beam, night wall), crystal phone with violet glow + rim + floor reflection,
# keyed 3D camera, film look, and 2D helpers: pop-in layers, clip canvases (bars / fills / scrolling lists), captions.
from common import *

PH = 3.0; PW = PH * 1000 / 2093.0          # phone plane size (texture 1000 x 2093, prep_phone_x.py)
def lp(x, y): return ((x / 1000.0 - 0.5) * PW, (0.5 - y / 2093.0) * PH)   # texture px -> phone-plane local coords
LENS_MAIN = lp(244, 232); LENS_WIDE = lp(516, 232); LENS_TELE = lp(244, 508); LENS_SENS = lp(516, 508)
ISLAND = lp(380, 370)
PERI = LENS_TELE
TH35 = 0.2125                               # tan(half vertical FOV) of the Fusion camera at 35 mm (measured on a Huawei frame)
CY = py(1450)                               # caption line


def stage(s, wall='wall_ind.png', beam=0.8, wall2=None, mix2=None):
    """wall2/mix2: second wall texture faded in by expression mix2 (mood change inside a scene)"""
    c = s.c; c.g('Panggung')
    Lf = s.loader('L_floor', 'floor.png'); Lw = s.loader('L_wall', wall); Lbm = s.loader('L_beam', 'beam.png')
    parts = [plane(c, 'Wall', 18, 18, pos=(0, 3.0, -7), img=Lw),
             plane(c, 'Floor', 26, 26, pos=(0, -1.5, 0), rot=(-90, 0, 0), img=Lf)]
    if wall2:
        w2 = plane(c, 'Wall2', 18, 18, pos=(0, 3.0, -6.98), img=s.loader('L_wall2', wall2))
        c.set(w2, 'MtlStdInputs.Diffuse.Opacity', Expr(mix2)); parts.append(w2)
    b = plane(c, 'Beam', 4.5, 9, pos=(0, 2.6, -1.2), img=Lbm, opacity=beam if not isinstance(beam, str) else 0.8)
    if isinstance(beam, str): c.set(b, 'MtlStdInputs.Diffuse.Opacity', Expr(beam))
    parts.append(b)
    return parts


def phone(s, name, tex='phone_back_anon.png', pos=(0, 0, 0), glow=True, rim=True, refl=True, gain=None, extra=None, tex_node=None, refl_op=None, vis=None,
          side=False, glow_tex='glow_violet.png'):
    """phone on the stage; returns (Transform3D name, parts). gain: expression dims the phone texture.
    extra: list of 3D nodes (local to the phone plane) merged with the phone. tex_node: ready texture node instead of tex."""
    c = s.c; c.g(name)
    img = tex_node or s.loader('L_' + name, tex)
    if gain is not None:
        img = c.add('BrightnessContrast', name + 'Dim', {'Input': Conn(img), 'Gain': Expr(gain) if isinstance(gain, str) else gain})
    grp = []
    if glow: grp.append(plane(c, name + 'Glow', 4.6, 4.6, pos=(0, 0.2, -0.45), img=s.loader('L_' + name + 'Glow', glow_tex), opacity=0.9))
    if rim: grp.append(plane(c, name + 'Rim', PW * 1300 / 1000.0, PH * 2393 / 2093.0, pos=(0, 0, -0.02), img=s.loader('L_' + name + 'Rim', 'phone_rim.png')))
    grp.append(plane(c, name + 'P', PW, PH, img=img))
    if side:   # edge-on profile (8.25 mm): faces the camera when the phone's Rotate.Y = -90 (back to the left)
        grp.append(plane(c, name + 'Side', PH * 170 / 2093.0, PH, pos=(PW / 2, 0, 0), rot=(0, 90, 0), img=s.loader('L_' + name + 'Side', 'phone_side.png')))
    if vis is not None:                                       # vis: expression 0..1 fades the whole phone in
        for p_, op_ in zip(grp, ([0.9] if glow else []) + ([1.0] if rim else []) + [1.0]):
            c.set(p_, 'MtlStdInputs.Diffuse.Opacity', Expr('(%s*%s)' % (num(op_), vis)))
        refl_op = '(%s*%s)' % (refl_op or '0.15', vis)
    grp += extra or []
    xf = xform3d(c, name + 'Xf', merge3d(c, name + 'Grp', grp), pos=pos)
    parts = [xf]
    if refl:
        c.g(name + '_Pantulan')
        rp = plane(c, name + 'ReflP', PW, PH, img=img, opacity=0.15)
        if refl_op: c.set(rp, 'MtlStdInputs.Diffuse.Opacity', Expr(refl_op))   # phone rising through the floor: no mirror image yet
        r = xform3d(c, name + 'Refl', rp, scale=(1, -1, 1))
        for ax in 'XZ': c.set(r, 'Transform3DOp.Translate.' + ax, Expr('%s.Transform3DOp.Translate.%s' % (xf, ax)))
        c.set(r, 'Transform3DOp.Translate.Y', Expr('-3.0-%s.Transform3DOp.Translate.Y' % xf))
        c.set(r, 'Transform3DOp.Rotate.Y', Expr('%s.Transform3DOp.Rotate.Y' % xf))
        parts.insert(0, r)
    c.g(name)
    return xf, parts


def anim(c, node, key, keys):
    """keys: number, expression string or [(frame, value)] eased"""
    if isinstance(keys, (int, float)): c.set(node, key, keys)
    elif isinstance(keys, str): c.set(node, key, Expr(keys))
    else: c.set(node, key, Expr(ease_expr(keys)))


def cam(s, pos, tgt, flen=35):
    """pos/tgt: [(frame, (x, y, z))] eased keys"""
    c = s.c; c.g('Kamera_3D')
    cm = camera(c, 'Cam', flen, pos[0][1], tgt[0][1])
    for i, ax in enumerate('XYZ'):
        c.set(cm, 'Transform3DOp.Translate.' + ax, Expr(ease_expr([(t, v[i]) for t, v in pos])))
        c.set(cm, 'Transform3DOp.Target.' + ax, Expr(ease_expr([(t, v[i]) for t, v in tgt])))
    return cm


def finish3d(s, parts, dim=None, glow_gain=0.7):
    """render + soft glow + vignette (+ optional dim expression for 2D-heavy moments) + film look"""
    c = s.c; c.g('Render_3D')
    img = softglow(c, 'Glow', render3d(c, 'Render3D', merge3d(c, 'Scene', parts)), size=18, gain=glow_gain, threshold=0.55)
    if dim is not None:
        img = c.add('BrightnessContrast', 'BgDim', {'Input': Conn(img), 'Gain': Expr(dim)})
    img = merge(c, 'VigM', img, vignette(c, strength=0.55, inner=0.45))
    c.g('Film_Look')
    return s.film(img, blend=0.55, grain=0.1)


def outk(t1, d=5):
    """1 -> 0 shrink starting d frames before t1"""
    return '(1-%s)' % sm('(time-%s)/%s' % (num(t1 - d), num(d)))


def pop(s, img, grp, name, tex, center, t0, t1=None, size=1.0, dur=8, out=5, blend=None):
    """PNG pops in at t0 (elastic), shrinks away before t1. center: tuple or expression string"""
    c = s.c; c.g(grp)
    sz = '(%s*%s%s)' % (num(size), pop_expr(t0, dur), '' if t1 is None or not out else '*' + outk(t1, out))
    bl = blend if blend is not None else on(t0, t1)
    return s.layer(img, name, tex, center=center, size=sz, blend=bl)


def cap_fit(fn):
    """scale that keeps a caption PNG (40 px pad each side) inside the 1080 px frame with a 30 px margin"""
    from PIL import Image
    w = Image.open(TEX + fn).size[0]
    return min(1.0, (1080 - 60) / float(w - 80))


def caps(s, img, n, spans, y=None):
    c = s.c
    for k, (t0, t1) in enumerate(spans, 1):
        c.g('Caption_%d' % k); fn = 'a%02d_cap%d.png' % (n, k)
        img = s.layer(img, 'Cap%d' % k, fn, center=(0.5, CY if y is None else py(y)), size='(%s*(0.85+0.15*%s))' % (num(cap_fit(fn)), pop_expr(t0, 8)), blend=on(t0, t1))
    return img


def clip(s, name, w, h, fg, center, size=1.0):
    """fg merged onto a transparent w x h canvas: whatever leaves the canvas is cut off (bars, fills, scrolling lists)"""
    c = s.c
    cv = bg(c, name + 'Canvas', w, h, alpha=0.0)
    m = merge(c, name + 'Clip', cv, fg)
    c.set(m, 'Center', Expr(center, (0.5, 0.5)) if isinstance(center, str) else center)
    if size != 1.0: c.set(m, 'Size', Expr(size) if isinstance(size, str) else size)
    # 2026-12-04: Merge keeps the foreground outside the canvas (out-of-frame data); Crop throws it away
    return c.add('Crop', name + 'Crop', {'Input': Conn(m), 'XSize': w, 'YSize': h})


def place(s, img, name, node, center, size=1.0, blend=None):
    c = s.c; m = merge(c, name + 'M', img, node)
    c.set(m, 'Center', Expr(center, (0.5, 0.5)) if isinstance(center, str) else center)
    if size != 1.0: c.set(m, 'Size', Expr(size) if isinstance(size, str) else size)
    if blend is not None: c.set(m, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
    return m


def label(s, name, txt, center, size=0.06, color=(1, 1, 1), expr=None, sizeexpr=None):
    c = s.c
    t = text(c, name, txt, W, H, center=center if not isinstance(center, str) else (0.5, 0.5), size=size, color=color, expr=expr)
    if isinstance(center, str): c.set(t, 'Center', Expr(center, (0.5, 0.5)))
    if sizeexpr: c.set(t, 'Size', Expr(sizeexpr))
    return t


def badge_counter(s, img, grp, center, t0, t1, fmt_expr, size=1.0, ts=0.09):
    """red disc (scene 2 style) with a live number"""
    c = s.c; c.g(grp)
    BP = '(%s*%s*%s)' % (num(size), pop_expr(t0, 10), outk(t1))
    img = s.layer(img, grp + 'Disc', 'badge_red.png', center=center, size=BP, blend=on(t0, t1))
    t = label(s, grp + 'Num', '', center, ts, expr=fmt_expr, sizeexpr='(%s*%s)' % (num(ts), BP))
    img = merge(c, grp + 'NumM', img, t); c.set(img, 'Blend', Expr(on(t0, t1)))
    return img


def ring_burst(s, name, x, y, z, t0, n=3, gap=8, period=26, scale=(0.3, 1.8), until=None, tex='ring_y.png', size=1.0):
    """3D rings radiating from a point (repeating every period frames) - local coordinates of the caller"""
    c = s.c; Lr = s.loader('L_' + name, tex); out = []
    for k in range(n):
        a = t0 + gap * k
        fr = '((time-%d)/%d-floor((time-%d)/%d))' % (a, period, a, period)
        p = plane(c, '%s%d' % (name, k), size, size, pos=(x, y, z + 0.002 * k), img=Lr)
        c.set(p, 'Transform3DOp.Scale.X', Expr('(%s+%s*%s)' % (num(scale[0]), num(scale[1] - scale[0]), fr)))
        op = '(%s*(1-%s))' % (on(a), fr)
        if until is not None: op = '(%s*%s)' % (op, cl('(%s-time)/5' % num(until)))
        c.set(p, 'MtlStdInputs.Diffuse.Opacity', Expr(op)); out.append(p)
    return out


def shake(t0, amp=0.012, d=8):
    """2D offset expression (decaying shake) to add to a centre coordinate"""
    return '(%s*%s*exp(-(time-%s)/%s)*sin((time-%s)*2.6))' % (on(t0), num(amp), num(t0), num(d / 3.0), num(t0))


def proj(cpos, ctgt, pt, flen=35):
    """Fusion screen coords (x, y) of 3D point pt seen by a camera at cpos looking at ctgt"""
    import numpy as np
    p, g, q = (np.array(v, float) for v in (cpos, ctgt, pt))
    f = g - p; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = q - p; x, y, z = d @ r, d @ u, d @ f; th = TH35 * 35.0 / flen
    return (0.5 + (x / z) / th * 960 / 1080.0, 0.5 + (y / z) / th * 0.5)


def proj_expr(pos, tgt, pt, flen=35):
    """Point expression following a keyed camera (pos/tgt: same [(frame, xyz)] keys as cam()); eased like the camera"""
    ts = sorted(set([t for t, _ in pos] + [t for t, _ in tgt]))
    def at(keys, t):
        if t <= keys[0][0]: return keys[0][1]
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if t0 <= t <= t1:
                k = (t - t0) / float(t1 - t0); k = k * k * (3 - 2 * k)
                return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
        return keys[-1][1]
    pts = [(t, proj(at(pos, t), at(tgt, t), pt, flen)) for t in ts]
    if len(pts) == 1: return P(num(pts[0][1][0]), num(pts[0][1][1]))
    return P(ease_expr([(t, v[0]) for t, v in pts]), ease_expr([(t, v[1]) for t, v in pts]))


def save_scene(s, n):
    # adez 2026-12-04 "tambahkan jeda": pauses_x.json lengthens the scene and slows its clock inside each pause window;
    # the scene scripts keep their original frame numbers (event times stay word-synced through the remap).
    import json as _j
    pj = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pauses_x.json')
    if os.path.exists(pj) and not os.environ.get('NO_PAUSES'):
        from pauses_x import remap_expr
        ps = _j.load(open(pj))['pauses'].get(str(n), [])
        if ps:
            s.n += sum(E for w, E, f, v in ps); s.c.n = s.n
            s.remap = lambda x: remap_expr(ps, x)
    print(s.save(B + 'comp/adegan_%02d.comp' % n))
