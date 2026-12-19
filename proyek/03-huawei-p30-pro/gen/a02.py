# a02.py - adegan 2 (VO 5.93-10.73 s, 144 frames): "Tahun 2019, ada HP yang kameranya bisa ngintip sampai 50 kali lebih dekat."
#  l0-34    3D night stage (blue-violet), calendar card "TAHUN 2019" flips in
#  l34-72   the mystery phone (no logos, dark, violet rim light) slides in, calendar moves up-left
#  l72-143  camera pushes in on the camera module, yellow rings radiate from the periscope window,
#           red badge counts 1x -> 50x (lands on "50" at l99) with a yellow lock ring
# Local frame l = global frame - 178.  VO: Tahun l0, 2019 l6, ada l36, HP l44, kameranya l58, bisa l72, ngintip l80,
# sampai l91, 50 l99, kali l114, lebih l122, dekat l130, VO ends l139.
from common import *

N = 144
s = Scene(N); c = s.c

# ---------- stage (Nokia recipe) ----------
c.g('Panggung')
Lf = s.loader('L_floor', 'floor.png'); Lw = s.loader('L_wall', 'wall_hw.png'); Lbm = s.loader('L_beam', 'beam.png')
parts = [plane(c, 'Wall', 18, 18, pos=(0, 3.0, -7), img=Lw),
         plane(c, 'Floor', 26, 26, pos=(0, -1.5, 0), rot=(-90, 0, 0), img=Lf),
         plane(c, 'Beam', 4.5, 9, pos=(0, 2.6, -1.2), img=Lbm, opacity=0.8)]

# ---------- calendar ----------
c.g('Kalender_2019')
Lcal = s.loader('L_cal', 'a02_cal2019.png')
calp = plane(c, 'Cal', 1.6, 1.8, img=Lcal)
cal = xform3d(c, 'CalXf', calp, pos=(0, 2.6, -0.5))
MV = sm('(time-31)/15')                                  # calendar flies up and away as the phone arrives
c.set(cal, 'Transform3DOp.Translate.X', Expr('(-0.6*%s)' % MV))
c.set(cal, 'Transform3DOp.Translate.Y', Expr('(2.6+1.6*%s)' % MV))
c.set(cal, 'Transform3DOp.Translate.Z', Expr('(-0.5-1.5*%s)' % MV))
c.set(cal, 'Transform3DOp.Rotate.Y', Expr('(70*(1-%s))' % sm('(time+2)/10')))
CALPOP = 'iif(time<-3,0,1-exp(-(time+3)/4)*cos((time+3)*0.366667))'   # pop_expr(-3) would write 'time--3' (a Lua comment!)
c.set(cal, 'Transform3DOp.Scale.X', Expr('(%s*(1-%s))' % (CALPOP, MV)))
parts.append(cal)

# ---------- mystery phone ----------
c.g('HP_Misterius')
PH = 3.0; PW = PH * 1000 / 2127.0
Lp = s.loader('L_phone', 'phone_back_crystal.png')     # adez 2026-12-04: Breathing Crystal colour from k05.jpg
pdk = bc(c, 'PhoneDark', Lp, gain=1.0, sat=1.0)
Lrim = s.loader('L_rim', 'phone_rim.png')
Lglow = s.loader('L_glow', 'glow_violet.png')
PX, PY = -0.409, 0.809                                   # periscope window, local to the phone plane
grp = [plane(c, 'BackGlow', 4.6, 4.6, pos=(0, 0.2, -0.45), img=Lglow, opacity=0.9),
       plane(c, 'Rim', PW * 1300 / 1000.0, PH * 2427 / 2127.0, pos=(0, 0, -0.02), img=Lrim),
       plane(c, 'PhoneP', PW, PH, img=pdk)]
c.g('Cincin_Zoom_Periskop')
Lpg = s.loader('L_peri', 'peri_glow.png')
PULSE = '(%s*(0.7+0.3*sin(time*0.6)))' % cl('(time-78)/6')
pgl = plane(c, 'PeriGlow', 0.2, 0.2, pos=(PX, PY, 0.02), img=Lpg)
c.set(pgl, 'MtlStdInputs.Diffuse.Opacity', Expr('(%s*%s)' % (PULSE, cl('(144-time)/4'))))
grp.append(pgl)
Lr = s.loader('L_ring', 'ring_y.png')
for k in range(3):
    t0 = 82 + 9 * k
    fr = '((time-%d)/27-floor((time-%d)/27))' % (t0, t0)
    rp = plane(c, 'Ring%d' % k, 1.0, 1.0, pos=(PX, PY, 0.03 + 0.002 * k), img=Lr)
    c.set(rp, 'Transform3DOp.Scale.X', Expr('(0.3+1.5*%s)' % fr))
    c.set(rp, 'MtlStdInputs.Diffuse.Opacity', Expr('(%s*(1-%s)*%s)' % (on(t0), fr, cl('(140-time)/5'))))
    grp.append(rp)
lock = plane(c, 'LockRing', 0.32, 0.32, pos=(PX, PY, 0.04), img=Lr)
c.set(lock, 'Transform3DOp.Scale.X', Expr(pop_expr(99, 10)))
grp.append(lock)
c.g('HP_Misterius')
phone = xform3d(c, 'PhoneXf', merge3d(c, 'PhoneGrp', grp))
IN = sm('(time-30)/24')
c.set(phone, 'Transform3DOp.Translate.X', Expr('(2.4-2.15*%s)' % IN))
c.set(phone, 'Transform3DOp.Translate.Y', Expr('(-0.1+0.2*%s)' % IN))
c.set(phone, 'Transform3DOp.Translate.Z', Expr('(1.0-1.0*%s)' % IN))
c.set(phone, 'Transform3DOp.Rotate.Y', Expr('(-50+40*%s+6*%s)' % (IN, cl('(time-58)/86'))))
# floor reflection of the phone body only
c.g('Pantulan_Lantai')
refl = xform3d(c, 'PhoneRefl', plane(c, 'PhoneReflP', PW, PH, img=pdk, opacity=0.15), scale=(1, -1, 1))
for ax in 'XZ':
    c.set(refl, 'Transform3DOp.Translate.' + ax, Expr('PhoneXf.Transform3DOp.Translate.%s' % ax))
c.set(refl, 'Transform3DOp.Translate.Y', Expr('-3.0-PhoneXf.Transform3DOp.Translate.Y'))
c.set(refl, 'Transform3DOp.Rotate.Y', Expr('PhoneXf.Transform3DOp.Rotate.Y'))
parts += [refl, phone]

# ---------- camera ----------
c.g('Kamera_3D')
cam = camera(c, 'Cam', 35, (0, 2.5, 8.5), (0, 2.6, 0))
for ax, keys in zip('XYZ', [[(0, 0), (34, 0), (64, 0.2), (74, 0.2), (139, -0.12)],
                            [(0, 2.5), (34, 2.45), (64, 0.45), (74, 0.45), (139, 0.95)],
                            [(0, 8.5), (34, 8.8), (64, 11.2), (74, 11.2), (139, 4.6)]]):
    c.set(cam, 'Transform3DOp.Translate.' + ax, Expr(ease_expr(keys)))
for ax, keys in zip('XYZ', [[(0, 0), (34, 0), (64, 0.2), (74, 0.2), (139, -0.16)],
                            [(0, 2.6), (34, 2.6), (64, 0.25), (74, 0.25), (139, 0.9)],
                            [(0, 0), (74, 0), (139, 0.05)]]):
    c.set(cam, 'Transform3DOp.Target.' + ax, Expr(ease_expr(keys)))
parts.append(cam)

img = softglow(c, 'Glow', render3d(c, 'Render3D', merge3d(c, 'Scene', parts)), size=18, gain=0.7, threshold=0.55)
img = merge(c, 'VigM', img, vignette(c, strength=0.55, inner=0.45))
c.g('Film_Look')
img = s.film(img, blend=0.55, grain=0.1)

# ---------- 2D: counter badge + captions ----------
c.g('Badge_Zoom_1x_50x')
BX, BY = 0.76, py(640)
BPOP = '(%s*(1+0.12*iif(time>=99,exp(-(time-99)/3),0)))' % pop_expr(80, 10)
img = s.layer(img, 'Badge', 'badge_red.png', center=(BX, BY), size=BPOP)
V = '(1+49*%s)' % sm('(time-80)/19')
cnt = text(c, 'Counter', '1x', W, H, center=(BX, BY), size=0.075, font='Poppins', style='Bold',
           expr='Text(string.format("%%dx", floor(%s+0.5)))' % V)
c.set(cnt, 'Size', Expr('(0.075*%s)' % BPOP))
img = merge(c, 'CounterM', img, cnt)
CY = py(1450)
for nm_, t0, t1 in [('cap1', 36, 72), ('cap2', 72, 99), ('cap3', 99, 144)]:
    c.g('Caption_' + nm_[3:])
    img = s.layer(img, nm_.capitalize(), 'a02_%s.png' % nm_, center=(0.5, CY),
                  size='(0.85+0.15*%s)' % pop_expr(t0, 8), blend=on(t0, t1))
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    print(s.save(B + 'tes/tes_adegan2.comp'))
