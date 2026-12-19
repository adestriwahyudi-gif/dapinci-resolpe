# Scene 4 (13.99-18.12 s, 124 fr): "Tiga di antaranya sensor hitam-putih asli. Foto monokromnya? Tajem parah."
from common import *
N = 124; S = Scene(N); c = S.c
parts = S.stage()
rings = [(k, 'ring_red.png' if k in (0, 2, 4) else 'ring_white.png',
          pop_expr(8 + 8 * [0, 2, 1, 2, 2][k], 9) if k in (0, 2, 4) else '0.55*' + pop_expr(2, 9)) for k in range(5)]
ph, rf = S.phone(pos=(0, -0.4, -0.5), rings=rings)
c.set(ph, 'Transform3DOp.Rotate.Y', Expr(ease_expr([(0, -12), (124, -4)])))
card = S.card('Deer', 'deer_card.png', 0.9, 1.2, keys={'Translate.Y': [(58, -3.2), (80, 0.6)], 'Translate.Z': [(58, 1.6), (80, 1.3)],
              'Rotate.Z': [(58, -18), (80, 0), (93, 0), (100, -3)], 'Rotate.X': [(58, -50), (80, 0)]},
              scale='iif(time<58,0,1)*(1+0.05*%s)' % ease_expr([(93, 0), (104, 1)]))
cam = S.camera([[(0, 0.3), (55, 0.1), (80, 0.0)], [(0, 0.55), (55, 0.5), (80, 0.6)], [(0, 2.4), (55, 2.0), (80, 6.4), (124, 6.1)]],
               [[(0, 0), (124, 0)], [(0, 0.45), (55, 0.45), (80, 0.6)], [(0, -0.5), (55, -0.5), (80, 1.3)]])
S.finish2(parts + [rf, ph, card, cam],
          [('i', 'C_mono', 'chip_mono.png', (0.5, 0.2), 1.0, 22, 62),
           ('t', 'T_tajem', 'TAJEM PARAH!', (0.5, 0.1), 0.15, 93, 140, (1.0, 0.77, 0.0)),
           ('t', 'T_mono', 'FOTO MONOKROM', (0.5, 0.9), 0.09, 66, 140, (1, 1, 1))],
          flashes=[(94, 0.35, (1, 1, 1))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan4.comp'))
