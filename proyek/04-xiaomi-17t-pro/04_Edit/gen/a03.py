# a03.py - adegan 3 (VO 6.62-9.11 s, global 192-277): "Ada HP yang chipnya Dimensity 9500,"
#  mystery phone lit on the indigo stage, slow turn; f30 the chip rises out of the phone body, rings + rays; f53 "Fabrikasi 3 nm"
#  Words: Ada 7, HP 14, yang 25, chipnya 30, Dimensity 38, 9500 53
from xs import *

N = 86
s = Scene(N); c = s.c
parts = stage(s)
ph, pp = phone(s, 'HP_Misteri', gain='(0.75+0.2*%s)' % sm('time/20'))
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, 16), (86, -8)])
parts += pp
POS = [(0, (0.4, 0.3, 12.0)), (86, (0, 0.2, 11.2))]; TGT = [(0, (0, -0.4, 0)), (86, (0, -0.35, 0))]
parts.append(cam(s, POS, TGT))
img = finish3d(s, parts, dim='(1-0.35*%s)' % sm('(time-30)/12'))
PC = proj((0, 0.2, 11.6), (0, -0.37, 0), (0, 0, 0))
RISE = sm('(time-30)/16')
CP = P('(%s+(0.5-%s)*%s)' % (num(PC[0]), num(PC[0]), RISE), '(%s+(%s-%s)*%s)' % (num(PC[1]), num(py(420)), num(PC[1]), RISE))
c.g('Sinar_Chip')
img = s.layer(img, 'Rays', 'rays_violet.png', center=CP, size='(1.4*%s)' % RISE, blend='(0.8*%s)' % RISE, apply='Screen')
c.set(img, 'Angle', Expr('(time*0.4)'))
img = ring2d(s, img, 'Cincin_Chip', P('0.5', num(py(420))), 46, period=24, size=1.2)
c.g('Chip_Dimensity_9500')
img = s.layer(img, 'Chip', 'chip_d9500.png', center=CP, size='(0.2+0.7*%s+0.06*%s)' % (RISE, pop_expr(53, 8)), blend=on(30))
img = pop(s, img, 'Chip_3nm', 'Nm', 'a03_3nm.png', (0.5, py(720)), 53, None, size=0.9)
img = caps(s, img, 3, [(7, 38), (38, 86)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 3)
