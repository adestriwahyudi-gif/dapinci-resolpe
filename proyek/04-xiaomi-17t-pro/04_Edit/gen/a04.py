# a04.py - adegan 4 (VO 9.44-12.51 s, global 278-383): "sama kayak HP lain yang harganya hampir Rp15 juta."
#  mystery phone left, grey "other" phone rises right (f24); the same chip above both, glowing "=" between (f10);
#  f44 price tag "± Rp15 JUTA" swings on the other phone. Words: sama 5, kayak 14, HP 24, lain 35, harganya 44, hampir 58, Rp15 67, juta 88
from xs import *

N = 106
s = Scene(N); c = s.c
parts = stage(s)
p1, pp1 = phone(s, 'HP_Misteri', pos=(-1.0, 0, 0), gain=0.9)
anim(c, p1, 'Transform3DOp.Rotate.Y', 14)
p2, pp2 = phone(s, 'HP_Lain', tex='phone_back_grey.png', pos=(1.0, 0, 0), glow=False, refl_op='(0.15*%s)' % sm('(time-40)/8'))
anim(c, p2, 'Transform3DOp.Translate.Y', '(-3.3+3.3*%s)' % sm('(time-22)/18'))
anim(c, p2, 'Transform3DOp.Rotate.Y', -14)
parts += pp1 + pp2
CP_, CT_ = (0, 0.4, 16.5), (0, -0.2, 0)
parts.append(cam(s, [(0, CP_), (106, (0, 0.35, 15.8))], [(0, CT_), (106, (0, -0.2, 0))]))
img = finish3d(s, parts)
L = proj(CP_, CT_, (-1.0, 1.5, 0)); R_ = proj(CP_, CT_, (1.0, 1.5, 0))
img = pop(s, img, 'Chip_HP_Ini', 'ChipL', 'chip_d9500.png', (L[0], L[1] + 0.1), 5, None, size=0.42)
img = pop(s, img, 'Chip_HP_Lain', 'ChipR', 'chip_d9500.png', (R_[0], R_[1] + 0.1), 30, None, size=0.42)
img = pop(s, img, 'Tanda_Sama', 'Eq', 'a04_eq.png', (0.5, L[1] + 0.1), 10, None, size=0.7)
c.g('Tanda_Sama'); c.set(img, 'Size', Expr('(0.7*%s*(1+0.06*sin(time*0.3)))' % pop_expr(10, 8)))
img = pop(s, img, 'Label_HP_Ini', 'LblL', 'a04_lbl_ini.png', (L[0], py(1250)), 8, None, size=0.75)
img = pop(s, img, 'Label_HP_Lain', 'LblR', 'a04_lbl_lain.png', (R_[0], py(1250)), 35, None, size=0.75)
c.g('Tag_Harga')
img = s.layer(img, 'Tag', 'tag_15jt.png', center=(R_[0] - 0.03, py(880)), size='(0.52*%s)' % pop_expr(44, 10), blend=on(44))
c.set(img, 'Angle', Expr(swing(44, 9, 16)))
img = caps(s, img, 4, [(5, 44), (44, 106)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 4)
