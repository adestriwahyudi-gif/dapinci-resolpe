# Scene 10 (41.06-46.17 s, 153 fr): "Belum lagi sidik jari di layarnya yang suka ngambek, prosesor snapdragon 845 keluaran lama."
from common import *
N = 153; S = Scene(N); c = S.c
parts = S.stage(wall='wall_red.png')
Lp = S.loader('L_pf', 'phone_front.png'); Lfp = S.loader('L_fp', 'fingerprint_red.png')
pf = plane(c, 'PF', 1.5, 3.0, img=Lp)
fp = plane(c, 'FP', 0.62, 0.62, pos=(0, -0.55, 0.02), img=Lfp, scale=Expr(pop_expr(6, 9)))
ph = xform3d(c, 'PhoneXf', merge3d(c, 'PhoneGrp', [pf, fp]), pos=(0, 0.2, 0))
c.set(ph, 'Transform3DOp.Rotate.Z', Expr('4*sin(time*1.7)*%s' % window_expr(14, 66, 4)))
c.set(ph, 'Transform3DOp.Translate.Y', Expr(ease_expr([(70, 0.2), (88, 5.5)])))
c.set(ph, 'Transform3DOp.Rotate.Y', Expr(ease_expr([(0, -10), (70, 8)])))
chip = S.card('Chip', 'chip_top.png', 1.1, 1.1, pos=(0, -0.35, 0.4), keys={'Rotate.X': [(78, -10), (96, -52)], 'Rotate.Y': [(78, 0), (153, 18)],
              'Translate.Y': [(78, -2.2), (96, -0.35)]}, scale='iif(time<78,0,1)')
cam = S.camera([[(0, 0.2), (153, -0.2)], [(0, 0.5), (70, 0.4), (96, 1.3), (153, 1.4)], [(0, 8.8), (70, 8.4), (96, 7.4), (153, 7.0)]],
               [[(0, 0), (153, 0)], [(0, 0.3), (70, 0.3), (96, -0.1), (153, -0.1)], [(0, 0), (153, 0.3)]])
S.finish2(parts + [ph, chip, cam],
          [('t', 'T_sidik', 'SIDIK JARI NGAMBEK', (0.5, 0.9), 0.085, 3, 70, (1, 1, 1)),
           ('i', 'C_coba1', 'chip_coba.png', (0.5, 0.63), 1.0, 18, 30),
           ('i', 'C_coba2', 'chip_coba.png', (0.5, 0.63), 1.0, 38, 50),
           ('i', 'C_coba3', 'chip_coba.png', (0.5, 0.63), 1.0, 56, 70),
           ('t', 'T_lama', 'PROSESOR LAMA', (0.5, 0.88), 0.11, 76, 170, (1, 1, 1)),
           ('i', 'C_855', 'chip_855.png', (0.5, 0.13), 1.0, 104, 170)],
          flashes=[(81, 0.3, (1, 1, 1))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan10.comp'))
