# Scene 12 (48.29-58.00 s, 291 fr): reveal. "Kenalin, Nokia 9 PureView. Dirilis HMD Global awal 2019, ini HP pertama yang berani
# pakai lima kamera belakang, hasil kolaborasi sama Light dan ZEISS."
from common import *
N = 291; S = Scene(N); c = S.c
parts = S.stage()
an, anr = S.phone(name='Anon', pos=(0, 0.25, 0), refl=True)
c.set(an, 'Transform3DOp.Scale.X', Expr('iif(time<20,1,0)')); c.set(anr, 'Transform3DOp.Scale.X', Expr('iif(time<20,1,0)'))
rings = [(k, 'ring.png', pop_expr(150 + 5 * k, 9)) for k in range(5)]
he, her = S.phone(name='Hero', pos=(0, 0.25, 0), tex='hero_real.png', dark=0.85, rings=rings)
c.set(he, 'Transform3DOp.Scale.X', Expr('iif(time<20,0,1)')); c.set(her, 'Transform3DOp.Scale.X', Expr('iif(time<20,0,1)'))
roty = '(%s+4*sin(time/30))' % ease_expr([(0, -28), (45, -6), (291, 6)])
c.set(an, 'Transform3DOp.Rotate.Y', Expr(roty)); c.set(he, 'Transform3DOp.Rotate.Y', Expr(roty))
cam = S.camera([[(0, 0.4), (291, -0.4)], [(0, 0.9), (45, 0.7), (291, 0.6)], [(0, 10.5), (45, 13.8), (291, 13.4)]],
               [[(0, 0), (291, 0)], [(0, 0.6), (45, 0.35), (291, 0.35)], [(0, 0), (291, 0)]])
S.finish2(parts + [anr, her, an, he, cam],
          [('t', 'T_ken', 'KENALIN...', (0.5, 0.86), 0.11, 2, 21, (1, 1, 1)),
           ('i', 'Nokia', 'nokia_white.png', (0.5, 0.875), 0.85, 22, 310),
           ('t', 'T_pv', '9 PureView', (0.5, 0.8), 0.1, 30, 310, (1, 1, 1)),
           ('i', 'Hmd', 'hmd_logo.png', (0.5, 0.18), 0.9, 70, 140),
           ('t', 'T_2019', 'RILIS AWAL 2019', (0.5, 0.085), 0.07, 86, 140, (1.0, 0.77, 0.0)),
           ('i', 'C_pertama', 'chip_pertama.png', (0.5, 0.15), 1.0, 145, 228),
           ('i', 'Light', 'light_card.png', (0.27, 0.16), 0.85, 232, 310),
           ('t', 'T_x', '×', (0.5, 0.16), 0.11, 238, 310, (1, 1, 1)),
           ('i', 'Zeiss', 'zeiss_logo.png', (0.73, 0.16), 0.8, 244, 310),
           ('t', 'T_light', 'Light', (0.27, 0.07), 0.065, 234, 310, (1, 1, 1))],
          flashes=[(20, 0.9, (1, 1, 1))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan12.comp'))
