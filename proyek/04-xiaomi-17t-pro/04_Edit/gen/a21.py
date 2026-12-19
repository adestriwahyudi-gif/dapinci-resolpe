# a21.py - adegan 21 (VO 80.24-82.94 s, global 2402-2489): "Diluncurkan di Jakarta 2 Juni 2026,"
#  Monas photo (CC0, Ayu Saraswati31) with a slow push; f23 a red location pin drops on the Monas flame, chip "JAKARTA" (f25),
#  f34 desk calendar "2 JUNI 2026". Words: Diluncurkan 5, di 20, Jakarta 23, 2 34, Juni 43, 2026 50
from xs import *

N = 88
s = Scene(N); c = s.c
c.g('Foto_Monas')
img = bg(c, 'Black', W, H)
img = s.layer(img, 'Monas', 'a21_monas.png', size='(1.0+0.05*%s)' % cl('time/88'))
img = merge(c, 'VigM', img, vignette(c, strength=0.45, inner=0.5))
c.g('Pin_Lokasi')
x_ = cl('(time-23)/7')
PY = '(844-340*(1-%s*%s)-22*%s*exp(-(time-30)/3)*abs(sin((time-30)*0.7)))' % (x_, x_, on(30))
img = ring2d(s, img, 'Pin_Gelombang', (0.493, py(992)), 30, period=26, n=2, size=0.8, tex='ring_w.png')
img = s.layer(img, 'Pin', 'a21_pin.png', center=P('0.493', '(1-%s/1920)' % PY), size=0.7, blend='(%s*%s)' % (on(23), cl('(time-23)/2')))
img = pop(s, img, 'Chip_Jakarta', 'Jkt', 'a21_jkt.png', (0.5, py(560)), 25, None, size=0.9)
img = pop(s, img, 'Kalender_2_Juni_2026', 'Cal', 'a21_cal.png', (0.74, py(310)), 34, None, size=0.4, dur=10)
img = caps(s, img, 21, [(5, 34), (34, 88)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 21)
