# common.py - shared scene helpers (copied for the Pixel 11 Pro Short; TEX_WIN env = Windows tex path in the comps)
# Originally: shared scene helpers for the 4-video job (Minimal Phone, Nothing Phone (4a) Pro, Galaxy Z TriFold,
# vivo X300 Pro). Same pipeline as the Xiaomi 17T Pro short, but path-free: every video folder has an identical copy and
# the paths come from where this file sits (04_Edit/gen -> 04_Edit/).
# Scene timing comes from gen/scenes.json (mkscenes.py) and word times from gen/words.json (vo_align.py), so the scene
# scripts can say s.w('inci') instead of hard-coding frame numbers.
# adez's standing rules: every node in a named group (c.g('Nama_Aset')), grade on the Color page (no LUT/grain in Fusion),
# Renderer3D on the GPU (fgen.RENDERER3D).
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fgen import *

G = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'
B = os.path.dirname(G.rstrip('/')) + '/'          # .../04_Edit/
TEX = B + 'tex/'
TEXW = os.environ.get('TEX_WIN', TEX)      # path written into the .comp files (D:/... when built in the cloud)
P_ROOT = os.path.dirname(B.rstrip('/')) + '/'     # video folder
FILM_GRAIN = 0.0


def px(x):  # pixel x (from left) -> Fusion x
    return x / float(W)


def py(y):  # pixel y (from top) -> Fusion y
    return 1 - y / float(H)


def P(x, y):  # Point expression for Center/Pivot inputs
    return 'Point(%s,%s)' % (ex(x), ex(y))


def cl(x):
    return clamp01(x)


def sm(x):  # smoothstep of a ramp expression
    return ss(clamp01(x))


def on(t0, t1=None):  # 1 on [t0, t1), hard cuts
    return 'iif(time>=%s,1,0)' % num(t0) + ('' if t1 is None else '*iif(time<%s,1,0)' % num(t1))


def _mediain_block(name, part):
    """'name = MediaIn {...}' tool text from a settings dump of the MediaIn Resolve made (None if there is no dump)"""
    p = B + 'comp/mediain_%s_%d.setting' % (name[2:] if name.startswith('L_') else name, part)
    if not os.path.exists(p): return None
    t = open(p, encoding='utf-8').read(); i = t.find('%s = MediaIn {' % name)
    if i < 0: return None
    j = t.index('{', i); depth = 0
    for e in range(j, len(t)):
        depth += {'{': 1, '}': -1}.get(t[e], 0)
        if depth == 0: break
    return '\t\t\t\t' + t[i:e + 1].strip() + ',\n'


def scenes():
    return json.load(open(G + 'scenes.json'))


_WORDS = None


def words():
    global _WORDS
    if _WORDS is None: _WORDS = json.load(open(G + 'words.json', encoding='utf-8'))
    return _WORDS


def norm(w):
    return re.sub(r'[^0-9a-z]', '', w.lower())


class Scene:
    def __init__(self, n, k=None, st=0):
        """n = frame count (old style) or use scene(k) to load the timing of scene k"""
        self.n = n; self.c = Comp(n); self.L = []; self.SQ = []; self.k = k; self.st = st; self.SFX = []
        self.wl = []
        if k is not None:
            d = words(); segs = d['segments']
            for w in d['words']:
                f0 = int(round(w['t0'] * FPS)) - st; f1 = int(round(w['t1'] * FPS)) - st
                if -2 <= f0 < n: self.wl.append((f0, f1, w['w'], w['seg']))
            self.segs = sorted({w[3] for w in self.wl})

    # ---------------- timing ----------------
    def w(self, txt, occ=1, end=False):
        """local frame where the occ-th word matching txt starts (end=True: where it ends)"""
        k = 0; t = norm(txt)
        for f0, f1, ww, sg in self.wl:
            if norm(ww).startswith(t):
                k += 1
                if k == occ: return max(0, f1 if end else f0)
        raise KeyError('word %r (%d) not in scene %s: %s' % (txt, occ, self.k, ' '.join(x[2] for x in self.wl)))

    def ph(self, i):
        """(start, end) local frames of the i-th phrase of this scene"""
        sg = self.segs[i]; ws = [x for x in self.wl if x[3] == sg]
        return max(0, ws[0][0]), ws[-1][1]

    def sfx(self, key, frame, rel=-8, maxdur=None, offset=None):
        """sound effect at a local frame (collected into gen/sfx/adegan_NN.json for mkspecs.py)"""
        self.SFX.append([key, int(round(frame)), rel] + ([maxdur] if maxdur or offset else []) + ([offset] if offset else []))

    # ---------------- loaders ----------------
    def loader(self, name, fn):
        """still PNG from 04_Edit/tex (held for the whole comp)"""
        self.L.append((name, fn, self.c.grp)); self.c.byname[name] = [name, 'Loader', {}, (0, 0)]; return name

    def seq(self, name, first, length, start_at=0):
        """movie file (first = path, length = frames); scene frame start_at shows movie frame 0"""
        self.SQ.append((name, first, length, start_at, self.c.grp)); self.c.byname[name] = [name, 'Loader', {}, (0, 0)]; return name

    def film(self, inp, blend=0.55, grain=0.1, name='Film'):
        return inp      # grading is done on the Color page (adez 2026-12-04), no grain

    def rmask(self, name, center_expr, w=2.0, h=4.0, soft=0.02):
        return self.c.add('RectangleMask', name, {'MaskWidth': W, 'MaskHeight': H, 'UseFrameFormatSettings': 0, 'PixelAspect': (1, 1),
                                                   'Center': Expr(center_expr, (0.5, 0.5)), 'Width': w, 'Height': h, 'SoftEdge': soft})

    def layer(self, img, name, tex, center=(0.5, 0.5), size=None, blend=None, op=None, apply=None, angle=None):
        """merge a still PNG onto img; center/size/blend/angle may be numbers/tuples or expression strings"""
        c = self.c; L = self.loader('L_' + name, tex)
        m = merge(c, name + 'M', img, L, op=op, apply=apply)
        if isinstance(center, str): c.set(m, 'Center', Expr(center, (0.5, 0.5)))
        elif center != (0.5, 0.5): c.set(m, 'Center', center)
        if size is not None: c.set(m, 'Size', Expr(size) if isinstance(size, str) else size)
        if blend is not None: c.set(m, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
        if angle is not None: c.set(m, 'Angle', Expr(angle) if isinstance(angle, str) else angle)
        return m

    def end(self, img):
        """black after the last scene frame: the Fusion clip on the timeline is longer than the scene"""
        c = self.c
        m = merge(c, 'EndBlackM', img, bg(c, 'EndBlack', W, H)); c.set(m, 'Blend', Expr(on(self.n)))
        return m

    # ---------------- writer ----------------
    def _still(self, name, fn, k, grp=None):
        N = self.n
        return ('\t\t%s = Loader {\n\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = "Clip1",\n\t\t\t\t\tFilename = "%s%s",\n'
                '\t\t\t\t\tFormatID = "%s",\n\t\t\t\t\tStartFrame = -1,\n\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = 0,\n'
                '\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = %d,\n\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n'
                '\t\t\t\t\tTimeCode = 0,\n\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = %d\n\t\t\t\t}\n\t\t\t},\n\t\t\tInputs = {\n'
                '\t\t\t\tGlobalOut = Input { Value = %d, },\n\t\t\t\tPostMultiplyByAlpha = Input { Value = 1, },\n\t\t\t},\n\t\t\tViewInfo = OperatorInfo { Pos = { -220, %d } },\n\t\t},\n'
                % (name, TEXW, fn, 'JpegFormat' if fn.lower().endswith(('.jpg', '.jpeg')) else 'PNGFormat', N - 1, N - 1, N - 1, 33 * k))

    def _seqtxt(self, name, first, length, start_at, part, k, grp=None):
        """part p shows comp-local time t = scene frame 150p + t -> movie frame (150p + t - start_at)"""
        N = self.n; low = first.lower()
        movie = low.endswith(('.mp4', '.mov'))
        fmt = 'QuickTimeMovies' if movie else ('JpegFormat' if low.endswith(('.jpg', '.jpeg')) else 'PNGFormat')
        off = 150 * part - start_at
        gs = max(0, -off)
        tin = min(max(off, 0), length - 1)
        span = min(length - 1 - tin, (N - 1) - gs)   # never past the comp end, else Resolve shifts ClipTimeStart
        ext = max(0, (N - 1) - (gs + span))
        seqkeys = '' if movie else '\t\t\t\t\tStartFrame = 0,\n'
        head = ('\t\t%s = Loader {\n\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = "Clip1",\n\t\t\t\t\tFilename = "%s",\n'
                '\t\t\t\t\tFormatID = "%s",\n' % (name, first, fmt))
        tail = ('\t\t\t\t\tLength = %d,\n'
                '\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = %d,\n\t\t\t\t\tTrimOut = %d,\n'
                '\t\t\t\t\tExtendFirst = %d,\n\t\t\t\t\tExtendLast = %d,\n\t\t\t\t\tLoop = 0,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n'
                '\t\t\t\t\tTimeCode = 0,\n\t\t\t\t\tGlobalStart = %d,\n\t\t\t\t\tGlobalEnd = %d\n\t\t\t\t}\n\t\t\t},\n\t\t\tInputs = {\n'
                '\t\t\t\tGlobalOut = Input { Value = %d, },\n\t\t\t},\n\t\t\tViewInfo = OperatorInfo { Pos = { -330, %d } },\n\t\t},\n'
                % (length, tin, tin + span, gs, ext, gs, gs + span + ext, N - 1, 33 * k))
        return head + seqkeys + tail

    def save(self, path):
        N = self.n
        parts = max(1, (N + 149) // 150)
        out_paths = []
        for k in range(parts):
            top, groups = '', {}
            for j, (n, f, g) in enumerate(self.L):
                t = self._still(n, f, j)
                if g: groups[g] = groups.get(g, '') + t.replace('\n\t\t', '\n\t\t\t\t').replace('\t\t%s = Loader' % n, '\t\t\t\t%s = Loader' % n, 1)
                else: top += t
            for j, (n, f, ln, st, g) in enumerate(self.SQ):
                # a native Loader inside a group cannot read .mp4 and Resolve only turns TOP-level Loaders into MediaIn:
                # once Resolve has made the MediaIn (dumped with pipe_resolve.dump_mediain) it goes into the asset's group.
                # JPG/PNG sequences are plain Loaders: they go into their group like the stills.
                movie = f.lower().endswith(('.mp4', '.mov'))
                mi = _mediain_block(n, k) if movie else None
                t = self._seqtxt(n, f, ln, st, k, j)
                if g and movie and mi: groups[g] = groups.get(g, '') + mi
                elif g and not movie:
                    groups[g] = groups.get(g, '') + t.replace('\n\t\t', '\n\t\t\t\t').replace('\t\t%s = Loader' % n, '\t\t\t\t%s = Loader' % n, 1)
                else: top += t
            out = self.c.text(top, groups)
            if k:
                x = '(time+%d)' % (150 * k)
                out = re.sub(r'Expression = "((?:[^"\\]|\\.)*)"',
                             lambda m: 'Expression = "%s"' % re.sub(r'\btime\b', lambda _: x, m.group(1)), out)
            p = path if k == 0 else path.replace('.comp', '_%s.comp' % 'bcdef'[k - 1])
            open(p, 'w', encoding='utf-8').write(out); out_paths.append(p)
        return len(self.c.tools) + len(self.L) + len(self.SQ), out_paths


def scene(k):
    for n, N, st in scenes():
        if n == k: return Scene(N, k, st)
    raise KeyError(k)


def save_scene(s, n=None):
    n = n or s.k
    os.makedirs(B + 'comp', exist_ok=True); os.makedirs(G + 'sfx', exist_ok=True)
    json.dump({'n': n, 'N': s.n, 'sfx': s.SFX}, open(G + 'sfx/adegan_%02d.json' % n, 'w'))
    r = s.save(B + 'comp/adegan_%02d.comp' % n)
    print(n, s.n, r[0], 'tools', [os.path.basename(p) for p in r[1]])
    return r
