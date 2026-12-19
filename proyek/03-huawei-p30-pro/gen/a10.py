# a10.py - adegan 10 (VO 44.0-48.3 s, 129 frames): "Lubang headset nggak ada, dan memori tambahannya pakai kartu khusus."
#  l4-43    headphone-jack icon pops; red cross slams over it on "nggak ada" (l24, buzzer)
#  l43-129  memory cards: a normal microSD (l48) and Huawei's own NM Card (l88 "pakai"), shown at real relative size
# Local frame l = global frame - 1320.  VO: Lubang l4, headset l13, nggak l22, ada l26, dan l43, memori l48, tambahannya l67,
# pakai l88, kartu l99, khusus l110, VO ends l120.
from rest import *

N = 129
s = Scene(N); c = s.c
parts = stage(s, wall='wall_red.png', beam=0.45)
ph, pp = phone(s, 'HP_Kristal', pos=(0, 0, -1.2))
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, 25), (129, 5)])
parts += pp
parts.append(cam(s, [(0, (0, 1.2, 9.5)), (129, (0.3, 1.0, 8.6))], [(0, (0, 0.8, 0)), (129, (0.1, 0.8, 0))]))
img = finish3d(s, parts, dim='0.45')

JX = '(0.5+%s)' % shake(24, 0.02, 9)
img = pop(s, img, 'Ikon_Jack_Headset', 'Jack', 'a10_jack.png', P(JX, py(700)), 4, 45, size=1.4, dur=9)
img = pop(s, img, 'Silang_Merah', 'Cross', 'a10_cross.png', P(JX, py(700)), 24, 45, size=1.5, dur=6)
img = pop(s, img, 'Kartu_microSD', 'SD', 'a10_microsd.png', (0.33, py(760)), 48, None, size=0.85, dur=9)
img = pop(s, img, 'Label_microSD', 'LblSD', 'a10_lbl_sd.png', (0.33, py(1130)), 52, None, size=0.75)
img = pop(s, img, 'Kartu_NM', 'NM', 'a10_nm.png', (0.7, py(790)), 88, None, size=0.85, dur=9)
img = pop(s, img, 'Label_NM_Card', 'LblNM', 'a10_lbl_nm.png', (0.7, py(1130)), 92, None, size=0.75)

img = caps(s, img, 10, [(4, 43), (43, 88), (88, 129)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 10)
