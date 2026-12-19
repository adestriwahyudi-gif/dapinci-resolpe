# tes_adegan1.py - 3D style test for Nokia 9 scene 1 (hook): dark 3D stage, mystery phone (logo removed),
# 5 lens rings pop with 3D numbers, camera push-in then pull-back revealing a grey 1-camera phone with crown.
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from fgen import *
N = 156
TEX = 'D:/Video Kerja/Nokia 9 Pure View/tes/tex/'
c = Comp(N)
LOADERS = []
def loader(name, fn):
    LOADERS.append((name, fn)); c.byname[name] = [name, 'Loader', {}, (0, 0)]; return name
def loader_text(name, fn, pos):
    return f'''\t\t{name} = Loader {{
\t\t\tClips = {{
\t\t\t\tClip {{
\t\t\t\t\tID = "Clip1",
\t\t\t\t\tFilename = "{TEX}{fn}",
\t\t\t\t\tFormatID = "PNGFormat",
\t\t\t\t\tLengthSetManually = true,
\t\t\t\t\tTrimIn = 0,
\t\t\t\t\tTrimOut = 0,
\t\t\t\t\tExtendFirst = 0,
\t\t\t\t\tExtendLast = {N-1},
\t\t\t\t\tLoop = 1,
\t\t\t\t\tAspectMode = 0,
\t\t\t\t\tDepth = 0,
\t\t\t\t\tTimeCode = 0,
\t\t\t\t\tGlobalStart = 0,
\t\t\t\t\tGlobalEnd = {N-1}
\t\t\t\t}}
\t\t\t}},
\t\t\tInputs = {{
\t\t\t\tGlobalOut = Input {{ Value = {N-1}, }},
\t\t\t}},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ -220, {pos} }} }},
\t\t}},
'''
Lp = loader('L_phone', 'phone_back.png'); Lf = loader('L_floor', 'floor.png'); Lw = loader('L_wall', 'wall.png')
Lr = loader('L_ring', 'ring.png'); Ls = loader('L_single', 'phone_single.png'); Lb = loader('L_beam', 'beam.png'); Lc = loader('L_crown', 'crown.png')
PH, PW = 3.0, 3.0 * 900 / 1851
phone_dark = bc(c, 'PhoneDark', Lp, gain=0.62, sat=0.9)
floor = plane(c, 'Floor', 26, 26, pos=(0, -1.5, 0), rot=(-90, 0, 0), img=Lf)
wall = plane(c, 'Wall', 18, 18, pos=(0, 3.0, -7), img=Lw)
beam = plane(c, 'Beam', 4.5, 9, pos=(0, 2.6, -1.2), img=Lb, opacity=0.8)
phone = plane(c, 'Phone', PW, PH, img=phone_dark)
lens = [(0.0, 1.243), (-0.215, 0.870), (0.0, 0.998), (0.215, 0.870), (0.0, 0.746)]
parts = [phone]
for k, (x, y) in enumerate(lens):
    t0 = 12 + k * 10
    parts.append(plane(c, 'Ring%d' % (k + 1), 0.21, 0.21, pos=(x, y, 0.03), img=Lr, scale=Expr(pop_expr(t0, 9))))
    Ln = loader('L_num%d' % (k + 1), 'num%d.png' % (k + 1))
    dx, dy = [(0, 0.115), (-0.135, 0), (0, 0.112), (0.135, 0), (0, -0.125)][k]
    parts.append(plane(c, 'Num%d' % (k + 1), 0.095, 0.095, pos=(x + dx, y + dy, 0.032), img=Ln, scale=Expr(pop_expr(t0 + 2, 9))))
grp = merge3d(c, 'PhoneGrp', parts)
roty = ease_expr([(0, -24), (156, -8)])
phone_x = xform3d(c, 'PhoneXf', grp); c.set(phone_x, 'Transform3DOp.Rotate.Y', Expr(roty))
refl_p = plane(c, 'PhoneRefl', PW, PH, img=phone_dark, opacity=0.16)
refl = xform3d(c, 'PhoneReflXf', refl_p, pos=(0, -3.0, 0), scale=(1, -1, 1)); c.set(refl, 'Transform3DOp.Rotate.Y', Expr(roty))
single = plane(c, 'Single', PW, PH, img=Ls, rot=(0, 14, 0))
sx = Anim([(0, 7.0), (88, 7.0), (114, 2.15), (156, 2.0)], 'ease')
single_x = xform3d(c, 'SingleXf', single); c.set(single_x, 'Transform3DOp.Translate.X', sx)
crown = plane(c, 'Crown', 1.2, 0.98, pos=(0, 2.15, 0.05), img=Lc, scale=Expr(pop_expr(118, 10)))
crown_x = xform3d(c, 'CrownXf', crown); c.set(crown_x, 'Transform3DOp.Translate.X', sx)
cam = camera(c, 'Cam', 35, (0.35, 1.05, 1.6), (0, 0.98, 0))
for ax, keys in zip('XYZ', [[(0, 0.5), (70, 0.2), (100, 0.8), (156, 1.05)], [(0, 1.05), (70, 1.0), (100, 0.8), (156, 0.5)], [(0, 3.4), (70, 2.5), (100, 9.0), (156, 21.0)]]):
    c.set(cam, 'Transform3DOp.Translate.' + ax, Anim(keys, 'smooth'))
for ax, keys in zip('XYZ', [[(0, 0), (70, 0), (156, 1.05)], [(0, 0.98), (70, 0.98), (156, 0.25)], [(0, 0), (156, 0)]]):
    c.set(cam, 'Transform3DOp.Target.' + ax, Anim(keys, 'smooth'))
scene = merge3d(c, 'Scene', [wall, floor, beam, refl, phone_x, single_x, crown_x, cam])
r = render3d(c, 'Render3D', scene)
img = softglow(c, 'Glow', r, size=18, gain=0.7, threshold=0.55)
img = merge(c, 'VigM', img, vignette(c, strength=0.55, inner=0.45))
def label(name, s, center, size, t_in, t_out, color=(1, 1, 1)):
    t = text(c, name, s, W, H, center=center, size=size, font='Poppins', style='Black', color=color, shadow=(0.004, -0.006, 6, 0.8))
    c.set(t, 'Size', Expr('%s*%s' % (num(size), pop_expr(t_in, 10))))
    return t, window_expr(t_in, t_out, 5)
for nm, s, cen, sz, a, b, col in [('T_apa', 'HP APA INI?', (0.5, 0.87), 0.10, 2, 58, (0.8, 0.85, 0.95)),
                                  ('T_5', '5 KAMERA', (0.5, 0.87), 0.15, 60, 156, (1, 1, 1)),
                                  ('T_vs', 'vs 1 KAMERA', (0.5, 0.80), 0.09, 104, 156, (0.85, 0.85, 0.9)),
                                  ('T_kok', 'KOK BISA?', (0.5, 0.11), 0.13, 126, 156, (1.0, 0.77, 0.0))]:
    t, w = label(nm, s, cen, sz, a, b, col)
    img = merge(c, nm + 'M', img, t); c.set(img, 'Blend', Expr(w))
c.output(img)
txt = c.text()
blocks = ''.join(loader_text(n, f, 33 * k) for k, (n, f) in enumerate(LOADERS))
# drop the placeholder entries (they were only for name reservation, never emitted because not in c.tools)
txt = txt.replace('\tTools = {\n', '\tTools = {\n' + blocks, 1)
open('/mnt/project-files/nokia9/tes/tes_adegan1.comp', 'w', encoding='utf-8').write(txt)
print(len(c.tools) + len(LOADERS), 'tools')
