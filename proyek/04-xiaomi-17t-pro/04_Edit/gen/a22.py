# a22.py - adegan 22 (VO 83.16-87.05 s, global 2490-2613): "lensanya dikerjakan bareng Leica, merek kamera legendaris dari Jerman."
#  bright stage, real phone; card "Xiaomi x LEICA" (f5-82); camera flies to the camera island (f40-90), rings around LEICA (f46);
#  chips "LEGENDARIS" (f87) and "JERMAN" with flag (f113). Words: lensanya 5, dikerjakan 18, bareng 37, Leica 46, merek 64,
#  kamera 75, legendaris 87, dari 104, Jerman 113
from xs import *

N = 124
s = Scene(N); c = s.c
parts = stage(s, wall='wall_bright.png', beam=0.9)
ix, iy = ISLAND
c.g('Cincin_LEICA')
rings = ring_burst(s, 'LeicaRing', ix, iy, 0.03, 46, n=3, gap=7, period=26, scale=(0.3, 1.2), tex='ring_w.png', size=0.7)
ph, pp = phone(s, 'HP_Xiaomi_17T_Pro', tex='phone_back_violet.png', extra=rings)
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, -10), (40, 0)])
parts += pp
POS = [(0, (0, 0.2, 12.0)), (40, (0, 0.2, 11.5)), (90, (ix, iy, 4.3)), (124, (ix + 0.03, iy, 4.0))]
TGT = [(0, (0, -0.4, 0)), (40, (0, -0.35, 0)), (90, (ix, iy, 0)), (124, (ix + 0.03, iy, 0))]
parts.append(cam(s, POS, TGT))
img = finish3d(s, parts)
img = pop(s, img, 'Kartu_Xiaomi_x_Leica', 'Collab', 'a22_collab.png', (0.5, py(330)), 5, 82, size=0.88, dur=10)
c.g('Kartu_Xiaomi_x_Leica')
img = s.layer(img, 'CollabGlow', 'glow_white.png', center=(0.66, py(330)), size=2.0, blend='(0.4*%s*exp(-(time-46)/7))' % on(46), apply='Screen')
img = pop(s, img, 'Chip_Legendaris', 'Legend', 'a22_legend.png', (0.5, py(1150)), 87, None, size=0.9)
img = pop(s, img, 'Chip_Jerman', 'Jerman', 'a22_jerman.png', (0.5, py(1300)), 113, None, size=0.85)
img = caps(s, img, 22, [(5, 64), (64, 104), (104, 124)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 22)
