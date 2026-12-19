# Scene 13 (58.00-62.10 s, 123 fr): "Konsepnya visioner, sayangnya eksekusinya masih setengah matang."
# VO: "Konsepnya visioner" fr 4-35, "sayangnya ... setengah matang" fr 40-122
from common import *
N = 123; S = Scene(N); c = S.c
parts = S.stage()
he, her = S.phone(name='Hero', pos=(0, 0.9, -0.3), h=2.4, tex='hero_real.png', dark=0.85)
c.set(he, 'Transform3DOp.Rotate.Y', Expr('(%s+3*sin(time/25))' % ease_expr([(0, -14), (123, 10)])))
cam = S.camera([[(0, -0.3), (123, 0.3)], [(0, 0.9), (123, 0.8)], [(0, 10.6), (123, 9.9)]],
               [[(0, 0), (123, 0)], [(0, 0.45), (123, 0.4)], [(0, 0), (123, 0)]])
g = S.hbar('BarG', 'bar_green.png', ease_expr([(10, 0.002), (32, 1)]))
o = S.hbar('BarO', 'bar_orange.png', ease_expr([(48, 0.002), (70, 0.72), (86, 0.5)]))
S.finish2(parts + [her, he, cam],
          [('t', 'T_vis', 'VISIONER', (0.5, 0.915), 0.14, 4, 140, (0.45, 0.95, 0.6)),
           ('t', 'T_kon', 'KONSEP', (0.5, 0.318), 0.085, 6, 140, (1, 1, 1)),
           ('i', 'BgG', 'bar_bg.png', (0.5, 0.268), 1.0, 6, 140),
           ('i', 'BarGl', g, (0.5, 0.268), 1.0, 6, 140),
           ('t', 'T_100', '100%', (0.5, 0.268), 0.06, 30, 140, (0.08, 0.2, 0.1)),
           ('t', 'T_eks', 'EKSEKUSI', (0.5, 0.203), 0.085, 42, 140, (1, 1, 1)),
           ('i', 'BgO', 'bar_bg.png', (0.5, 0.153), 1.0, 42, 140),
           ('i', 'BarOl', o, (0.5, 0.153), 1.0, 42, 140),
           ('t', 'T_50', '50%', (0.315, 0.153), 0.06, 84, 140, (0.25, 0.12, 0.0)),
           ('t', 'T_mat', 'SETENGAH MATANG', (0.5, 0.065), 0.1, 88, 140, (1.0, 0.67, 0.16))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan13.comp'))
