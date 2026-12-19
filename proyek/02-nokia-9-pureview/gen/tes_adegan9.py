# Scene 9 (37.35-41.06 s, 111 fr): "Pas malam, fotonya malah sama kaya HP lain yang kameranya cuma satu."
from common import *
N = 111; S = Scene(N); c = S.c
parts = S.stage(wall='wall_red.png')
a = S.card('NightA', 'night_a.png', 1.0, 0.7, keys={'Translate.X': [(0, -2.5), (14, 0)], 'Rotate.Z': [(0, 12), (14, -2)]}, pos=(0, 1.95, 0.3), scale='iif(time<0,0,1)')
b = S.card('NightB', 'night_b.png', 1.0, 0.7, keys={'Translate.X': [(22, 2.5), (36, 0)], 'Rotate.Z': [(22, -12), (36, 2)]}, pos=(0, 0.45, 0.3), scale='iif(time<22,0,1)')
cam = S.camera([[(0, 0.1), (111, -0.1)], [(0, 1.2), (111, 1.2)], [(0, 7.4), (111, 7.1)]], [[(0, 0), (111, 0)], [(0, 1.2), (111, 1.2)], [(0, 0.3), (111, 0.3)]])
S.finish2(parts + [a, b, cam],
          [('i', 'C_mis', 'chip_misterius.png', (0.5, 0.87), 1.0, 8, 130),
           ('i', 'C_1k', 'chip_1kam.png', (0.5, 0.43), 1.0, 30, 130),
           ('i', 'Eq', 'equals.png', (0.5, 0.535), 0.8, 46, 130),
           ('t', 'T_malam', 'MALAM: HASILNYA SAMA AJA', (0.5, 0.09), 0.075, 60, 130, (1.0, 0.77, 0.0))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan9.comp'))
