# a02.py - adegan 2 (VO 3.62-6.01 s, global 102-191): "tapi HP ini Rp3 juta lebih murah."
#  mystery phone (Deep Violet, no marks) rises through the floor as a silhouette with violet rim light;
#  f39 green badge "Rp3 JUTA" (arrow down), f59 "lebih murah". Words: tapi 7, HP 16, ini 25, Rp3 39, juta 49, lebih 59, murah 68
from xs import *

N = 90
s = Scene(N); c = s.c
parts = stage(s)
UP = sm('time/24')
ph, pp = phone(s, 'HP_Misteri', gain='(0.22+0.2*%s)' % sm('(time-20)/40'), refl_op='(0.15*%s)' % sm('(time-22)/8'))
anim(c, ph, 'Transform3DOp.Translate.Y', '(-3.3+3.3*%s)' % UP)
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, -30), (90, 12)])
parts += pp
POS = [(0, (0, 0.1, 12.5)), (90, (0, 0.15, 11.0))]; TGT = [(0, (0, -0.35, 0)), (90, (0, -0.3, 0))]
parts.append(cam(s, POS, TGT))
img = finish3d(s, parts)
img = pop(s, img, 'Hemat_Rp3_Juta', 'Hemat', 'a02_hemat.png', (0.5, py(300)), 39, None, size=0.95, dur=10)
c.g('Hemat_Rp3_Juta'); c.set(img, 'Angle', Expr(swing(39, 5, 12, 0.4)))
img = pop(s, img, 'Lebih_Murah', 'Murah', 'a02_murah.png', (0.5, py(450)), 59, None, size=0.9)
img = caps(s, img, 2, [(7, 39), (39, 90)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 2)
