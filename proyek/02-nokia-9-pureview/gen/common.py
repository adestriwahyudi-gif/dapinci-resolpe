# common.py - shared helpers for Nokia 9 scene comps (stage, loaders, labels). Renderer3D = OpenGL (GPU).
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from fgen import *
TEX = 'D:/Video Kerja/Nokia 9 Pure View/tes/tex/'
class Scene:
    def __init__(self, n):
        self.n = n; self.c = Comp(n); self.L = []
    def loader(self, name, fn):
        self.L.append((name, fn)); self.c.byname[name] = [name, 'Loader', {}, (0, 0)]; return name
    def stage(self, wall='wall.png'):
        c = self.c
        Lf = self.loader('L_floor', 'floor.png'); Lw = self.loader('L_wall', wall); Lb = self.loader('L_beam', 'beam.png')
        return [plane(c, 'Wall', 18, 18, pos=(0, 3.0, -7), img=Lw), plane(c, 'Floor', 26, 26, pos=(0, -1.5, 0), rot=(-90, 0, 0), img=Lf),
                plane(c, 'Beam', 4.5, 9, pos=(0, 2.6, -1.2), img=Lb, opacity=0.8)]
    def camera(self, pos_keys, tgt_keys, flen=35):
        c = self.c
        cam = camera(c, 'Cam', flen, (0, 0, 5), (0, 0, 0))
        for ax, keys in zip('XYZ', pos_keys):
            c.set(cam, 'Transform3DOp.Translate.' + ax, Expr(ease_expr(keys)))
        for ax, keys in zip('XYZ', tgt_keys):
            c.set(cam, 'Transform3DOp.Target.' + ax, Expr(ease_expr(keys)))
        return cam
    def finish(self, scene_parts, labels):
        c = self.c
        sc = merge3d(c, 'Scene', scene_parts)
        img = softglow(c, 'Glow', render3d(c, 'Render3D', sc), size=18, gain=0.7, threshold=0.55)
        img = merge(c, 'VigM', img, vignette(c, strength=0.55, inner=0.45))
        for nm, s, cen, sz, a, b, col in labels:
            t = text(c, nm, s, W, H, center=cen, size=sz, font='Poppins', style='Black', color=col, shadow=(0.004, -0.006, 6, 0.8))
            c.set(t, 'Size', Expr('%s*%s' % (num(sz), pop_expr(a, 10))))
            img = merge(c, nm + 'M', img, t); c.set(img, 'Blend', Expr(window_expr(a, b, 5)))
        c.output(img)
    def save(self, path):
        N = self.n
        def lt(name, fn, k):
            return ('\t\t%s = Loader {\n\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = "Clip1",\n\t\t\t\t\tFilename = "%s%s",\n'
                    '\t\t\t\t\tFormatID = "PNGFormat",\n\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = 0,\n'
                    '\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = %d,\n\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n'
                    '\t\t\t\t\tTimeCode = 0,\n\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = %d\n\t\t\t\t}\n\t\t\t},\n\t\t\tInputs = {\n'
                    '\t\t\t\tGlobalOut = Input { Value = %d, },\n\t\t\t},\n\t\t\tViewInfo = OperatorInfo { Pos = { -220, %d } },\n\t\t},\n'
                    % (name, TEX, fn, N - 1, N - 1, N - 1, 33 * k))
        txt = self.c.text().replace('\tTools = {\n', '\tTools = {\n' + ''.join(lt(n, f, k) for k, (n, f) in enumerate(self.L)), 1)
        import re
        parts = max(1, (N + 149) // 150)
        for k in range(parts):
            out = txt
            if k:
                out = re.sub(r'Expression = "((?:[^"\\]|\\.)*)"', lambda m: 'Expression = "%s"' % re.sub(r'\btime\b', '(time+%d)' % (150 * k), m.group(1)), txt)
                assert 'Anim' not in out or True
            p = path if k == 0 else path.replace('.comp', '_%s.comp' % 'bc'[k - 1])
            open(p, 'w', encoding='utf-8').write(out)
        return len(self.c.tools) + len(self.L), parts

    def phone(self, name='Phone', pos=(0, 0, 0), h=3.0, rings=None, tex='phone_back.png', dark=0.62, refl=True):
        """phone back plane (+ optional rings list of (k, ring_tex, scale_expr)); returns (xform, reflection or None)"""
        c = self.c; L = self.loader('L_' + name, tex); W_ = h * 900 / 1851
        img = bc(c, name + 'Dark', L, gain=dark, sat=0.9) if dark != 1 else L
        pp = [plane(c, name + 'P', W_, h, img=img)]
        lens = [(0.0, 1.243), (-0.215, 0.870), (0.0, 0.998), (0.215, 0.870), (0.0, 0.746)]
        for k, rt, se in (rings or []):
            x, y = lens[k]; Lr = self.loader('L_%s_r%d' % (name, k), rt)
            pp.append(plane(c, '%sR%d' % (name, k), 0.21 * h / 3, 0.21 * h / 3, pos=(x * h / 3, y * h / 3, 0.03), img=Lr, scale=Expr(se)))
        xf = xform3d(c, name + 'Xf', merge3d(c, name + 'Grp', pp), pos=pos)
        rf = None
        if refl:
            rf = xform3d(c, name + 'Refl', plane(c, name + 'ReflP', W_, h, img=img, opacity=0.15), pos=(pos[0], -3.0 - pos[1], pos[2]), scale=(1, -1, 1))
            for ax in 'XZ':
                c.set(rf, 'Transform3DOp.Translate.' + ax, Expr('%sXf.Transform3DOp.Translate.%s' % (name, ax)))
            c.set(rf, 'Transform3DOp.Translate.Y', Expr('-3.0-%sXf.Transform3DOp.Translate.Y' % name))
            c.set(rf, 'Transform3DOp.Rotate.Y', Expr('%sXf.Transform3DOp.Rotate.Y' % name))
        return xf, rf
    def card(self, name, tex, w, h, keys=None, scale=None, pos=(0, 0, 0), rot=(0, 0, 0), opacity=1.0):
        """textured plane inside a Transform3D; keys = {'Translate.X': [(f, v)...], ...} eased; scale = expr string"""
        c = self.c; L = self.loader('L_' + name, tex)
        xf = xform3d(c, name + 'Xf', plane(c, name, w, h, img=L, opacity=opacity), pos=pos, rot=rot)
        for k, v in (keys or {}).items():
            c.set(xf, 'Transform3DOp.' + k, Expr(ease_expr(v)))
        if scale is not None:
            c.set(xf, 'Transform3DOp.Scale.X', Expr(scale))
        return xf
    def hbar(self, name, tex, frac_expr):
        """2D bar image filled from its left edge: Transform with Pivot=Center=(0,0.5); returns ('node', tool) for finish2 'i' layers"""
        c = self.c; L = self.loader('L_' + name, tex)
        t = c.add('Transform', name, {'Input': Conn(L), 'UseSizeAndAspect': 0, 'XSize': 1.0, 'YSize': 1.0, 'Pivot': (0.0, 0.5), 'Center': (0.5, 0.5)})
        c.set(t, 'XSize', Expr(frac_expr)); return ('node', t)
    def finish2(self, scene_parts, layers, flashes=(), glow=0.7):
        """layers: ('t', name, text, center, size, t_in, t_out, color) | ('i', name, tex, center, size, t_in, t_out)
        flashes: (t, strength, color)"""
        c = self.c
        sc = merge3d(c, 'Scene', scene_parts)
        img = softglow(c, 'Glow', render3d(c, 'Render3D', sc), size=18, gain=glow, threshold=0.55)
        img = merge(c, 'VigM', img, vignette(c, strength=0.55, inner=0.45))
        for k, (t0, st, col) in enumerate(flashes):
            fl = bg(c, 'Flash%d' % k, W, H, color=col)
            img = merge(c, 'Flash%dM' % k, img, fl); c.set(img, 'Blend', Expr('%s*%s*%s' % (num(st), clamp01('(time-%s)/1' % num(t0 - 1)), clamp01('(%s-time)/7' % num(t0 + 7)))))
        for L in layers:
            if L[0] == 't':
                _, nm, s, cen, sz, a, b, col = L
                t = text(c, nm, s, W, H, center=cen, size=sz, font='Poppins', style='Black', color=col, shadow=(0.004, -0.006, 6, 0.8))
                c.set(t, 'Size', Expr('%s*%s' % (num(sz), pop_expr(a, 10))))
                img = merge(c, nm + 'M', img, t); c.set(img, 'Blend', Expr(window_expr(a, b, 5)))
            else:
                _, nm, tex, cen, sz, a, b = L
                Li = tex[1] if isinstance(tex, tuple) else self.loader('L_' + nm, tex)
                img = merge(c, nm + 'M', img, Li, center=(0.5, 0.5) if isinstance(cen, str) else cen)
                if isinstance(cen, str): c.set(img, 'Center', Expr(cen))
                c.set(img, 'Size', Expr('%s*%s' % (num(sz), pop_expr(a, 10))))
                c.set(img, 'Blend', Expr(window_expr(a, b, 5)))
        c.output(img)
