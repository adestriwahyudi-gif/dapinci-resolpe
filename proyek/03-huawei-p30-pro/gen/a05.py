# a05.py - adegan 5 (VO 19.43-24.73 s, 159 frames): "Kamera utamanya 40 MP, sensornya beda sendiri, nangkep cahaya lebih banyak."
#  l0-64    crystal phone, camera pushes in on the main lens; yellow lock ring + red badge "40 MP" (l30)
#  l64-108  phone dims, sensor card pops: normal RGGB filter -> glitch -> Huawei's RYYB (on "beda", l82)
#  l105-159 RGGB vs RYYB side by side, light meters fill: grey ~55 %, yellow 100 % ("lebih banyak", l133)
# Local frame l = global frame - 583.  VO: Kamera l4, utamanya l16, 40 l30, MP l47, sensornya l70, beda l82, sendiri l90,
# nangkep l108, cahaya l118, lebih l133, banyak l143, VO ends l153.
from rest import *

N = 159
s = Scene(N); c = s.c
parts = stage(s)
LX, LY = LENS_MAIN
c.g('Cincin_Lensa_Utama')
lock = plane(c, 'LockRing', 0.36, 0.36, pos=(LX, LY, 0.03), img=s.loader('L_ring', 'ring_y.png'))
c.set(lock, 'Transform3DOp.Scale.X', Expr('(%s*%s)' % (pop_expr(30, 10), outk(66, 6))))
rings = ring_burst(s, 'LensRing', LX, LY, 0.035, 34, n=3, gap=9, period=27, until=64)
ph, pp = phone(s, 'HP_Kristal', extra=[lock] + rings)
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, -14), (64, -4), (159, 6)])
parts += pp
parts.append(cam(s, [(0, (0.3, 0.6, 8.6)), (40, (-0.3, 1.0, 4.4)), (70, (-0.32, 1.02, 4.0)), (159, (0.1, 0.8, 7.5))],
                 [(0, (0.0, 0.4, 0)), (40, (-0.38, 1.0, 0)), (70, (-0.4, 1.02, 0)), (159, (0.0, 0.5, 0))]))
img = finish3d(s, parts, dim='(1-0.6*%s)' % sm('(time-62)/8'))

img = badge_counter(s, img, 'Badge_40MP', (0.76, py(560)), 30, 66, 'Text("40 MP")', size=1.0, ts=0.062)

# ---------- sensor card: RGGB -> RYYB ----------
GW = 672
MV = sm('(time-104)/9')                                          # card moves right + shrinks for the comparison
CX = '(0.5+0.22*%s+%s)' % (MV, shake(80, 0.02, 9))
CYc = '(%s+(%s-%s)*%s)' % (py(700), py(640), py(700), MV)
SZ = '(%s*(0.9-0.38*%s))' % (pop_expr(64, 9), MV)
c.g('Sensor_RGGB_ke_RYYB')
Lrg = s.loader('L_rggb', 'a05_rggb.png'); Lry = s.loader('L_ryyb', 'a05_ryyb.png')
WX = '(-0.05+1.1*%s)' % sm('(time-80)/8')                       # wipe front, left -> right across the card
mk = c.add('RectangleMask', 'WipeMask', {'MaskWidth': GW, 'MaskHeight': GW, 'UseFrameFormatSettings': 0, 'PixelAspect': (1, 1),
                                        'Center': Expr(P('(%s-1)' % WX, '0.5'), (0.5, 0.5)), 'Width': 2.0, 'Height': 4.0, 'SoftEdge': 0.01})
card = merge(c, 'RyybM', Lrg, Lry); c.set(card, 'EffectMask', Conn(mk, 'Mask'))
img = place(s, img, 'SensorCard', card, P(CX, CYc), SZ, blend=on(64))
c.g('Label_Sensor')
img = s.layer(img, 'LblRggb', 'a05_lbl_rggb.png', center=P(CX, py(1095)), size='(0.8*%s)' % pop_expr(66, 8), blend=on(66, 82))
img = s.layer(img, 'LblRyyb', 'a05_lbl_ryyb.png', center=P(CX, py(1095)), size='(0.8*%s)' % pop_expr(82, 8), blend=on(82, 105))
c.g('Glitch_Kilat')
fl = bg(c, 'GlitchFlash', W, H, color=(1, 1, 1))
img = merge(c, 'GlitchFlashM', img, fl); c.set(img, 'Blend', Expr('(0.35*%s*%s)' % (on(80, 86), cl('(86-time)/6'))))

# ---------- comparison + light meters ----------
c.g('Sensor_RGGB_Kiri')
img = s.layer(img, 'Rggb2', 'a05_rggb.png', center=(0.28, py(640)), size='(0.52*%s)' % pop_expr(106, 9), blend=on(106))
c.g('Label_Kiri_Kanan')
img = s.layer(img, 'Lbl2a', 'a05_lbl_rggb.png', center=(0.28, py(880)), size='(0.62*%s)' % pop_expr(110, 8), blend=on(110))
img = s.layer(img, 'Lbl2b', 'a05_lbl_ryyb.png', center=(0.72, py(880)), size='(0.62*%s)' % pop_expr(112, 8), blend=on(112))
c.g('Cahaya_Kuning')
img = s.layer(img, 'WarmGlow', 'glow_warm.png', center=(0.72, py(640)), size='(2.6+0.25*sin(time*0.5))',
              blend='(0.55*%s)' % sm('(time-133)/10'), apply='Screen')
for nm_, tex, x, F, t0 in [('Meter_RGGB', 'meter_g.png', 0.28, '(0.55*%s)' % sm('(time-114)/18'), 110),
                           ('Meter_RYYB', 'meter_y.png', 0.72, sm('(time-120)/30'), 112)]:
    c.g(nm_)
    img = s.layer(img, nm_ + 'Bg', 'meter_bg.png', center=(x, py(980)), size=0.9, blend=on(t0))
    m = clip(s, nm_, 440, 60, s.loader('L_' + nm_, tex), P('(-0.5+%s)' % F, '0.5'))
    img = place(s, img, nm_, m, (x, py(980)), 0.9, blend=on(t0))
c.g('Label_Cahaya')
img = s.layer(img, 'LblLight', 'a05_lbl_light.png', center=(0.5, py(1080)), size='(0.7*%s)' % pop_expr(118, 8), blend=on(118))

img = caps(s, img, 5, [(4, 30), (30, 69), (69, 108), (108, 159)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 5)
