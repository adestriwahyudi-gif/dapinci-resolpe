# a16.py - adegan 16 (VO 72.7-77.67 s, 149 frames): "Kalau nemu unit mulus di harga segitu, kalian berani ambil buat
# ponsel kedua? Tulis di komentar!"
#  l4-68    bright stage again, the phone turns slowly; chip Rp3 jutaan (l36 "di harga segitu")
#  l68-120  answer buttons BERANI (l68) / NGGAK (l78)
#  l122-149 comment bubble "Tulis di komentar!"
# Local frame l = global frame - 2181.  VO: Kalau l4, nemu l12, unit l19, mulus l26, di l33, harga l36, segitu l43,
# kalian l54, berani l68, ambil l78, buat l85, ponsel l94, kedua l100, Tulis l122, di l129, komentar l132, VO ends l146.
from rest import *

N = 149
s = Scene(N); c = s.c
parts = stage(s, wall='wall_bright.png', beam=1.0)
ph, pp = phone(s, 'HP_Reveal', tex='phone_back_reveal.png')
anim(c, ph, 'Transform3DOp.Rotate.Y', '(-22+44*%s)' % sm('time/149'))
parts += pp
parts.append(cam(s, [(0, (0, 0.9, 8.0)), (149, (-0.2, 0.8, 7.0))], [(0, (0, 0.6, 0)), (149, (0, 0.55, 0))]))
img = finish3d(s, parts, dim='(1-0.25*%s)' % sm('(time-64)/8'))

img = pop(s, img, 'Chip_Harga_3_Juta', 'ChipPrice', 'a16_chip_price.png', (0.5, py(300)), 36, None, size=0.9)
img = pop(s, img, 'Tombol_BERANI', 'BtnYes', 'a16_btn_yes.png', P('0.29', '(%s+0.006*sin((time-68)*0.35))' % py(1170)), 68, 121, size=0.85)
img = pop(s, img, 'Tombol_NGGAK', 'BtnNo', 'a16_btn_no.png', P('0.71', '(%s+0.006*sin((time-78)*0.35))' % py(1170)), 78, 121, size=0.85)
img = pop(s, img, 'Bubble_Komentar', 'Bubble', 'a16_bubble.png', P('0.5', '(%s+0.005*sin((time-122)*0.3))' % py(1170)), 122, None, size=0.95, dur=9)

img = caps(s, img, 16, [(4, 36), (36, 53), (53, 85), (85, 122), (122, 149)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 16)
