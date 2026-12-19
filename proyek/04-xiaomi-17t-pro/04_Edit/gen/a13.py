# a13.py - adegan 13 (VO "Tapi" 45.10-45.34 s, global 1344-1367): black pause card, "TAPI..." slams in at f9 with a red glow + shake
from xs import *

N = 24
s = Scene(N); c = s.c
c.g('Kartu_Hitam')
img = bg(c, 'Black', W, H)
img = s.layer(img, 'RedGlow', 'glow_red.png', center=(0.5, py(930)), size='(3.6+0.3*%s)' % sm('(time-9)/12'), blend='(0.55*%s)' % sm('(time-7)/5'), apply='Screen')
c.g('Teks_TAPI')
SL = sm('(time-9)/4')
img = s.layer(img, 'Tapi', 'a13_tapi.png', center=P('(0.5+%s)' % shake(13, 0.014, 9), '(%s+%s)' % (num(py(930)), shake(13, 0.006, 9))),
              size='(0.95*(1+1.4*(1-%s)))' % SL, blend='(%s*%s)' % (on(9), cl('(time-9)/2')))
img = flash(s, img, 13, peak=0.35, d=5, grp='Kilat_Merah', color=(1, 0.15, 0.15))
img = merge(c, 'VigM', img, vignette(c, strength=0.6, inner=0.4))
finish(s, img)
if __name__ == '__main__': save_scene(s, 13)
