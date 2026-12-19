# a18.py - adegan 18 (VO 69.07-74.95 s, global 2067-2254): "dan Rp12.999.000 untuk 512 GB."
#  the 256 GB tag moves up-left (f3-20), a second tag swings in (f22) and rolls Rp11.999.000 -> Rp12.999.000 (f28-52),
#  f133 chip "512 GB"; lights go out f168-186 (riser into the reveal). Words: dan 5, Rp12.999.000 28, untuk 123, 512 133, GB 172
from price import *

N = 188
s = Scene(N); c = s.c
parts = stage(s, wall='wall_navy.png', beam=0.6)
ph, pp = phone(s, 'HP_Misteri', gain=0.4, pos=(0, 0, -1.5))
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, 10), (188, 25)])
parts += pp
parts.append(cam(s, [(0, (0, 0.2, 10.8)), (188, (0, 0.15, 10.0))], [(0, (0, -0.2, 0)), (188, (0, -0.2, 0))]))
img = finish3d(s, parts)
MV = sm('(time-3)/17')
c.g('Tag_Harga_256')
t1 = tag(s, 'Tag256', 'a17_tag.png', '11999000')
img = place(s, img, 'Tag256', t1, P('(0.5-0.2*%s)' % MV, '(%s+(%s-%s)*%s)' % (num(py(760)), num(py(330)), num(py(760)), MV)), '(0.95-0.43*%s)' % MV)
img = pop(s, img, 'Chip_256GB_Kecil', 'Gb256', 'a17_256.png', (0.3, py(470)), 12, None, size=0.55)
c.g('Tag_Harga_512')
V = '(11999000+1000000*%s)' % sm('(time-28)/24')
tg = tag(s, 'Tag512', 'a18_tag.png', V)
tx = xform(c, 'TagSwing', tg); c.set(tx, 'Angle', Expr(swing(22, 10, 22, 0.22))); c.set(tx, 'Pivot', (0.06, 0.95))
img = place(s, img, 'Tag512', tx, (0.52, py(860)), '(0.95*%s)' % pop_expr(22, 10), blend=on(22))
img = s.layer(img, 'Kilau', 'glow_white.png', center=(0.62, py(860)), size=2.2, blend='(0.45*%s*exp(-(time-52)/6))' % on(52), apply='Screen')
img = pop(s, img, 'Chip_512GB', 'Gb', 'a18_512.png', (0.52, py(1170)), 133, None, size=0.95)
img = caps(s, img, 18, [(5, 123), (123, 176)])
img = fade_black(s, img, 168, 186, grp='Lampu_Padam')
finish(s, img)
if __name__ == '__main__': save_scene(s, 18)
