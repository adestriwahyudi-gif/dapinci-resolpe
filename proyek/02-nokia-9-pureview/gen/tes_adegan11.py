# Scene 11 (46.17-48.29 s, 64 fr): "Harganya sekitar Rp10 jutaan."
from common import *
N = 64; S = Scene(N); c = S.c
parts = S.stage()
notes = []
for k in range(7):
    t0 = 3 + 4 * k; yk = -1.42 + 0.075 * k
    notes.append(S.card('Note%d' % k, 'banknote.png', 0.72, 0.315, keys={'Translate.Y': [(t0, 2.5), (t0 + 9, yk)], 'Rotate.Z': [(t0, 25 * (-1) ** k), (t0 + 9, 4 * (-1) ** k)],
                        'Rotate.X': [(t0, -10), (t0 + 9, -78)]}, pos=(0.04 * (-1) ** k, 0, 0.3), scale='iif(time<%d,0,1)' % t0))
cam = S.camera([[(0, 0.2), (64, -0.1)], [(0, 0.6), (64, 0.5)], [(0, 5.2), (64, 4.8)]], [[(0, 0), (64, 0)], [(0, -0.7), (64, -0.75)], [(0, 0.3), (64, 0.3)]])
S.finish2(parts + notes + [cam],
          [('t', 'T_rp', '± Rp10 JUTA', (0.5, 0.78), 0.15, 6, 80, (0.45, 0.95, 0.6)),
           ('t', 'T_rilis', '(harga rilis 2019)', (0.5, 0.71), 0.08, 12, 80, (1, 1, 1))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan11.comp'))
