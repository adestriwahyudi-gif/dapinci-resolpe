# Scene 6 (22.73-28.15 s, 163 fr): "Layarnya 6 inci QHD+ OLED, tahan air IP67, bisa wireless charging juga."
from common import *
N = 163; S = Scene(N); c = S.c
parts = S.stage()
sp = S.card('Splash', 'splash.png', 11.2, 7.7, pos=(0, 1.5, -3.2), scale=ease_expr([(0, 1.0), (163, 1.06)]))
DH = 2.7; DW = DH * 934 / 1333
Ld = S.loader('L_duo', 'duo_phones.png')
duo = xform3d(c, 'DuoXf', plane(c, 'Duo', DW, DH, img=Ld))
c.set(duo, 'Transform3DOp.Rotate.Y', Expr(ease_expr([(0, -18), (163, 12)])))
c.set(duo, 'Transform3DOp.Translate.Y', Expr('0.05*sin(time/14)'))
refl = xform3d(c, 'DuoRefl', plane(c, 'DuoReflP', DW, DH, img=Ld, opacity=0.14), scale=(1, -1, 1))
c.set(refl, 'Transform3DOp.Rotate.Y', Expr('DuoXf.Transform3DOp.Rotate.Y'))
c.set(refl, 'Transform3DOp.Translate.Y', Expr('-3.0-DuoXf.Transform3DOp.Translate.Y'))
cam = S.camera([[(0, 0.9), (163, -0.7)], [(0, 0.7), (163, 0.6)], [(0, 15.5), (163, 14.5)]], [[(0, 0), (163, 0)], [(0, 0.55), (163, 0.55)], [(0, 0), (163, 0)]])
S.finish2(parts + [sp, refl, duo, cam],
          [('i', 'C_oled', 'chip_oled.png', (0.5, 0.88), 1.0, 6, 175),
           ('i', 'C_ip67', 'chip_ip67.png', (0.5, 0.79), 1.0, 72, 175),
           ('i', 'Arcs', 'arcs.png', (0.5, 0.635), 0.75, 121, 175),
           ('i', 'C_wc', 'chip_wc.png', (0.5, 0.70), 1.0, 121, 175)])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan6.comp'))
