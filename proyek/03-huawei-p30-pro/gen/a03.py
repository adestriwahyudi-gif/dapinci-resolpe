# a03.py - adegan 3 (VO 10.73-15.07 s, 130 frames): "Rahasianya kamera periskop, lensanya tidur menyamping di dalam badan HP."
#  l0-6     continues scene 2's last frame (close on the periscope window), 50x badge + lock ring pop away
#  l4-24    x-ray scan sweeps the phone left -> right (dark photo -> blueprint), camera pulls back
#  l28-50   the periscope module lifts out of the window, turns to face us and grows (chip KAMERA PERISKOP)
#  l60-88   light beam drops into the prism, bends 90 deg and runs through the sideways lenses to the sensor
#  l96-114  module sinks back into its housing, camera pulls back to the whole x-ray phone ("di dalam badan HP")
# Local frame l = global frame - 322.  VO: Rahasianya l6, kamera l25, periskop l37, lensanya l60, tidur l72,
# menyamping l80, di l94, dalam l98, badan l106, HP l114, VO ends l124.
from common import *

N = 130
s = Scene(N); c = s.c

# ---------- stage (same as scene 2) ----------
c.g('Panggung')
Lf = s.loader('L_floor', 'floor.png'); Lw = s.loader('L_wall', 'wall_hw.png'); Lbm = s.loader('L_beam', 'beam.png')
parts = [plane(c, 'Wall', 18, 18, pos=(0, 3.0, -7), img=Lw),
         plane(c, 'Floor', 26, 26, pos=(0, -1.5, 0), rot=(-90, 0, 0), img=Lf),
         plane(c, 'Beam', 4.5, 9, pos=(0, 2.6, -1.2), img=Lbm, opacity=0.8)]

# ---------- phone texture: dark photo -> x-ray, swept left -> right in texture space ----------
c.g('HP_Xray')
PH = 3.0; PW = PH * 1000 / 2127.0
TW, TH = 1000, 2127
Lp = s.loader('L_phone', 'phone_back_crystal.png')     # same Breathing Crystal phone as scene 2
pdk = bc(c, 'PhoneDark', Lp, gain=1.0, sat=1.0)
Lx = s.loader('L_xray', 'a03_xray.png')
XE = '(-0.05+1.1*%s)' % sm('(time-4)/20')
mk = c.add('RectangleMask', 'XrayMask', {'MaskWidth': TW, 'MaskHeight': TH, 'UseFrameFormatSettings': 0, 'PixelAspect': (1, 1),
                                         'Center': Expr(P('(%s-1)' % XE, '0.5'), (0.5, 0.5)), 'Width': 2.0, 'Height': 4.0, 'SoftEdge': 0.01})
tex = merge(c, 'XrayM', pdk, Lx); c.set(tex, 'EffectMask', Conn(mk, 'Mask'))
Lsc = s.loader('L_scan', 'a03_scan.png')
tex = merge(c, 'ScanM', tex, Lsc); c.set(tex, 'Center', Expr(P(XE, '0.5'), (0.5, 0.5)))
c.set(tex, 'Blend', Expr('(%s*%s)' % (cl('(time-3)/2'), cl('(26-time)/3'))))
DIM = '(1-0.35*%s*(1-%s))' % (sm('(time-30)/16'), sm('(time-96)/16'))   # phone dims while the module is out
tex = c.add('BrightnessContrast', 'TexDim', {'Input': Conn(tex), 'Gain': Expr(DIM)})

Lrim = s.loader('L_rim', 'phone_rim.png'); Lglow = s.loader('L_glow', 'glow_violet.png')
PX, PY = -0.409, 0.809
grp = [plane(c, 'BackGlow', 4.6, 4.6, pos=(0, 0.2, -0.45), img=Lglow, opacity=0.9),
       plane(c, 'Rim', PW * 1300 / 1000.0, PH * 2427 / 2127.0, pos=(0, 0, -0.02), img=Lrim),
       plane(c, 'PhoneP', PW, PH, img=tex)]
c.g('Cincin_Kunci')
Lr = s.loader('L_ring', 'ring_y.png')
lock = plane(c, 'LockRing', 0.32, 0.32, pos=(PX, PY, 0.04), img=Lr)
c.set(lock, 'Transform3DOp.Scale.X', Expr('(1-%s)' % sm('time/6')))
grp.append(lock)
c.g('HP_Xray')
phone = xform3d(c, 'PhoneXf', merge3d(c, 'PhoneGrp', grp), pos=(0.25, 0.1, 0))
ROTY = '(-4.07*(1-%s))' % sm('time/40')
c.set(phone, 'Transform3DOp.Rotate.Y', Expr(ROTY))
c.g('Pantulan_Lantai')
refl = xform3d(c, 'PhoneRefl', plane(c, 'PhoneReflP', PW, PH, img=tex, opacity=0.15), pos=(0.25, -3.1, 0), scale=(1, -1, 1))
c.set(refl, 'Transform3DOp.Rotate.Y', Expr(ROTY))
parts += [refl, phone]

# ---------- periscope module (local: prism at origin, light enters along +z, lenses along +x, sensor at x=0.92) ----------
c.g('Modul_Periskop')
VIS = cl('(time-24)/4')
M = '(%s*(1-%s))' % (sm('(time-28)/22'), sm('(time-96)/18'))       # 0 = inside the phone, 1 = lifted out
mod = []
def mp(name, w, h, pos=(0, 0, 0), rot=(0, 0, 0), img=None, op=1.0, extra=None):
    p = plane(c, name, w, h, pos=pos, rot=rot, img=img)
    o = '(%s*%s)' % (num(op), VIS) if extra is None else '(%s*%s*%s)' % (num(op), VIS, extra)
    c.set(p, 'MtlStdInputs.Diffuse.Opacity', Expr(o)); mod.append(p); return p
Ltri = s.loader('L_tri', 'a03_prism_tri.png'); Lgf = s.loader('L_gface', 'a03_glass_face.png'); Lmir = s.loader('L_mirror', 'a03_mirror.png')
Llens = s.loader('L_lens', 'a03_lens.png'); Llg = s.loader('L_lensglow', 'a03_lens_glow.png')
Lsen = s.loader('L_sensor', 'a03_sensor.png'); Lsg = s.loader('L_sensglow', 'a03_sensor_glow.png')
Lhou = s.loader('L_housing', 'a03_housing.png'); Lbeam = s.loader('L_lbeam', 'a03_beam.png'); L90 = s.loader('L_90', 'a03_90.png')
h = 0.09
mp('PrismF', 2 * h, 2 * h, pos=(0, 0.1, 0), rot=(90, 0, 0), img=Ltri)          # triangle faces (texture up = +z)
mp('PrismB', 2 * h, 2 * h, pos=(0, -0.1, 0), rot=(90, 0, 0), img=Ltri)
mp('PrismTop', 2 * h, 0.2, pos=(0, 0, h), img=Lgf)                            # entry face
mp('PrismExit', 2 * h, 0.2, pos=(h, 0, 0), rot=(0, 90, 0), img=Lgf)           # exit face
mp('PrismMirror', 2 * h * math.sqrt(2), 0.2, rot=(0, 45, 0), img=Lmir, op=0.85)
mp('HouseTop', 0.75, 0.26, pos=(0.515, 0, 0.11), img=Lhou)
mp('HouseBot', 0.75, 0.26, pos=(0.515, 0, -0.11), img=Lhou)
LX = [0.24, 0.34, 0.44, 0.56, 0.68]; LD = [0.17, 0.2, 0.18, 0.15, 0.17]
BEAM_T0, BEAM_DT, XS = 67, 20, 0.92                                          # bent beam front: x = XS*cl((t-67)/20)
FADE = cl('(98-time)/5')
for k, (x, dd) in enumerate(zip(LX, LD)):
    mp('Lens%d' % k, dd, dd, pos=(x, 0, 0), rot=(0, 90, 0), img=Llens, op=0.9)
    tk = BEAM_T0 + BEAM_DT * x / XS
    mp('LensG%d' % k, dd * 1.5, dd * 1.5, pos=(x + 0.004, 0, 0), rot=(0, 90, 0), img=Llg, op=0.8,
       extra='(%s*%s)' % (cl('(time-%.2f)/2' % tk), FADE))
mp('Sensor', 0.22, 0.22, pos=(XS, 0, 0), rot=(0, 90, 0), img=Lsen)
mp('SensorG', 0.5, 0.5, pos=(XS - 0.006, 0, 0), rot=(0, 90, 0), img=Lsg, op=1.0,
   extra='(%s*(0.55+0.45*exp(-(time-%d)/5))*%s)' % (cl('(time-%d)/2' % (BEAM_T0 + BEAM_DT)), BEAM_T0 + BEAM_DT, FADE))
c.g('Tanda_90_Derajat')
mk90 = mp('Mark90', 0.36, 0.36, pos=(0.18, 0, 0.18), rot=(90, 0, 0), img=L90, extra='(%s*%s)' % (cl('(time-72)/4'), FADE))


c.g('Sinar_Cahaya')
def beam_pair(name):
    a = plane(c, name + 'A', 1, 0.08, img=Lbeam); b = plane(c, name + 'B', 1, 0.08, rot=(90, 0, 0), img=Lbeam)
    for q in (a, b): c.set(q, 'MtlStdInputs.Diffuse.Opacity', Expr(FADE))       # fade out in place (no retracting)
    return merge3d(c, name + 'G', [a, b])


L0 = 2.2
F_IN = '(%s*(1-%s))' % (num(L0), sm('(time-60)/7'))                          # front of the incoming beam (local z)
bin_ = xform3d(c, 'BeamInXf', beam_pair('BeamIn'), rot=(0, -90, 0))
c.set(bin_, 'Transform3DOp.Translate.Z', Expr('((%s+%s)/2)' % (num(L0), F_IN)))
c.set(bin_, 'Transform3DOp.ScaleLock', 0)
c.set(bin_, 'Transform3DOp.Scale.X', Expr('max(0.001,(%s-%s)*iif(time>=60,1,0))' % (num(L0), F_IN)))
F_X = '(%s*%s)' % (num(XS), cl('(time-%d)/%d' % (BEAM_T0, BEAM_DT)))
bx = xform3d(c, 'BeamXXf', beam_pair('BeamX'))
c.set(bx, 'Transform3DOp.Translate.X', Expr('(%s/2)' % F_X))
c.set(bx, 'Transform3DOp.ScaleLock', 0)
c.set(bx, 'Transform3DOp.Scale.X', Expr('max(0.001,%s)' % F_X))
mod += [bin_, bx]

c.g('Modul_Periskop')
ms = xform3d(c, 'ModS', merge3d(c, 'ModGrp', mod))                            # scale (local), flattened when inside
c.set(ms, 'Transform3DOp.ScaleLock', 0)
for ax in 'XY':
    c.set(ms, 'Transform3DOp.Scale.' + ax, Expr('(0.8+0.65*%s)' % M))
c.set(ms, 'Transform3DOp.Scale.Z', Expr('(0.12+1.33*%s)' % M))
mrx = xform3d(c, 'ModRx', ms); c.set(mrx, 'Transform3DOp.Rotate.X', Expr('(-90*%s)' % M))
mxf = xform3d(c, 'ModXf', mrx); c.set(mxf, 'Transform3DOp.Rotate.Y', Expr('(30*%s)' % M))
IN0 = (0.25 + PX, 0.1 + PY, 0.004); EX0 = (-0.37, 0.75, 1.333)
for ax, a0, a1 in zip('XYZ', IN0, EX0):
    c.set(mxf, 'Transform3DOp.Translate.' + ax, Expr('(%s+%s*%s)' % (num(a0), num(a1 - a0), M)))
parts.append(mxf)

# ---------- camera ----------
c.g('Kamera_3D')
cam = camera(c, 'Cam', 35, (-0.12, 0.95, 4.6), (-0.16, 0.9, 0.05))
for ax, keys in zip('XYZ', [[(0, -0.12), (4, -0.12), (26, 0.1), (54, 0.1), (94, 0.1), (118, 0.15)],
                            [(0, 0.95), (4, 0.95), (26, 0.75), (54, 1.0), (94, 0.95), (118, 0.3)],
                            [(0, 4.6), (4, 4.6), (26, 6.2), (54, 8.0), (94, 7.7), (118, 7.6)]]):
    c.set(cam, 'Transform3DOp.Translate.' + ax, Expr(ease_expr(keys)))
for ax, keys in zip('XYZ', [[(0, -0.16), (4, -0.16), (26, 0.1), (54, 0.1), (94, 0.1), (118, 0.15)],
                            [(0, 0.9), (4, 0.9), (26, 0.6), (54, 0.72), (94, 0.7), (118, 0.15)],
                            [(0, 0.05), (4, 0.05), (26, 0.0), (54, 1.0), (94, 1.0), (118, 0.0)]]):
    c.set(cam, 'Transform3DOp.Target.' + ax, Expr(ease_expr(keys)))
parts.append(cam)

img = softglow(c, 'Glow', render3d(c, 'Render3D', merge3d(c, 'Scene', parts)), size=18, gain=0.7, threshold=0.55)
img = merge(c, 'VigM', img, vignette(c, strength=0.55, inner=0.45))
c.g('Film_Look')
img = s.film(img, blend=0.55, grain=0.1)

# ---------- 2D: scene 2's badge leaves, chip + captions ----------
c.g('Badge_50x_Keluar')
BX, BY = 0.76, py(640)
BOUT = '(1-%s)' % sm('time/6')
img = s.layer(img, 'Badge', 'badge_red.png', center=(BX, BY), size=BOUT, blend=on(0, 7))
cnt = text(c, 'Counter', '50x', W, H, center=(BX, BY), size=0.075, font='Poppins', style='Bold')
c.set(cnt, 'Size', Expr('(0.075*%s)' % BOUT))
img = merge(c, 'CounterM', img, cnt); c.set(img, 'Blend', Expr(on(0, 7)))
CY = py(1450)
c.g('Caption_1')
img = s.layer(img, 'Cap1', 'a03_cap1.png', center=(0.5, CY), size='(0.85+0.15*%s)' % pop_expr(6, 8), blend=on(6, 34))
c.g('Chip_Kamera_Periskop')
img = s.layer(img, 'Chip', 'a03_chip.png', center=(0.5, CY), size='(0.8*%s)' % pop_expr(34, 10), blend=on(34, 60))
c.g('Caption_2')
img = s.layer(img, 'Cap2', 'a03_cap2.png', center=(0.5, CY), size='(0.85+0.15*%s)' % pop_expr(60, 8), blend=on(60, 94))
c.g('Caption_3')
img = s.layer(img, 'Cap3', 'a03_cap3.png', center=(0.5, CY), size='(0.85+0.15*%s)' % pop_expr(94, 8), blend=on(94, 130))
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    print(s.save(B + 'tes/tes_adegan3.comp'))
