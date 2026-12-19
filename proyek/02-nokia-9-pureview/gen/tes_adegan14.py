# Scene 14 (62.10-66.93 s, 145 fr): CTA. "Kalau ponsel ini dibikin lagi sekarang pakai otak terbaru, (fr 3-77)
# kalian mau beli nggak? (fr 81-104) Jujur aja di komentar. (fr 110-140)"
from common import *
N = 145; S = Scene(N); c = S.c
parts = S.stage()
rings = [(k, 'ring.png', pop_expr(48 + 3 * k, 9)) for k in range(5)]
he, her = S.phone(name='Hero', pos=(0, 0.6, -0.3), h=2.4, tex='hero_real.png', dark=0.85, rings=rings)
c.set(he, 'Transform3DOp.Rotate.Y', Expr('(%s+3*sin(time/25))' % ease_expr([(0, 16), (145, -10)])))
cam = S.camera([[(0, 0.3), (145, -0.3)], [(0, 1.0), (145, 0.9)], [(0, 10.0), (145, 10.6)]],
               [[(0, 0), (145, 0)], [(0, 0.55), (145, 0.55)], [(0, 0), (145, 0)]])
S.finish2(parts + [her, he, cam],
          [('t', 'T_dib', 'DIBIKIN LAGI', (0.5, 0.925), 0.115, 3, 78, (1, 1, 1)),
           ('t', 'T_skr', 'SEKARANG...', (0.5, 0.86), 0.115, 12, 78, (1.0, 0.77, 0.0)),
           ('i', 'C_baru', 'chip_baru.png', (0.78, 0.8), 0.9, 45, 160),
           ('t', 'T_mau', 'MAU BELI?', (0.5, 0.895), 0.17, 81, 160, (1.0, 0.77, 0.0)),
           ('i', 'B_mau', 'btn_mau.png', (0.29, 0.175), 0.85, 86, 160),
           ('i', 'B_ngg', 'btn_nggak.png', (0.71, 0.175), 0.85, 92, 160),
           ('i', 'Bubble', 'bubble.png', (0.5, 0.065), 0.85, 110, 160)],
          flashes=[(81, 0.2, (1, 0.85, 0.3))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan14.comp'))
