# common.py - shared helpers for the Huawei P30 Pro scene comps (adapted from the Nokia 9 pipeline).
# Adds: image-sequence loaders (footage), film look (Kodak 2383 LUT + grain), masks, pixel->Fusion coordinate helpers.
# Renderer3D stays OpenGL (GPU) via fgen.RENDERER3D.
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fgen import *

B = 'D:/Video Kerja/Xiaomi 17T Pro/04_Edit/'
TEX = B + 'tex/'
FILM_GRAIN = 0.0
# adez 2026-12-04: grading happens on the Color page (gen/mklut.py: HW_Film_Look_2383_55 + HW_Finish_Clean_Pop),
# so the comps carry no FileLUT any more (it would be applied twice).
FUSION_LUT = False
LUT_2383 = 'C:/ProgramData/Blackmagic Design/DaVinci Resolve/Support/LUT/Film Looks/Rec709 Kodak 2383 D65.cube'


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


class Scene:
    def __init__(self, n):
        self.n = n; self.c = Comp(n); self.L = []; self.SQ = []

    def loader(self, name, fn):
        """still PNG from tes/tex (held for the whole comp)"""
        self.L.append((name, fn, self.c.grp)); self.c.byname[name] = [name, 'Loader', {}, (0, 0)]; return name

    def seq(self, name, first, length, start_at=0):
        """JPEG/PNG image sequence (first file path, frame count); scene frame start_at shows sequence frame 0"""
        self.SQ.append((name, first, length, start_at, self.c.grp)); self.c.byname[name] = [name, 'Loader', {}, (0, 0)]; return name

    def film(self, inp, blend=0.55, grain=0.1, name='Film'):
        """Kodak 2383 print-film LUT at partial strength + fine animated grain (apply before HUD/captions)"""
        # adez 2026-12-04: "efek grain/bintik-bintik terlalu banyak, buat lebih clean dan jelas" -> no grain at all
        # (FILM_GRAIN overrides the per-scene value); the LUT stays.
        c = self.c; grain = FILM_GRAIN
        if not FUSION_LUT and grain <= 0: return inp
        l = c.add('FileLUT', name + 'LUT', {'Input': Conn(inp), 'LUTFile': LUT_2383, 'Blend': blend})
        if grain <= 0: return l
        return c.add('FilmGrain', name + 'Grain', {'Input': Conn(l), 'MasterStrength': grain})

    def rmask(self, name, center_expr, w=2.0, h=4.0, soft=0.02):
        return self.c.add('RectangleMask', name, {'MaskWidth': W, 'MaskHeight': H, 'UseFrameFormatSettings': 0, 'PixelAspect': (1, 1),
                                                   'Center': Expr(center_expr, (0.5, 0.5)), 'Width': w, 'Height': h, 'SoftEdge': soft})

    def layer(self, img, name, tex, center=(0.5, 0.5), size=None, blend=None, op=None, apply=None):
        """merge a still PNG onto img; center/size/blend may be numbers/tuples or expression strings"""
        c = self.c; L = self.loader('L_' + name, tex)
        m = merge(c, name + 'M', img, L, op=op, apply=apply)
        if isinstance(center, str): c.set(m, 'Center', Expr(center, (0.5, 0.5)))
        elif center != (0.5, 0.5): c.set(m, 'Center', center)
        if size is not None: c.set(m, 'Size', Expr(size) if isinstance(size, str) else size)
        if blend is not None: c.set(m, 'Blend', Expr(blend) if isinstance(blend, str) else blend)
        return m

    def end(self, img):
        """black after the last scene frame: the Fusion clip on the review timeline is longer than the scene"""
        c = self.c
        m = merge(c, 'EndBlackM', img, bg(c, 'EndBlack', W, H)); c.set(m, 'Blend', Expr(on(self.n)))
        return m

    # ---------------- writer ----------------
    def _still(self, name, fn, k, grp=None):
        N = self.n
        return ('\t\t%s = Loader {\n\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = "Clip1",\n\t\t\t\t\tFilename = "%s%s",\n'
                '\t\t\t\t\tFormatID = "PNGFormat",\n\t\t\t\t\tStartFrame = -1,\n\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = 0,\n'
                '\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = %d,\n\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n'
                '\t\t\t\t\tTimeCode = 0,\n\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = %d\n\t\t\t\t}\n\t\t\t},\n\t\t\tInputs = {\n'
                '\t\t\t\tGlobalOut = Input { Value = %d, },\n\t\t\t\tPostMultiplyByAlpha = Input { Value = 1, },\n\t\t\t},\n\t\t\tViewInfo = OperatorInfo { Pos = { -220, %d } },\n\t\t},\n'
                % (name, TEX, fn, N - 1, N - 1, N - 1, 33 * k))

    def _seqtxt(self, name, first, length, start_at, part, k, grp=None):
        """part p shows comp-local time t = scene frame 150p + t -> sequence frame (150p + t - start_at)"""
        # NOTE (2026-12-03): Resolve turns every Loader into a MediaIn backed by a Media Pool item, and it imports a
        # numbered JPEG as ONE still (the footage froze). Footage must therefore be a movie file (.mp4/.mov).
        N = self.n; low = first.lower()
        movie = low.endswith(('.mp4', '.mov'))
        fmt = 'QuickTimeMovies' if movie else ('JpegFormat' if low.endswith(('.jpg', '.jpeg')) else 'PNGFormat')
        off = 150 * part - start_at
        gs = max(0, -off)                      # comp frame where the clip starts
        tin = min(max(off, 0), length - 1)     # first sequence frame used
        span = min(length - 1 - tin, (N - 1) - gs)   # frames after tin (2026-12-04: never past the comp end, else Resolve shifts ClipTimeStart)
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
                # A native Fusion Loader inside a group cannot read .mp4 footage, and Resolve only turns TOP-level Loaders
                # into MediaIn. adez wants every node in a named group (2026-12-04), so once Resolve has made the MediaIn
                # (its settings dumped to comp/mediain_<name>_<part>.setting, see pipe_resolve.dump_mediain) we write that
                # MediaIn straight into the asset's group; until then the Loader stays at top level.
                mi = _mediain_block(n, k)
                if mi and getattr(self, 'remap', None) and k == 0:
                    # pause revision: the scene got longer, so the footage MediaIn plays on to the new last frame
                    mi = re.sub(r'(ClipTimeEnd|GlobalOut) = Input \{ Value = \d+', lambda m: '%s = Input { Value = %d' % (m.group(1), N - 1), mi)
                if g and mi: groups[g] = groups.get(g, '') + mi
                else: top += self._seqtxt(n, f, ln, st, k, j)
            out = self.c.text(top, groups)
            rm = getattr(self, 'remap', None)       # pause revision 2026-12-04 (pauses_x.py): slowed scene clock in pauses
            if k or rm:
                x = '(time+%d)' % (150 * k) if k else 'time'
                tx = rm(x) if rm else x
                out = re.sub(r'Expression = "((?:[^"\\]|\\.)*)"',
                             lambda m: 'Expression = "%s"' % re.sub(r'\btime\b', lambda _: tx, m.group(1)), out)
            p = path if k == 0 else path.replace('.comp', '_%s.comp' % 'bcdef'[k - 1])
            open(p, 'w', encoding='utf-8').write(out); out_paths.append(p)
        return len(self.c.tools) + len(self.L) + len(self.SQ), out_paths
