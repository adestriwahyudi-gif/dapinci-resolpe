# Scene 2 (5.2-9.8 s): "Jadi gini, tahun 2019 ada HP yang nekat buat lima kamera di belakang."
# 3D calendar flips 2018 -> 2019, the (logo-free) phone pair flies in spinning, a big 3D "5" pops behind.
from common import *
S = Scene(150); c = S.c
parts = S.stage()
c18 = S.loader('L_cal18', 'cal_2018.png'); c19 = S.loader('L_cal19', 'cal_2019.png'); Ld = S.loader('L_duo', 'duo_phones.png')
cal_b = plane(c, 'Cal2019', 1.6, 1.8, pos=(0, -0.9, 0)); c.set(cal_b, 'MaterialInput', Conn(c19))
cal_a = plane(c, 'Cal2018', 1.6, 1.8, pos=(0, -0.9, 0)); c.set(cal_a, 'MaterialInput', Conn(c18))
flip = xform3d(c, 'CalFlip', cal_a, pos=(0, 0, 0.03))
c.set(flip, 'Transform3DOp.Rotate.X', Expr(ease_expr([(10, 0), (26, 170)])))
c.set(flip, 'Transform3DOp.Scale.X', Expr('iif(time<27,1,0)'))
cal = xform3d(c, 'CalXf', merge3d(c, 'CalGrp', [cal_b, flip]), pos=(0, 3.25, -0.5))
c.set(cal, 'Transform3DOp.Scale.X', Expr('%s*(1-0.35*%s)' % (pop_expr(0, 10), ease_expr([(60, 0), (90, 1)]))))
c.set(cal, 'Transform3DOp.Translate.Y', Expr(ease_expr([(60, 3.25), (90, 3.55)])))
DH = 2.7; DW = DH * 934 / 1333
duo = plane(c, 'Duo', DW, DH, img=Ld)
duo_x = xform3d(c, 'DuoXf', duo)
for k, keys in [('Translate.X', [(36, -6.0), (78, 0.35)]), ('Translate.Y', [(36, -0.6), (78, 0.1)]), ('Translate.Z', [(36, 3.0), (78, 0.4)]),
                ('Rotate.Y', [(36, 160), (78, -12), (140, 8)])]:
    c.set(duo_x, 'Transform3DOp.' + k, Expr(ease_expr(keys)))
refl = xform3d(c, 'DuoRefl', plane(c, 'DuoReflP', DW, DH, img=Ld, opacity=0.14), scale=(1, -1, 1))
for k, e in [('Translate.X', 'DuoXf.Transform3DOp.Translate.X'), ('Translate.Z', 'DuoXf.Transform3DOp.Translate.Z'), ('Rotate.Y', 'DuoXf.Transform3DOp.Rotate.Y')]:
    c.set(refl, 'Transform3DOp.' + k, Expr(e))
c.set(refl, 'Transform3DOp.Translate.Y', Expr('-3.0-DuoXf.Transform3DOp.Translate.Y'))
fives = []
for nm, col, z in [('FiveBack', (0.35, 0.02, 0.05), -2.75), ('Five', (1.0, 0.13, 0.15), -2.6)]:
    i = {'StyledText': '5', 'Font': 'Poppins', 'Style': 'Black', 'Size': 2.0, 'Red1': col[0], 'Green1': col[1], 'Blue1': col[2]}
    tr3(i, (-1.05 + (0.07 if nm == 'FiveBack' else 0), 0.3, z + 1.6), (0, 12, 0), Expr(pop_expr(80, 12)))
    fives.append(c.add('Text3D', nm, i))
cam = S.camera([[(0, -1.0), (150, 0.4)], [(0, 2.6), (60, 2.4), (150, 1.4)], [(0, 9.0), (70, 12.0), (150, 14.5)]],
               [[(0, 0), (60, 0), (150, -0.3)], [(0, 2.8), (60, 2.8), (100, 1.0), (150, 1.0)], [(0, 0), (140, 0)]])
S.finish(parts + fives + [cal, refl, duo_x, cam],
         [('T_nekat', 'NEKAT!', (0.5, 0.71), 0.14, 84, 151, (1.0, 0.77, 0.0)),
          ('T_5k', '5 KAMERA BELAKANG', (0.5, 0.12), 0.10, 92, 151, (1, 1, 1))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan2.comp'), 'tools')
