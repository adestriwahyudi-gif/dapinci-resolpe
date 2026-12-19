# k3d.py - 3D building blocks shared by the 4-video job: a phone BODY with real front, back and sides (front/back views
# that adez asked for), keyed camera, projection of 3D points to screen, floor reflection.
# Body = front plane (screen texture) + back plane (back texture, seen from behind) + `layers` silhouette planes in the
# frame colour between them (rounded corners at any angle) + 4 straight edge strips (solid at edge-on views).
# All planes are unlit textured planes (OpenGL renderer, fast); shading lives in the textures.
from common import *


class HP:
    """phone geometry: mm sizes -> scene units (height PH units); textures are file names in 04_Edit/tex"""
    def __init__(self, wmm, hmm, tmm, rmm, front, back, frame, side_l, side_r, top, bottom, PH=3.0):
        self.PH = PH; self.k = PH / float(hmm)
        self.PW = wmm * self.k; self.TT = tmm * self.k; self.R = rmm * self.k
        self.front, self.back, self.frame = front, back, frame
        self.side_l, self.side_r, self.top, self.bottom = side_l, side_r, top, bottom

    def tex_px(self, x, y, texw=1000):
        """front/back texture pixel (texture width texw, height texw*H/W) -> local (x, y) on the face"""
        th = texw * self.PH / self.PW
        return ((x / float(texw) - 0.5) * self.PW, (0.5 - y / float(th)) * self.PH)


def body(s, hp, name, front=None, back=None, layers=6, sides=True, extra_back=None, extra_front=None, opacity=None):
    """phone body centred on its own origin, screen towards +Z. front/back: ready texture nodes (screen content) or None.
    extra_back / extra_front: lists of 3D nodes in body-local coords (camera bumps, LED planes...).
    opacity: expression 0..1 fading every plane. Returns the Merge3D node (wrap it in xform3d to move it)."""
    c = s.c; c.g(name)
    F = front or s.loader('L_' + name + 'Front', hp.front)
    Bk = back or s.loader('L_' + name + 'Back', hp.back)
    Fr = s.loader('L_' + name + 'Frame', hp.frame)
    PW, PH, TT, R = hp.PW, hp.PH, hp.TT, hp.R
    parts = [plane(c, name + 'FrontP', PW, PH, pos=(0, 0, TT / 2), img=F),
             plane(c, name + 'BackP', PW, PH, pos=(0, 0, -TT / 2), rot=(0, 180, 0), img=Bk)]
    for k in range(layers):
        z = -TT / 2 + TT * (k + 1) / float(layers + 1)
        parts.append(plane(c, name + 'Lyr%d' % k, PW * 0.999, PH * 0.999, pos=(0, 0, z), img=Fr))
    if sides:
        L1 = s.loader('L_' + name + 'SideL', hp.side_l); L2 = s.loader('L_' + name + 'SideR', hp.side_r)
        L3 = s.loader('L_' + name + 'Top', hp.top); L4 = s.loader('L_' + name + 'Bottom', hp.bottom)
        e = 0.985   # strips stop where the rounded corner starts
        parts += [plane(c, name + 'SideRP', TT, PH - 2 * R * e, pos=(PW / 2, 0, 0), rot=(0, 90, 0), img=L2),
                  plane(c, name + 'SideLP', TT, PH - 2 * R * e, pos=(-PW / 2, 0, 0), rot=(0, -90, 0), img=L1),
                  plane(c, name + 'TopP', PW - 2 * R * e, TT, pos=(0, PH / 2, 0), rot=(-90, 0, 0), img=L3),
                  plane(c, name + 'BottomP', PW - 2 * R * e, TT, pos=(0, -PH / 2, 0), rot=(90, 0, 0), img=L4)]
    if opacity is not None:
        for p_ in parts: c.set(p_, 'MtlStdInputs.Diffuse.Opacity', Expr(opacity))
    parts += (extra_back or []) + (extra_front or [])
    return merge3d(c, name + 'Body', parts)


def disc_stack(s, name, tex_side, tex_cap, d, h, center, z0, layers=5, cap_back=True):
    """raised round/rounded module on the BACK: `layers` copies of a side-colour silhouette from z0 down to z0-h and
    the cap texture on top (facing -Z). center = (x, y) body-local. d = width of the square textures in units."""
    c = s.c; out = []
    Ls = s.loader('L_' + name + 'Rim', tex_side); Lc = s.loader('L_' + name + 'Cap', tex_cap)
    for k in range(layers):
        z = z0 - h * (k + 1) / float(layers + 1)
        out.append(plane(c, name + 'R%d' % k, d, d, pos=(center[0], center[1], z), rot=(0, 180, 0), img=Ls))
    out.append(plane(c, name + 'CapP', d, d, pos=(center[0], center[1], z0 - h), rot=(0, 180, 0), img=Lc))
    return out


def anim(c, node, key, keys):
    """keys: number, expression string or [(frame, value)] eased"""
    if isinstance(keys, (int, float)): c.set(node, key, keys)
    elif isinstance(keys, str): c.set(node, key, Expr(keys))
    else: c.set(node, key, Expr(ease_expr(keys)))


def move(s, node, pos=None, rot=None, scale=None, name=None):
    """Transform3D around node; pos/rot = (x, y, z) where each item is a number, expression or [(f, v)] keys"""
    c = s.c
    xf = c.add('Transform3D', (name or node) + 'Xf', {'SceneInput': Conn(node)})
    for key, val in (('Translate', pos), ('Rotate', rot)):
        if val is None: continue
        for ax, v in zip('XYZ', val):
            if v not in (0, None): anim(c, xf, 'Transform3DOp.%s.%s' % (key, ax), v)
    if scale is not None: anim(c, xf, 'Transform3DOp.Scale.X', scale)
    return xf


def cam(s, pos, tgt, flen=35, grp='Kamera_3D', roll=None):
    """pos/tgt: [(frame, (x, y, z))] eased keys"""
    c = s.c; c.g(grp)
    cm = camera(c, 'Cam', flen, pos[0][1], tgt[0][1])
    for i, ax in enumerate('XYZ'):
        c.set(cm, 'Transform3DOp.Translate.' + ax, Expr(ease_expr([(t, v[i]) for t, v in pos])))
        c.set(cm, 'Transform3DOp.Target.' + ax, Expr(ease_expr([(t, v[i]) for t, v in tgt])))
    if roll is not None: anim(c, cm, 'Transform3DOp.Rotate.Z', roll)
    return cm


TH35 = 0.2125                               # tan(half vertical FOV) of the Fusion camera at 35 mm (measured)


def proj(cpos, ctgt, pt, flen=35):
    """Fusion screen coords (x, y) of 3D point pt seen by a camera at cpos looking at ctgt"""
    import numpy as np
    p, g, q = (np.array(v, float) for v in (cpos, ctgt, pt))
    f = g - p; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = q - p; x, y, z = d @ r, d @ u, d @ f; th = TH35 * 35.0 / flen
    return (0.5 + (x / z) / th * 960 / 1080.0, 0.5 + (y / z) / th * 0.5)


def proj_expr(pos, tgt, pt, flen=35):
    """Point expression following a keyed camera (same [(frame, xyz)] keys as cam())"""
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


def render(s, name, nodes, cm, grp=None, w=W, h=H):
    """Merge3D(nodes + camera) -> Renderer3D (OpenGL, sorted transparency)"""
    c = s.c
    if grp: c.g(grp)
    return render3d(c, name, merge3d(c, name + 'Scene', list(nodes) + [cm]), w, h)


def mirror(s, name, node, floor_y, blend=0.18, cm=None, fade=None):
    """floor reflection of `node` (a placed 3D object): mirrored below floor_y, rendered alone, faded.
    fade: optional expression multiplying the strength."""
    c = s.c
    r = c.add('Transform3D', name + 'Mirror', {'SceneInput': Conn(node), 'Transform3DOp.ScaleLock': 0, 'Transform3DOp.Scale.Y': -1,
                                                'Transform3DOp.Translate.Y': 2 * floor_y})
    img = render(s, name + 'ReflR', [r], cm)
    return img, ('(%s*%s)' % (num(blend), fade) if fade else blend)
