# a09.py - adegan 9 (VO 28.78-31.56 s, global 858-951): "Kamera zoom-nya 50 MP pakai lensa periskop,"
#  camera flies to the telephoto lens (lower left of the island), rings pulse from it (f27), chip "50 MP" (f27),
#  f60 periscope cut-away card (prism + lens group + sensor). Words: Kamera 5, zoom-nya 18, 50 27, MP 44, pakai 53, lensa 65, periskop 76
from xs import *

N = 94
s = Scene(N); c = s.c
parts = stage(s)
lx, ly = LENS_TELE
c.g('Cincin_Lensa_Tele')
rings = ring_burst(s, 'TeleRing', lx, ly, 0.03, 27, n=3, gap=7, period=24, scale=(0.25, 0.9), tex='ring_y.png', size=0.5)
ph, pp = phone(s, 'HP_Misteri', gain=0.95, extra=rings)
parts += pp
POS = [(0, (0, 0.2, 12.0)), (40, (lx, ly, 3.3)), (94, (lx + 0.05, ly + 0.02, 3.0))]
TGT = [(0, (0, -0.4, 0)), (40, (lx, ly, 0)), (94, (lx + 0.05, ly + 0.02, 0))]
parts.append(cam(s, POS, TGT))
img = finish3d(s, parts)
img = pop(s, img, 'Chip_50MP', 'Mp', 'pill_50mp.png', (0.5, py(1210)), 27, None, size=0.95)
img = pop(s, img, 'Kartu_Periskop', 'Peri', 'a09_peri.png', (0.5, py(400)), 60, None, size=0.95, dur=10)
img = caps(s, img, 9, [(5, 53), (53, 94)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 9)
