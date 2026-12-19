# a10.py - adegan 10 (VO 31.90-33.58 s, global 952-1012): "zoom 5 kali tanpa pecah."
#  camera app viewfinder on the dim stage: city photo zooms 1x -> 5x into a tower (f10-30), focus square locks yellow (f30),
#  f44 chip "TANPA PECAH". Words: zoom 5, 5 10, kali 19, tanpa 34, pecah 44
from vf import *

N = 61
s = Scene(N); c = s.c
parts = stage(s)
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (61, (0, 2.2, 8.3))], [(0, (0, 2.4, 0)), (61, (0, 2.35, 0))]))
img = finish3d(s, parts, dim=0.5)
Z = 'exp(%s*%s)' % (num(math.log(5)), sm('(time-10)/20'))
c.g('Foto_Zoom')
TP = '(%s+%s*%s)' % (num(TY), num(0.5 - TY), sm('(time-10)/20'))
z1 = zl(s, 'Z1', 'a10_z1.png', 1, Z, TP, pivot_first=True)
z5 = zl(s, 'Z5', 'a10_z5.png', 5, Z, TP)
ph = merge(c, 'Z5M', z1, z5); c.set(ph, 'Blend', Expr(cl('(%s-4.0)/0.9' % Z)))
c.g('Kotak_Fokus')
fp = P('0.5', TP)
ph = s.layer(ph, 'FocusW', 'focus_w.png', center=fp, size='(0.9*%s)' % pop_expr(3, 8), blend=on(3, 30))
ph = s.layer(ph, 'FocusY', 'focus_y.png', center=fp, size='(0.9*(1+0.15*exp(-(time-30)/3)))', blend=on(30))
img = viewfinder(s, img, ph)
img = zoom_pill(s, img, Z)
img = pop(s, img, 'Tanpa_Pecah', 'Tajam', 'a10_tajam.png', (0.5, py(560)), 44, None, size=0.95)
img = caps_at(s, img, 10, [(5, 34), (34, 61)], 1640)
finish(s, img)
if __name__ == '__main__': save_scene(s, 10)
