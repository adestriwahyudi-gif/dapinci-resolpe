# a14.py - adegan 14 (VO 62.63-67.1 s, 134 frames): "Masuk Indonesia April 2019, kameranya hasil kerja bareng Leica."
#  l4-68    chip MASUK INDONESIA (flag), calendar card APRIL 2019 (l33)
#  l68-134  HUAWEI x Leica card, camera pushes in on the camera module (LEICA marking), lens rings
# Local frame l = global frame - 1879.  VO: Masuk l4, Indonesia l11, April l33, 2019 l40, kameranya l68, hasil l93,
# kerja l101, bareng l109, Leica l118, VO ends l126.
from rest import *

N = 134
s = Scene(N); c = s.c
parts = stage(s, wall='wall_bright.png', beam=1.0)
LX, LY = LENS_MAIN
c.g('Cincin_Kamera_Leica')
rings = ring_burst(s, 'LensRing', LX, LY, 0.035, 76, n=3, gap=9, period=27)
ph, pp = phone(s, 'HP_Reveal', tex='phone_back_reveal.png', pos=(0.55, 0, 0), extra=rings)
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, -20), (134, -6)])
parts += pp
parts.append(cam(s, [(0, (0.4, 0.8, 8.6)), (64, (0.3, 0.75, 8.0)), (134, (0.2, 1.0, 4.6))],
                 [(0, (0.25, 0.5, 0)), (64, (0.25, 0.5, 0)), (134, (0.2, 1.0, 0))]))
img = finish3d(s, parts)

img = pop(s, img, 'Chip_Masuk_Indonesia', 'ChipIndo', 'a14_chip_indo.png', (0.5, py(300)), 4, 68, size=0.85)
img = pop(s, img, 'Kalender_April_2019', 'Cal', 'a14_cal_april.png', (0.3, py(780)), 33, 68, size=0.55, dur=9)
img = pop(s, img, 'Kartu_Huawei_x_Leica', 'Collab', 'a14_collab.png', (0.5, py(330)), 70, None, size=0.85, dur=10)

img = caps(s, img, 14, [(3, 33), (33, 68), (68, 134)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 14)
