# qa_oppo.py - Claude-only layout check: a small numpy/PIL stand-in for the Fusion nodes the OPPO comps use (Loader,
# Merge, Crop, Background, BrightnessContrast, ColorCorrector, Blur, Transform, Text+, a flat 3D plane render). Not a
# Resolve render (adez checks in Resolve); footage sequences are grey placeholders. Expressions run in Lua (lupa).
#   python3 qa_oppo.py [scene ...] -> /tmp/qa/qa_NN.jpg + /tmp/qa/lembar.jpg
import math, os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import lupa
import adegan_oppo as AD
from common import TEX, W, H
import fgen

S = 0.5                                  # simulate at half resolution
WS, HS = int(W * S), int(H * S)
LR = lupa.LuaRuntime(unpack_returned_tuples=True)
LR.execute('for k,v in pairs(math) do _G[k]=v end; iif=function(c,a,b) if c and c~=0 and c~=false then return a else return b end end; '
           'Point=function(x,y) return {x,y} end; Text=function(s) return s end')
MK = LR.eval('function(src) return load("return function(time) return " .. src .. " end")() end')
_fc = {}
FONT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/03_Aset/font/Poppins-Bold.ttf'


def ev(v, t):
    if isinstance(v, fgen.Expr):
        f = _fc.get(v.e)
        if f is None:
            try: f = _fc[v.e] = MK(v.e)
            except Exception as e: raise RuntimeError('LUA %s: %s' % (e, v.e[:200]))
        r = f(float(t))
        if lupa.lua_type(r) == 'table': return (float(r[1]), float(r[2]))
        return r if isinstance(r, str) else float(r)
    return v


_img = {}


def tex(fn):
    if fn not in _img:
        im = Image.open(TEX + fn).convert('RGBA')
        _img[fn] = im.resize((max(1, int(im.width * S)), max(1, int(im.height * S))), Image.LANCZOS)
    return _img[fn]


def place(bgim, fg, center, size, angle):
    """Fusion Merge: fg centre at `center` (normalised, y up), scaled, rotated CCW"""
    if size <= 0.001 or fg.width < 1: return bgim
    if size != 1.0 or angle:
        fg = fg.resize((max(1, int(fg.width * size)), max(1, int(fg.height * size))), Image.BILINEAR)
        if angle: fg = fg.rotate(angle, expand=True, resample=Image.BILINEAR)
    cx = center[0] * bgim.width; cy = (1 - center[1]) * bgim.height
    out = Image.new('RGBA', bgim.size, (0, 0, 0, 0)); out.paste(fg, (int(round(cx - fg.width / 2)), int(round(cy - fg.height / 2))), fg)
    return out


def comp(bgim, fgl, blend, mode):
    a = np.asarray(bgim, np.float32) / 255; b = np.asarray(fgl, np.float32) / 255
    fa = b[..., 3:4] * max(0.0, min(1.0, blend))
    if mode == 'Screen':
        rgb = a[..., :3] + b[..., :3] * fa - a[..., :3] * b[..., :3] * fa
        out = np.concatenate([rgb, a[..., 3:4]], -1)
    else:
        rgb = b[..., :3] * fa + a[..., :3] * a[..., 3:4] * (1 - fa)
        al = fa + a[..., 3:4] * (1 - fa)
        out = np.concatenate([np.where(al > 1e-5, rgb / np.maximum(al, 1e-5), 0), al], -1)
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8), 'RGBA')


class Sim:
    def __init__(self, p):
        self.p = p; self.c = p.c
        self.L = {n: f for n, f, g in p.s.L}; self.SQ = {x[0]: x for x in p.s.SQ}
        self.log = set()

    def node(self, name, t, memo):
        if name in memo: return memo[name]
        if name in self.L: r = tex(self.L[name])
        elif name in self.SQ:
            r = Image.new('RGBA', (int(540 * S * 2), int(960 * S * 2)), (60, 70, 90, 255))
            d = ImageDraw.Draw(r)
            for i in range(0, r.width, 40): d.line([(i, 0), (i + 200, r.height)], fill=(90, 100, 125, 255), width=6)
        else:
            nm, typ, inp, pos, grp = self.c.byname[name]
            g = lambda k, d=None: ev(inp.get(k, d), t)
            src = lambda k: self.node(inp[k].op, t, memo) if isinstance(inp.get(k), fgen.Conn) else None
            if typ == 'Background':
                w, h = int(g('Width', W) * S), int(g('Height', H) * S)
                r = Image.new('RGBA', (w, h), tuple(int(255 * min(1, max(0, g(k, 0)) / max(g('TopLeftAlpha', 1), 1e-5))) for k in
                                                     ('TopLeftRed', 'TopLeftGreen', 'TopLeftBlue')) + (int(255 * g('TopLeftAlpha', 1)),))
            elif typ == 'Merge':
                b = src('Background'); f = src('Foreground')
                cen = g('Center', (0.5, 0.5)); sz = g('Size', 1.0); ang = g('Angle', 0); bl = g('Blend', 1.0)
                mode = inp.get('ApplyMode').s if inp.get('ApplyMode') else 'Normal'
                r = b if (f is None or bl <= 0.001) else comp(b, place(b, f, cen, sz, ang), bl, mode)
            elif typ == 'Crop':
                i = src('Input'); xs, ys = int(g('XSize') * S), int(g('YSize') * S)
                r = i.crop((0, i.height - max(1, ys), max(1, xs), i.height))
            elif typ in ('BrightnessContrast', 'ColorCorrector'):
                i = src('Input'); a = np.asarray(i, np.float32)
                if typ == 'BrightnessContrast':
                    gn = g('Gain', 1.0); sat = g('Saturation', 1.0)
                    rgb = a[..., :3] * gn; l = rgb.mean(-1, keepdims=True); rgb = l + (rgb - l) * sat
                else:
                    rgb = a[..., :3] * np.array([g('MasterRedGain', 1), g('MasterGreenGain', 1), g('MasterBlueGain', 1)], np.float32)
                r = Image.fromarray(np.clip(np.concatenate([rgb, a[..., 3:4]], -1), 0, 255).astype(np.uint8), 'RGBA')
            elif typ == 'Blur':
                r = src('Input').filter(ImageFilter.GaussianBlur(g('XBlurSize', 1) * S * 0.6))
            elif typ == 'Transform':
                i = src('Input'); cen = g('Center', (0.5, 0.5)); sz = g('Size', 1.0); ang = g('Angle', 0)
                piv = g('Pivot', (0.5, 0.5))
                if piv != (0.5, 0.5) and ang:
                    pass
                cen = (cen[0] + (0.5 - 0.5), cen[1])
                r = place(Image.new('RGBA', i.size, (0, 0, 0, 0)), i, cen, sz, ang) if (cen != (0.5, 0.5) or sz != 1 or ang) else i
            elif typ == 'TextPlus':
                s_ = g('StyledText', ''); sz = g('Size', 0.08); cen = g('Center', (0.5, 0.5))
                r = Image.new('RGBA', (WS, HS), (0, 0, 0, 0)); d = ImageDraw.Draw(r)
                f = ImageFont.truetype(FONT, max(6, int(sz * W * S * 0.95)))
                col = tuple(int(255 * g(k, 1)) for k in ('Red1', 'Green1', 'Blue1'))
                tw = d.textlength(str(s_), font=f); asc, des = f.getmetrics()
                d.text((cen[0] * WS - tw / 2, (1 - cen[1]) * HS - (asc + des) / 2), str(s_), font=f, fill=col + (255,), stroke_width=2,
                       stroke_fill=(8, 16, 36, 255))
            elif typ == 'Renderer3D':
                r = self.render3d(inp['SceneInput'].op, t, memo)
            else:
                self.log.add(typ); r = Image.new('RGBA', (WS, HS), (0, 0, 0, 0))
        memo[name] = r
        return r

    def render3d(self, scene, t, memo):
        """flat approximation: each textured plane drawn at its projected height, x-squashed by cos(rotY)"""
        out = Image.new('RGBA', (WS, HS), (0, 0, 0, 0))
        nm, typ, inp, pos, grp = self.c.byname[scene]
        for k, v in inp.items():
            if not isinstance(v, fgen.Conn): continue
            n2 = self.c.byname.get(v.op)
            if not n2 or n2[1] != 'Transform3D': continue
            ry = ev(n2[2].get('Transform3DOp.Rotate.Y', 0), t); ty = ev(n2[2].get('Transform3DOp.Translate.Y', 0), t)
            pl = self.c.byname[n2[2]['SceneInput'].op]
            ph = pl[2]['SurfacePlaneInputs.Height']; pw = pl[2]['SurfacePlaneInputs.Width']
            im = self.node(pl[2]['MaterialInput'].op, t, memo)
            hp = ph / (2 * 0.2125 * 8.0) * HS; wp = hp * pw / ph * abs(math.cos(math.radians(ry)))
            im = im.resize((max(1, int(wp)), max(1, int(hp))), Image.BILINEAR)
            out.paste(im, (int(WS / 2 - wp / 2), int(HS / 2 - hp / 2 - ty / (2 * 0.2125 * 8.0) * HS)), im)
        return out

    def frame(self, t):
        return self.node(self.c.out_src, t, {})


def run(ks, picks=(0.12, 0.55, 0.97)):
    os.makedirs('/tmp/qa', exist_ok=True); thumbs = []
    for k in ks:
        p = AD.ALL[k - 1](); fgen_finish = AD.finish if hasattr(AD, 'finish') else None
        from k2d import finish
        finish(p.s, p.img)
        sim = Sim(p); row = []
        for fr in picks:
            t = min(p.N - 1, int(round(fr * (p.N - 1))))
            im = sim.frame(t).convert('RGB')
            d = ImageDraw.Draw(im); d.text((8, 8), 'A%02d f%d' % (k, t), fill=(255, 255, 0))
            row.append(im)
        if sim.log: print('A%02d unsupported:' % k, sim.log)
        sheet = Image.new('RGB', (WS * len(row), HS)); [sheet.paste(im, (i * WS, 0)) for i, im in enumerate(row)]
        sheet.save('/tmp/qa/qa_%02d.jpg' % k, quality=85); thumbs.append(sheet)
        print('A%02d ok' % k)
    return thumbs


if __name__ == '__main__':
    ks = [int(a) for a in sys.argv[1:]] or list(range(1, 18))
    run(ks)
