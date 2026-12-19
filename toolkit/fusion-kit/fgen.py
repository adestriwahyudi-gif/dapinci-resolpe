# fgen.py - tiny Fusion .comp writer (shared by the 4-video job, copied from the Xiaomi 17T Pro pipeline).
import math, re

FPS = 30
W, H = 1080, 1920


def lua_str(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'


def num(v):
    if isinstance(v, bool):
        return '1' if v else '0'
    if isinstance(v, int):
        return str(v)
    v = float(v)
    if abs(v - round(v)) < 1e-9 and abs(v) < 1e12:
        return str(int(round(v)))
    return ('%.6f' % v).rstrip('0').rstrip('.')


class FuID:
    def __init__(self, s): self.s = s


class Conn:
    def __init__(self, op, src='Output'): self.op, self.src = op, src


class Expr:
    # '--' starts a Lua comment (a - -0.5 written as a--0.5 silently drops the rest): keep a space between them
    def __init__(self, e, value=None): self.e, self.value = (e.replace('--', '- -') if isinstance(e, str) else e), value


class Anim:
    """Number keyframes. keys = [(frame, value)] ; mode 'smooth' (continuous, eased ends), 'ease' (stop at each key), 'linear'."""
    def __init__(self, keys, mode='smooth'):
        self.keys = sorted([(int(round(k[0])), float(k[1])) for k in keys])
        self.mode = mode


class Poly:
    def __init__(self, pts, closed=True): self.pts, self.closed = pts, closed


class Grad:
    def __init__(self, stops): self.stops = stops  # [(pos, (r,g,b,a))]


def ser_val(v):
    if isinstance(v, FuID):
        return 'FuID { %s }' % lua_str(v.s)
    if isinstance(v, (bool, int, float)):
        return num(v)
    if isinstance(v, str):
        return lua_str(v)
    if isinstance(v, (tuple, list)):
        return '{ ' + ', '.join(num(x) for x in v) + ' }'
    if isinstance(v, Poly):
        pts = []
        for p in v.pts:
            if len(p) == 2:
                pts.append('{ Linear = true, X = %s, Y = %s, LX = 0, LY = 0, RX = 0, RY = 0 }' % (num(p[0]), num(p[1])))
            else:
                pts.append('{ X = %s, Y = %s, LX = %s, LY = %s, RX = %s, RY = %s }' % tuple(num(x) for x in p[:6]))
        return 'Polyline { Closed = %s, Points = { %s } }' % ('true' if v.closed else 'false', ', '.join(pts))
    if isinstance(v, Grad):
        cs = ', '.join('[%s] = { %s }' % (num(p), ', '.join(num(x) for x in c)) for p, c in v.stops)
        return 'Gradient { Colors = { %s } }' % cs
    raise TypeError('cannot serialise %r' % (v,))


def spline_text(name, a, color=(255, 128, 0)):
    ks = a.keys
    lines = []
    n = len(ks)
    for i, (t, v) in enumerate(ks):
        parts = [num(v)]
        # slope at key
        if a.mode == 'linear':
            sl_in = (v - ks[i - 1][1]) / (t - ks[i - 1][0]) if i > 0 else 0.0
            sl_out = (ks[i + 1][1] - v) / (ks[i + 1][0] - t) if i < n - 1 else 0.0
        elif a.mode == 'smooth' and 0 < i < n - 1:
            s = (ks[i + 1][1] - ks[i - 1][1]) / (ks[i + 1][0] - ks[i - 1][0])
            # avoid overshoot when key is a local extremum
            if (ks[i + 1][1] - v) * (v - ks[i - 1][1]) <= 0:
                s = 0.0
            sl_in = sl_out = s
        else:
            sl_in = sl_out = 0.0
        if i > 0:
            dt = (t - ks[i - 1][0]) / 3.0
            parts.append('LH = { %s, %s }' % (num(t - dt), num(v - sl_in * dt)))
        if i < n - 1:
            dt = (ks[i + 1][0] - t) / 3.0
            parts.append('RH = { %s, %s }' % (num(t + dt), num(v + sl_out * dt)))
        lines.append('\t\t\t\t[%d] = { %s },' % (t, ', '.join(parts)))
    return ('\t\t%s = BezierSpline {\n\t\t\tSplineColor = { Red = %d, Green = %d, Blue = %d },\n\t\t\tNameSet = true,\n'
            '\t\t\tKeyFrames = {\n%s\n\t\t\t}\n\t\t},\n') % (name, color[0], color[1], color[2], '\n'.join(lines))


# ---------- expression helpers (all in frames, `time` = comp frame) ----------
def ex(v):
    """expression text for an Expr / number / string"""
    if isinstance(v, Expr):
        return v.e
    if isinstance(v, (int, float)):
        return num(v)
    return str(v)


def clamp01(x):
    return 'min(max(%s,0),1)' % x


def ss(x):  # smoothstep of already-clamped expression string
    return '(%s*%s*(3-2*%s))' % (x, x, x)


def ease_expr(keys):
    """piecewise smoothstep through [(frame, value)], returns expression string"""
    keys = sorted(keys)
    s = num(keys[0][1])
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if abs(vb - va) < 1e-12:
            continue
        x = clamp01('(time-%s)/%s' % (num(ta), num(max(tb - ta, 1e-3))))
        s += '+(%s)*%s' % (num(vb - va), ss(x))
    return '(%s)' % s   # parenthesised so callers can write 1-ease or a-2*ease safely


def pop_expr(t0, dur=10, overshoot=True):
    """0 -> 1 scale pop starting at frame t0 (elastic)."""
    assert t0 >= 0, 'negative t0 would write "time--x", which Lua reads as a comment'
    if overshoot:
        return 'iif(time<%s,0,1-exp(-(time-%s)/%s)*cos((time-%s)*%s))' % (num(t0), num(t0), num(dur / 3.0), num(t0), num(4.4 / dur))
    return clamp01('(time-%s)/%s' % (num(t0), num(dur)))


def window_expr(t_in, t_out, fade=4):
    """1 inside [t_in, t_out] with short fades, 0 outside"""
    return '(%s*%s)' % (clamp01('(time-%s)/%s' % (num(t_in), num(fade))), clamp01('(%s-time)/%s' % (num(t_out), num(fade))))


def iif_tree(items, default='""', var='time'):
    """items: sorted [(t_start, expr_string)], returns nested iif picking the last item with t_start<=time"""
    if not items:
        return default
    if len(items) == 1:
        t, e = items[0]
        return 'iif(%s<%s,%s,%s)' % (var, num(t), default, e)
    mid = len(items) // 2
    left = iif_tree(items[:mid], default, var)
    right = iif_tree(items[mid:], items[mid - 1][1], var)
    return 'iif(%s<%s,%s,%s)' % (var, num(items[mid][0]), left, right)


class Comp:
    def __init__(self, nframes, w=W, h=H):
        self.n = int(nframes)
        self.w, self.h = w, h
        self.tools = []  # [name, type, inputs(dict), pos]
        self.byname = {}
        self.splines = []
        self.out_src = None
        self._x = 0
        self._y = 0
        self.grp = None   # current Fusion group (adez 2026-12-04: one named group per asset)

    def g(self, name):
        """tools added from now on go into the Fusion group 'name' (None = top level)"""
        self.grp = name

    def uniq(self, base):
        base = re.sub(r'[^A-Za-z0-9_]', '_', base)
        if base[0].isdigit():
            base = 'N' + base
        if base not in self.byname:
            return base
        i = 2
        while '%s_%d' % (base, i) in self.byname:
            i += 1
        return '%s_%d' % (base, i)

    def add(self, typ, name, inputs=None, pos=None):
        name = self.uniq(name)
        if pos is None:
            pos = (self._x, self._y)
            self._y += 33
            if self._y > 33 * 40:
                self._y = 0
                self._x += 110
        t = [name, typ, dict(inputs or {}), pos, self.grp]
        self.tools.append(t)
        self.byname[name] = t
        return name

    def set(self, name, key, val):
        self.byname[name][2][key] = val

    def output(self, src):
        self.out_src = src

    def text(self, extra_top='', extra_groups=None):
        """extra_top / extra_groups[group] = ready-made tool text (loaders) placed at top level / inside that group.
        Groups are plain GroupOperators: tools inside keep direct SourceOp links to tools outside (tested in Resolve 21.1)."""
        extra_groups = extra_groups or {}
        out = []
        last = self.n - 1
        out.append('Composition {\n\tCurrentTime = 0,\n\tRenderRange = { 0, %d },\n\tGlobalRange = { 0, %d },\n' % (last, last))
        out.append('\tCurrentID = %d,\n\tPlaybackUpdateMode = 0,\n\tStereoMode = false,\n\tVersion = "DaVinci Resolve Studio 21.1.0.0014",\n'
                   '\tSavedOutputs = 0,\n\tHeldTools = 0,\n\tDisabledTools = 0,\n\tLockedTools = 0,\n\tAudioOffset = 0,\n\tResumable = true,\n'
                   '\tOutputClips = {\n\t},\n\tTools = {\n' % (len(self.tools) + 10))
        spl = []
        order = []
        for t in self.tools:
            if t[4] and t[4] not in order: order.append(t[4])
        for gname in extra_groups:
            if gname and gname not in order: order.append(gname)
        out.append(extra_top)
        body_of = {g: [] for g in order}; top = []
        for t in self.tools:
            (body_of[t[4]] if t[4] else top).append(t)
        def tool_text(name, typ, inputs, pos, ind):
            o = []
            o.append('%s%s = %s {\n%s\tInputs = {\n' % (ind, name, typ, ind))
            for k, v in inputs.items():
                key = k if re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', k) else '["%s"]' % k
                if isinstance(v, Conn):
                    body = 'Input { SourceOp = %s, Source = %s, }' % (lua_str(v.op), lua_str(v.src))
                elif isinstance(v, Anim):
                    sn = name + re.sub(r'[^A-Za-z0-9]', '', k)
                    spl.append(spline_text(sn, v))
                    body = 'Input { SourceOp = %s, Source = "Value", }' % lua_str(sn)
                elif isinstance(v, Expr):
                    body = 'Input { %sExpression = %s, }' % (('Value = %s, ' % ser_val(v.value)) if v.value is not None else '', lua_str(v.e))
                else:
                    body = 'Input { Value = %s, }' % ser_val(v)
                o.append('%s\t\t%s = %s,\n' % (ind, key, body))
            o.append('%s\t},\n%s\tViewInfo = OperatorInfo { Pos = { %d, %d } },\n%s},\n' % (ind, ind, pos[0], pos[1], ind))
            return ''.join(o)
        for t in top:
            out.append(tool_text(t[0], t[1], t[2], t[3], '\t\t'))
        for gi, gname in enumerate(order):
            inner = ''.join(tool_text(t[0], t[1], t[2], t[3], '\t\t\t\t') for t in body_of[gname])
            lastt = body_of[gname][-1][0] if body_of[gname] else None
            outs = ('\t\t\t\tMainOutput1 = InstanceOutput { SourceOp = %s, Source = "Output", },\n' % lua_str(lastt)) if lastt else ''
            out.append('\t\t%s = GroupOperator {\n\t\t\tNameSet = true,\n\t\t\tInputs = ordered() {\n\t\t\t},\n\t\t\tOutputs = {\n%s\t\t\t},\n'
                       '\t\t\tViewInfo = GroupInfo { Pos = { %d, %d }, Flags = { AllowPan = false, AutoSnap = true, RemoveRouters = true }, '
                       'Size = { 220, 120, 110, 22 }, Direction = "Horizontal", PipeStyle = "Direct", Scale = 1, Offset = { 0, 0 } },\n'
                       '\t\t\tTools = ordered() {\n%s%s\t\t\t},\n\t\t},\n' % (gname, outs, 160 * (gi % 6), 66 * (gi // 6), extra_groups.get(gname, ''), inner))
        out.extend(spl)
        if self.out_src:
            out.append('\t\tMediaOut1 = MediaOut {\n\t\t\tInputs = {\n\t\t\t\tIndex = Input { Value = "0", },\n'
                       '\t\t\t\tInput = Input { SourceOp = %s, Source = "Output", },\n\t\t\t},\n'
                       '\t\t\tViewInfo = OperatorInfo { Pos = { %d, %d } },\n\t\t},\n' % (lua_str(self.out_src), self._x + 220, 0))
        out.append('\t},\n\tFrames = {\n\t},\n\tPrefs = {\n\t\tComp = {\n\t\t\tFrameFormat = {\n\t\t\t\tWidth = %d,\n\t\t\t\tHeight = %d,\n'
                   '\t\t\t\tRate = %d,\n\t\t\t\tDepthFull = 3,\n\t\t\t\tDepthPreview = 3,\n\t\t\t\tDepthInteractive = 3,\n\t\t\t},\n'
                   '\t\t\tUnsorted = {\n\t\t\t\tGlobalEnd = %d\n\t\t\t},\n\t\t}\n\t},\n}\n' % (self.w, self.h, FPS, last))
        return ''.join(out)

    def save(self, path):
        with open(path, 'w', encoding='utf-8') as f:
            f.write(self.text())
        return path


# ======================= builder helpers =======================
def gen_common(c, w, h):
    return {'GlobalIn': 0, 'GlobalOut': c.n - 1, 'UseFrameFormatSettings': 0, 'Width': w, 'Height': h}


def pm(color, a):
    """premultiply: Fusion treats the RGB we pass as already premultiplied by alpha (a straight color with low alpha
    renders far too bright - the cloudy chalk / white wall bug of test 3)"""
    return (color[0] * a, color[1] * a, color[2] * a)


def bg(c, name, w, h, color=(0, 0, 0), alpha=1.0, grad=None, gtype='Linear', start=(0.5, 0), end=(0.5, 1)):
    i = gen_common(c, w, h)
    if grad is None:
        r, g, b = pm(color, alpha)
        i.update({'TopLeftRed': r, 'TopLeftGreen': g, 'TopLeftBlue': b, 'TopLeftAlpha': alpha})
    else:
        grad = [(t, pm(col[:3], col[3]) + (col[3],)) for t, col in grad]
        i.update({'Type': FuID('Gradient'), 'GradientType': FuID(gtype), 'Start': start, 'End': end, 'Gradient': Grad(grad)})
    return c.add('Background', name, i)


def noise(c, name, w, h, scale=10, detail=4, contrast=1, bright=0, c1=(0, 0, 0, 0), c2=(1, 1, 1, 1), seethe=0, seed_center=(0.5, 0.5)):
    i = gen_common(c, w, h)
    c1, c2 = pm(c1, c1[3]) + (c1[3],), pm(c2, c2[3]) + (c2[3],)
    i.update({'Detail': detail, 'Contrast': contrast, 'Brightness': bright, 'XScale': scale, 'YScale': scale, 'Center': seed_center,
              'Color1Red': c1[0], 'Color1Green': c1[1], 'Color1Blue': c1[2], 'Color1Alpha': c1[3],
              'Color2Red': c2[0], 'Color2Green': c2[1], 'Color2Blue': c2[2], 'Color2Alpha': c2[3]})
    if seethe:
        i['SeetheRate'] = seethe
    return c.add('FastNoise', name, i)


def text(c, name, s, w, h, center=(0.5, 0.5), size=0.08, font='Poppins', style='Bold', color=(1, 1, 1), alpha=1.0,
         anchor=0, vanchor=0, tracking=None, shadow=None, outline=None, expr=None, linespacing=None):
    i = gen_common(c, w, h)
    i.update({'StyledText': s if expr is None else Expr(expr, s), 'Font': font, 'Style': style, 'Size': size, 'Center': center,
              'Red1': color[0], 'Green1': color[1], 'Blue1': color[2], 'Alpha1': alpha})
    if anchor:
        i['HorizontalLeftCenterRight'] = anchor
        i['HorizontalJustificationNew'] = 0 if anchor < 0 else 1
    if vanchor:
        i['VerticalTopCenterBottom'] = vanchor
    if tracking is not None:
        i['CharacterSpacingClone'] = tracking
    if linespacing is not None:
        i['LineSpacingClone'] = linespacing
    if outline:  # (thickness, (r,g,b))
        th, col = outline
        i.update({'Enabled2': 1, 'Thickness2': th, 'Red2': col[0], 'Green2': col[1], 'Blue2': col[2], 'Alpha2': 1})
    if shadow:  # (offx, offy, soft, alpha)
        ox, oy, soft, a = shadow
        i.update({'Enabled3': 1, 'Red3': 0, 'Green3': 0, 'Blue3': 0, 'Alpha3': a, 'Offset3': (ox, oy),
                  'SoftnessX3': soft, 'SoftnessY3': soft})
    return c.add('TextPlus', name, i)


def _shape(c, typ, name, x, y, w, h, color, alpha=1.0, angle=0, opacity=1.0, extra=None):
    r, g, b = pm(color, alpha)
    i = {'Translate.X': x, 'Translate.Y': y, 'Width': w, 'Height': h, 'Angle': angle,
         'Red': r, 'Green': g, 'Blue': b, 'Alpha': alpha, 'Opacity': opacity}
    if extra:
        i.update(extra)
    return c.add(typ, name, i)


def rect(c, name, x, y, w, h, color, radius=0, alpha=1.0, angle=0, opacity=1.0, border=0):
    ex = {'CornerRadius': radius}
    if border:
        ex.update({'Solid': 0, 'BorderWidth': border})
    return _shape(c, 'sRectangle', name, x, y, w, h, color, alpha, angle, opacity, ex)


def ell(c, name, x, y, w, h, color, alpha=1.0, angle=0, opacity=1.0, border=0, write=None):
    ex = {}
    if border:
        ex.update({'Solid': 0, 'BorderWidth': border})
    if write:
        ex.update({'WritePosition': write[0], 'WriteLength': write[1]})
    return _shape(c, 'sEllipse', name, x, y, w, h, color, alpha, angle, opacity, ex)


def ngon(c, name, x, y, w, h, color, sides=3, angle=0, alpha=1.0):
    return _shape(c, 'sNGon', name, x, y, w, h, color, alpha, angle, 1.0, {'Sides': sides})


def tri(c, name, x, y, w, h, color, angle=0, alpha=1.0):
    """triangle inscribed in a w x h box, apex up at angle 0, rotated by angle (deg) - replaces sNGon"""
    pts = []
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for a in (90, 210, 330):
        px, py = 0.5 * w * math.cos(math.radians(a)), 0.5 * h * math.sin(math.radians(a))
        pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
    return poly(c, name, pts, color, alpha=alpha)


def poly(c, name, pts, color, alpha=1.0, closed=True, border=0, center=(0, 0), size=1.0, rot=0):
    r, g, b = pm(color, alpha)
    i = {'Polyline': Poly(pts, closed), 'Red': r, 'Green': g, 'Blue': b, 'Alpha': alpha, 'Center': center, 'Size': size, 'ZRotation': rot}
    if border or not closed:
        i.update({'Solid': 0, 'BorderWidth': border or 0.01})
    return c.add('sPolygon', name, i)


def smerge(c, name, inputs):
    i = {}
    for k, s in enumerate(inputs):
        i['Input%d' % (k + 1)] = Conn(s)
    return c.add('sMerge', name, i)


def strans(c, name, inp, dx=0, dy=0, sx=1, sy=1, rot=0, px=0, py=0):
    return c.add('sTransform', name, {'Input': Conn(inp), 'XOffset': dx, 'YOffset': dy, 'XSize': sx, 'YSize': sy,
                                      'ZRotation': rot, 'XPivot': px, 'YPivot': py})


def sgrid(c, name, inp, nx, ny, dx, dy):
    return c.add('sGrid', name, {'Input': Conn(inp), 'CellsX': nx, 'CellsY': ny, 'XOffset': dx, 'YOffset': dy})


def soutline(c, name, inp, th, color=(0.06, 0.05, 0.05)):
    o = c.add('sOutline', name, {'Input': Conn(inp), 'Thickness': th})
    return c.add('sChangeStyle', name + 'Col', {'Input': Conn(o), 'Red': color[0], 'Green': color[1], 'Blue': color[2], 'Alpha': 1})


SS_DEFAULT = 8


def srender(c, name, inp, w, h, ss=None):
    i = gen_common(c, w, h)
    i['Input'] = Conn(inp)
    i['ShapeRasterizer.Supersampling'] = ss or SS_DEFAULT
    return c.add('sRender', name, i)


def tile(c, name, inp, nx, ny, center=(0.5, 0.5)):
    """repeat an image nx*ny times inside its own frame (Transform with wrapped edges)"""
    return c.add('Transform', name, {'Input': Conn(inp), 'UseSizeAndAspect': 0, 'XSize': 1.0 / nx, 'YSize': 1.0 / ny,
                                     'Edges': 1, 'Center': center})


def merge(c, name, bgn, fgn, center=(0.5, 0.5), size=1.0, angle=0, blend=1.0, apply=None, op=None):
    i = {'Background': Conn(bgn), 'Foreground': Conn(fgn)}
    if center != (0.5, 0.5):
        i['Center'] = center
    if size != 1.0:
        i['Size'] = size
    if angle:
        i['Angle'] = angle
    if blend != 1.0:
        i['Blend'] = blend
    if apply:
        i['ApplyMode'] = FuID(apply)
    if op:
        i['Operator'] = FuID(op)
    return c.add('Merge', name, i)


def stack(c, name, base, layers):
    """merge a list of foreground images (or (img, kwargs)) onto base"""
    cur = base
    for k, l in enumerate(layers):
        if isinstance(l, tuple):
            cur = merge(c, '%s%d' % (name, k + 1), cur, l[0], **l[1])
        else:
            cur = merge(c, '%s%d' % (name, k + 1), cur, l)
    return cur


def xform(c, name, inp, center=(0.5, 0.5), size=1.0, angle=0, pivot=None, blend=None):
    i = {'Input': Conn(inp), 'Center': center, 'Size': size, 'Angle': angle}
    if pivot:
        i['Pivot'] = pivot
    if blend is not None:
        i['Blend'] = blend
    return c.add('Transform', name, i)


def vignette(c, strength=0.30, inner=0.60, name='Vignette'):
    """radial darkening that only touches the frame edges. Fusion measures the radius in frame-width units, so the
    end point sits at the half-diagonal of the 9:16 frame (1.02). Test 3 used 0.62 -> everything 670 px from the
    centre got 55% darker (grey wall, grey faces)."""
    r = math.hypot(0.5, 0.5 * H / float(W))
    return bg(c, name, W, H, grad=[(0, (0, 0, 0, 0)), (inner, (0, 0, 0, 0)), (1, (0, 0, 0, strength))], gtype='Radial',
              start=(0.5, 0.5), end=(0.5 + r, 0.5))


def bloom(c, inp, gain=0.32, threshold=0.86, size=30, name='Bloom'):
    return softglow(c, name, inp, size=size, gain=gain, threshold=threshold)


def blur(c, name, inp, size, alpha=True):
    i = {'Input': Conn(inp), 'XBlurSize': size}
    return c.add('Blur', name, i)


def softglow(c, name, inp, size=20, gain=1.0, threshold=0.6, blend=1.0):
    return c.add('SoftGlow', name, {'Input': Conn(inp), 'XGlowSize': size, 'Gain': gain, 'Threshold': threshold, 'Blend': blend})


def bc(c, name, inp, gain=1.0, sat=1.0, gamma=1.0, contrast=0.0, bright=0.0, lift=0.0, alpha_too=False):
    i = {'Input': Conn(inp), 'Gain': gain, 'Saturation': sat, 'Gamma': gamma, 'Contrast': contrast, 'Brightness': bright, 'Lift': lift}
    return c.add('BrightnessContrast', name, i)


def cc_tint(c, name, inp, r=1.0, g=1.0, b=1.0):
    return c.add('ColorCorrector', name, {'Input': Conn(inp), 'MasterRedGain': r, 'MasterGreenGain': g, 'MasterBlueGain': b})


# ---------- 3D ----------
def tr3(i, pos=(0, 0, 0), rot=(0, 0, 0), scale=None):
    for ax, v in zip('XYZ', pos):
        if v != 0:
            i['Transform3DOp.Translate.' + ax] = v
    for ax, v in zip('XYZ', rot):
        if v != 0:
            i['Transform3DOp.Rotate.' + ax] = v
    if scale is not None:
        if isinstance(scale, (tuple, list)):
            i['Transform3DOp.ScaleLock'] = 0
            for ax, v in zip('XYZ', scale):
                i['Transform3DOp.Scale.' + ax] = v
        else:
            i['Transform3DOp.Scale.X'] = scale
    return i


def plane(c, name, w, h, pos=(0, 0, 0), rot=(0, 0, 0), img=None, color=(1, 1, 1), opacity=1.0, scale=None):
    i = {'SurfacePlaneInputs.SizeLock': 0, 'SurfacePlaneInputs.Width': w, 'SurfacePlaneInputs.Height': h,
         'SurfacePlaneInputs.SubdivisionWidth': 1, 'SurfacePlaneInputs.SubdivisionHeight': 1}
    if img:
        i['MaterialInput'] = Conn(img)
    if color != (1, 1, 1):
        i.update({'MtlStdInputs.Diffuse.Color.Red': color[0], 'MtlStdInputs.Diffuse.Color.Green': color[1], 'MtlStdInputs.Diffuse.Color.Blue': color[2]})
    if opacity != 1.0:
        i['MtlStdInputs.Diffuse.Opacity'] = opacity
    tr3(i, pos, rot, scale)
    return c.add('Shape3D', name, i)


def merge3d(c, name, inputs, pos=(0, 0, 0), rot=(0, 0, 0), scale=None):
    i = {}
    for k, s in enumerate(inputs):
        i['SceneInput%d' % (k + 1)] = Conn(s)
    tr3(i, pos, rot, scale)
    return c.add('Merge3D', name, i)


def xform3d(c, name, inp, pos=(0, 0, 0), rot=(0, 0, 0), scale=None):
    i = {'SceneInput': Conn(inp)}
    tr3(i, pos, rot, scale)
    return c.add('Transform3D', name, i)


def camera(c, name, flen, pos, target):
    i = {'FLength': flen, 'AoV': 2 * math.degrees(math.atan(0.4677165354330709 * 25.4 / 2 / flen)),
         'Transform3DOp.UseTarget': 1, 'PerspNearClip': 0.05}
    for ax, v in zip('XYZ', pos):
        i['Transform3DOp.Translate.' + ax] = v
    for ax, v in zip('XYZ', target):
        i['Transform3DOp.Target.' + ax] = v
    return c.add('Camera3D', name, i)


# adez 2026-12-02: render every Fusion 3D scene on the GPU from now on. On their PC the OpenGL renderer is much
# faster than the Software (CPU) renderer: shot A 71 s vs 107 s, slimmed 28 s vs 112 s. Pass
# renderer='RendererSoftware' only for a deliberate CPU comparison.
RENDERER3D = 'RendererOpenGL'


def render3d(c, name, scene, w=W, h=H, lighting=False, shadows=False, z=False, renderer=None, sort=True):
    rt = renderer or RENDERER3D
    i = gen_common(c, w, h)
    i.update({'SceneInput': Conn(scene), 'RendererType': FuID(rt)})
    if sort and rt == 'RendererOpenGL':
        # 2026-12-03: default 'Z Buffer (fast)' lets the transparent part of a nearer plane hide planes behind it
        # (stacked zoom rings came out as black bands). 1 = 'Sorted (accurate)'.
        i[rt + '.TransparencySorting'] = 1
    if lighting:
        i[rt + '.LightingEnabled'] = 1
    if shadows:
        i[rt + '.ShadowsEnabled'] = 1
    if z:
        i[rt + '.Channels.Z'] = 1
    return c.add('Renderer3D', name, i)
