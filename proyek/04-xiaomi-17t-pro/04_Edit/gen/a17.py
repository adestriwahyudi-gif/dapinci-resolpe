# a17.py - adegan 17 (VO 62.56-68.72 s, global 1871-2066): "Harganya Rp11.999.000 untuk 256 GB,"
#  navy stage, dim mystery phone behind; a yellow price tag swings in (f6), the price rolls up to Rp11.999.000 (f38-66),
#  sheen on landing, f136 chip "256 GB". Words: Harganya 6, Rp11.999.000 38, untuk 128, 256 136, GB 183
from price import *

N = 196
s = Scene(N); c = s.c
parts = stage(s, wall='wall_navy.png', beam=0.6)
ph, pp = phone(s, 'HP_Misteri', gain=0.4, pos=(0, 0, -1.5))
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, -12), (196, 10)])
parts += pp
parts.append(cam(s, [(0, (0, 0.3, 12.0)), (196, (0, 0.2, 10.8))], [(0, (0, -0.2, 0)), (196, (0, -0.2, 0))]))
img = finish3d(s, parts)
c.g('Tag_Harga_256')
V = '(11999000*%s)' % sm('(time-38)/28')
tg = tag(s, 'Tag256', 'a17_tag.png', V)
tx = xform(c, 'TagSwing', tg); c.set(tx, 'Angle', Expr(swing(6, 10, 22, 0.22))); c.set(tx, 'Pivot', (0.06, 0.95))
img = place(s, img, 'Tag256', tx, (0.5, py(760)), '(0.95*%s)' % pop_expr(6, 10), blend=on(6))
img = s.layer(img, 'Kilau', 'glow_white.png', center=(0.6, py(760)), size=2.2, blend='(0.45*%s*exp(-(time-66)/6))' % on(66), apply='Screen')
img = pop(s, img, 'Chip_256GB', 'Gb', 'a17_256.png', (0.5, py(1080)), 136, None, size=0.95)
img = caps(s, img, 17, [(6, 38), (38, 128), (128, 196)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 17)
