# Scene 7 (28.15-33.48 s, 160 fr): "Tapi... sekali jepret, nunggu prosesnya bisa 10 detik. Objek gerak? foto ulang."
from common import *
N = 160; S = Scene(N); c = S.c
parts = S.stage(wall='wall_red.png')
ring = S.card('Ring', 'ring_count.png', 1.15, 1.15, pos=(0, 1.2, 0), scale='%s*(1-%s)' % (pop_expr(25, 10), ease_expr([(102, 0), (110, 1)])))
c.set('RingXf', 'Transform3DOp.Rotate.Z', Expr('-(time-25)*5.4'))
dog = S.card('Dog', 'dog_ghost.png', 1.04, 0.78, keys={'Translate.X': [(100, 2.2), (116, 0.0)], 'Translate.Y': [(0, 1.15)], 'Translate.Z': [(104, 0.4)],
             'Rotate.Z': [(100, 20), (116, -3)], 'Rotate.Y': [(100, -40), (116, 0)]}, scale='iif(time<100,0,1)')
cam = S.camera([[(0, 0.15), (160, -0.15)], [(0, 1.3), (160, 1.2)], [(0, 6.6), (100, 6.2), (160, 6.4)]], [[(0, 0), (160, 0)], [(0, 1.2), (160, 1.2)], [(0, 0), (160, 0)]])
count = iif_tree([(int(28 + 7.4 * k), '"%d dtk"' % (k + 1)) for k in range(10)], default='"1 dtk"')
S.finish2(parts + [ring, dog, cam],
          [('t', 'T_tapi', 'TAPI...', (0.5, 0.52), 0.22, 3, 24, (1, 1, 1)),
           ('t', 'T_count', '1 dtk', (0.5, 0.5), 0.11, 27, 104, (1, 1, 1)),
           ('t', 'T_proses', 'NUNGGU PROSES...', (0.5, 0.8), 0.075, 32, 104, (1, 1, 1)),
           ('t', 'T_gerak', 'OBJEK GERAK?', (0.5, 0.8), 0.1, 116, 175, (1, 1, 1)),
           ('i', 'Stamp', 'stamp_ulang.png', (0.5, 0.24), 1.0, 140, 175)],
          flashes=[(4, 0.45, (1, 0.3, 0.3)), (141, 0.35, (1, 0.2, 0.2))])
c.set('T_count', 'StyledText', Expr(count))
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan7.comp'))
