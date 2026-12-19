# Scene 8 (33.48-37.35 s, 116 fr): "Kameranya lima, tapi zoom optik nggak ada, lensa ultrawide juga nggak ada."
from common import *
N = 116; S = Scene(N); c = S.c
parts = S.stage(wall='wall_red.png')
rings = [(k, 'ring_white.png', pop_expr(4 + 4 * k, 9)) for k in range(5)]
ph, rf = S.phone(pos=(0, -0.4, -0.5), rings=rings)
c.set(ph, 'Transform3DOp.Rotate.Y', Expr(ease_expr([(0, 10), (116, 2)])))
cam = S.camera([[(0, -0.25), (116, 0.0)], [(0, 0.6), (116, 0.5)], [(0, 2.3), (116, 3.6)]], [[(0, 0), (116, 0)], [(0, 0.5), (116, 0.42)], [(0, -0.5), (116, -0.5)]])
S.finish2(parts + [rf, ph, cam],
          [('t', 'T_5', '5 KAMERA...', (0.5, 0.9), 0.1, 2, 92, (1, 1, 1)),
           ('i', 'C_zoom', 'chip_zoom.png', (0.42, 0.31), 1.0, 34, 140),
           ('i', 'X1', 'x_red.png', (0.76, 0.31), 0.75, 48, 140),
           ('i', 'C_uw', 'chip_uw.png', (0.40, 0.2), 1.0, 74, 140),
           ('i', 'X2', 'x_red.png', (0.82, 0.2), 0.75, 86, 140),
           ('t', 'T_sudut', 'SUDUT PANDANG SAMA SEMUA', (0.5, 0.9), 0.07, 94, 140, (1.0, 0.77, 0.0))],
          flashes=[(49, 0.25, (1, 0.2, 0.2)), (87, 0.25, (1, 0.2, 0.2))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan8.comp'))
