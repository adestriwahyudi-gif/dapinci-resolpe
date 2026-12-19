# rest.py - shared building blocks for adegan 4-16 (same look as the approved scenes 1-3)
# 3D stage (floor grid, light beam, night wall), crystal phone with violet glow + rim + floor reflection,
# keyed 3D camera, film look, and 2D helpers: pop-in layers, clip canvases (bars / fills / scrolling lists), captions.
from common import *

PH = 3.0; PW = PH * 1000 / 2127.0          # phone plane size (same as scenes 2-3)
LENS_MAIN = (-0.412, 1.077)                 # 40 MP main camera, local to the phone plane
PERI = (-0.409, 0.809)                      # periscope window
CY = py(1450)                               # caption line


def stage(s, wall='wall_hw.png', beam=0.8, wall2=None, mix2=None):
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


def phone(s, name, tex='phone_back_crystal.png', pos=(0, 0, 0), glow=True, rim=True, refl=True, gain=None, extra=None, tex_node=None, refl_op=None, vis=None):
    """phone on the stage; returns (Transform3D name, parts). gain: expression dims the phone texture.
    extra: list of 3D nodes (local to the phone plane) merged with the phone. tex_node: ready texture node instead of tex."""
    c = s.c; c.g(name)
    img = tex_node or s.loader('L_' + name, tex)
    if gain is not None:
        img = c.add('BrightnessContrast', name + 'Dim', {'Input': Conn(img), 'Gain': Expr(gain) if isinstance(gain, str) else gain})
    grp = []
    if glow: grp.append(plane(c, name + 'Glow', 4.6, 4.6, pos=(0, 0.2, -0.45), img=s.loader('L_' + name + 'Glow', 'glow_violet.png'), opacity=0.9))
    if rim: grp.append(plane(c, name + 'Rim', PW * 1300 / 1000.0, PH * 2427 / 2127.0, pos=(0, 0, -0.02), img=s.loader('L_' + name + 'Rim', 'phone_rim.png')))
    grp.append(plane(c, name + 'P', PW, PH, img=img))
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


def caps(s, img, n, spans):
    c = s.c
    for k, (t0, t1) in enumerate(spans, 1):
        c.g('Caption_%d' % k)
        img = s.layer(img, 'Cap%d' % k, 'a%02d_cap%d.png' % (n, k), center=(0.5, CY), size='(0.85+0.15*%s)' % pop_expr(t0, 8), blend=on(t0, t1))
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


def save_scene(s, n):
    print(s.save(B + 'tes/tes_adegan%d.comp' % n))
