# qa_komodo.py - Claude-only layout check (not a Resolve render): numpy/PIL stand-in for the Fusion nodes the Komodo comps
# use (Loader, Background, Merge incl. Atop + EffectMask, Transform with Pivot/Aspect/Flip, RectangleMask, Blur, BC, CC).
# Expressions run in Lua (lupa).   python3 qa_komodo.py [scene ...] [--f 0.1,0.5,0.9] -> /tmp/qa/qa_NN.jpg
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lupa
import adegan_komodo as AD
from common import TEX, W, H
import fgen

S = 0.4
WS, HS = int(W * S), int(H * S)
LR = lupa.LuaRuntime(unpack_returned_tuples=True)
LR.execute('for k,v in pairs(math) do _G[k]=v end; iif=function(c,a,b) if c and c~=0 and c~=false then return a else return b end end; '
           'Point=function(x,y) return {x,y} end; Text=function(s) return s end')
MK = LR.eval('function(src) return load("return function(time) return " .. src .. " end")() end')
_fc = {}


def ev(v, t):
    if isinstance(v, fgen.Expr):
        f = _fc.get(v.e)
        if f is None:
            try: f = _fc[v.e] = MK(v.e)
            except Exception as e: raise RuntimeError('LUA %s: %s' % (e, v.e[:300]))
        r = f(float(t))
        if lupa.lua_type(r) == 'table': return (float(r[1]), float(r[2]))
        return float(r) if not isinstance(r, str) else r
    if isinstance(v, fgen.FuID): return v.s
    return v


_img = {}


def tex(fn):
    if fn not in _img:
        im = Image.open(TEX + fn).convert('RGBA')
        _img[fn] = im.resize((max(1, int(im.width * S)), max(1, int(im.height * S))), Image.LANCZOS)
    return _img[fn]


def affine(src, size, m):
    """out pixel (x, y) samples src at m @ (x, y, 1) (pixel coords, y down)"""
    return src.transform(size, Image.AFFINE, (m[0][0], m[0][1], m[0][2], m[1][0], m[1][1], m[1][2]), resample=Image.BILINEAR)


def place(bgsz, fg, center, size, angle, flip=False):
    """Merge: fg centre lands at `center` (normalised, y up) of a bgsz canvas, scaled, rotated CCW"""
    if size <= 0.001: return None
    bw, bh = bgsz; cx, cy = center[0] * bw, (1 - center[1]) * bh
    a = math.radians(angle); ca, sa = math.cos(a), math.sin(a)
    # inverse: out -> fg.  out = c + R*s*(p - fc), y down => rotation CCW visually = (ca, sa; -sa, ca) in y-down coords
    fx, fy = fg.width / 2.0, fg.height / 2.0
    inv = 1.0 / size
    m = [[ca * inv, -sa * inv, 0], [sa * inv, ca * inv, 0]]
    m[0][2] = fx - (m[0][0] * cx + m[0][1] * cy); m[1][2] = fy - (m[1][0] * cx + m[1][1] * cy)
    return affine(fg, bgsz, m)


def over(bgim, fgl, blend, mode='Normal', op='Over'):
    a = np.asarray(bgim, np.float32) / 255; b = np.asarray(fgl, np.float32) / 255
    fa = b[..., 3:4] * max(0.0, min(1.0, blend))
    if op == 'Atop': fa = fa * a[..., 3:4]
    if mode == 'Screen':
        rgb = a[..., :3] + b[..., :3] * fa - a[..., :3] * b[..., :3] * fa
        return Image.fromarray(np.clip(np.concatenate([rgb, a[..., 3:4]], -1) * 255, 0, 255).astype(np.uint8), 'RGBA')
    rgb = b[..., :3] * fa + a[..., :3] * a[..., 3:4] * (1 - fa)
    al = fa + a[..., 3:4] * (1 - fa) if op != 'Atop' else a[..., 3:4]
    out = np.concatenate([np.where(al > 1e-5, rgb / np.maximum(al, 1e-5), 0), al], -1)
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8), 'RGBA')


class Sim:
    def __init__(self, ko):
        self.ko = ko; self.c = ko.c
        self.L = {n: f for n, f, g in ko.s.L}
        self.log = set()

    def mask(self, name, t, size):
        nm, typ, inp, pos, grp = self.c.byname[name]
        g = lambda k, d=None: ev(inp.get(k, d), t)
        w, h = size
        cx, cy = g('Center', (0.5, 0.5)); mw, mh = g('Width', 1.0), g('Height', 1.0)
        x0 = (cx - mw / 2) * w; x1 = (cx + mw / 2) * w; y0 = (1 - cy - mh / 2) * h; y1 = (1 - cy + mh / 2) * h
        m = Image.new('L', size, 0); ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255)
        return np.asarray(m, np.float32)[..., None] / 255

    def node(self, name, t, memo):
        if name in memo: return memo[name]
        if name in self.L: r = tex(self.L[name])
        else:
            nm, typ, inp, pos, grp = self.c.byname[name]
            g = lambda k, d=None: ev(inp.get(k, d), t)
            src = lambda k: self.node(inp[k].op, t, memo) if isinstance(inp.get(k), fgen.Conn) else None
            if typ == 'Background':
                w, h = max(1, int(g('Width', W) * S)), max(1, int(g('Height', H) * S)); al = g('TopLeftAlpha', 1)
                col = tuple(int(255 * min(1, max(0, g(k, 0)) / max(al, 1e-5))) for k in ('TopLeftRed', 'TopLeftGreen', 'TopLeftBlue'))
                r = Image.new('RGBA', (w, h), col + (int(255 * al),))
            elif typ == 'Merge':
                b = src('Background'); f = src('Foreground')
                cen = g('Center', (0.5, 0.5)); sz = g('Size', 1.0); ang = g('Angle', 0); bl = g('Blend', 1.0)
                mode = g('ApplyMode', 'Normal'); op = g('Operator', 'Over')
                if f is None or bl <= 0.001: r = b
                else:
                    pl = place(b.size, f, cen, sz, ang)
                    r = b if pl is None else over(b, pl, bl, mode, op)
                    if isinstance(inp.get('EffectMask'), fgen.Conn) and r is not b:
                        mk = self.mask(inp['EffectMask'].op, t, b.size)
                        A = np.asarray(b, np.float32); B = np.asarray(r, np.float32)
                        r = Image.fromarray(np.clip(A + (B - A) * mk, 0, 255).astype(np.uint8), 'RGBA')
            elif typ in ('BrightnessContrast', 'ColorCorrector'):
                i = src('Input'); a = np.asarray(i, np.float32)
                if typ == 'BrightnessContrast':
                    rgb = a[..., :3] * g('Gain', 1.0); l = rgb.mean(-1, keepdims=True); rgb = l + (rgb - l) * g('Saturation', 1.0)
                else:
                    rgb = a[..., :3] * np.array([g('MasterRedGain', 1), g('MasterGreenGain', 1), g('MasterBlueGain', 1)], np.float32)
                r = Image.fromarray(np.clip(np.concatenate([rgb, a[..., 3:4]], -1), 0, 255).astype(np.uint8), 'RGBA')
            elif typ == 'Blur':
                r = src('Input').filter(ImageFilter.GaussianBlur(g('XBlurSize', 1) * S * 0.5))
            elif typ == 'Transform':
                i = src('Input'); w, h = i.size
                cx, cy = g('Center', (0.5, 0.5)); px_, py_ = g('Pivot', (0.5, 0.5)); ang = g('Angle', 0)
                sz = g('Size', 1.0); asp = g('Aspect', 1.0) if g('UseSizeAndAspect', 1) else 1.0
                sx, sy = sz, sz * asp
                if not g('UseSizeAndAspect', 1): sx, sy = g('XSize', 1.0), g('YSize', 1.0)
                flip = g('FlipHoriz', 0)
                if (cx, cy) == (0.5, 0.5) and ang == 0 and sx == 1 and sy == 1 and not flip: r = i
                else:
                    P_ = np.array([px_ * w, (1 - py_) * h]); T = np.array([(cx - 0.5) * w, -(cy - 0.5) * h])
                    a_ = math.radians(ang); R = np.array([[math.cos(a_), math.sin(a_)], [-math.sin(a_), math.cos(a_)]])
                    M = R @ np.diag([sx * (-1 if flip else 1), sy])        # out = P + M (p - P) + T
                    Mi = np.linalg.inv(M); off = P_ - Mi @ (P_ + T)
                    r = affine(i, (w, h), [[Mi[0, 0], Mi[0, 1], off[0]], [Mi[1, 0], Mi[1, 1], off[1]]])
            else:
                self.log.add(typ); r = Image.new('RGBA', (WS, HS), (0, 0, 0, 0))
        memo[name] = r
        return r

    def frame(self, t):
        return self.node(self.c.out_src, t, {})


def run(ks, picks=None):
    os.makedirs('/tmp/qa', exist_ok=True)
    for k in ks:
        ko = AD.ALL[k - 1]().done()
        sim = Sim(ko); row = []
        fr = picks or [c['a'] + (c['b'] - c['a']) * 0.7 for c in ko.cards]
        for f in fr:
            t = min(ko.N - 1, int(round(f if f >= 1 else f * (ko.N - 1))))
            im = sim.frame(t).convert('RGB')
            d = ImageDraw.Draw(im); d.text((6, 6), 'A%02d f%d' % (k, t), fill=(255, 255, 0))
            row.append(im)
        if sim.log: print('A%02d unsupported:' % k, sim.log)
        sheet = Image.new('RGB', (WS * len(row), HS)); [sheet.paste(im, (i * WS, 0)) for i, im in enumerate(row)]
        sheet.save('/tmp/qa/qa_%02d.jpg' % k, quality=85)
        print('A%02d ok' % k, [int(round(f if f >= 1 else f * (ko.N - 1))) for f in fr])


if __name__ == '__main__':
    args = sys.argv[1:]; picks = None
    if '--f' in args:
        i = args.index('--f'); picks = [float(x) for x in args[i + 1].split(',')]; args = args[:i] + args[i + 2:]
    run([int(a) for a in args] or list(range(1, 10)), picks)
