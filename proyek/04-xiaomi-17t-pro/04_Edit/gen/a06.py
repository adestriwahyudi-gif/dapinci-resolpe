# a06.py - adegan 6 (VO 16.28-19.14 s, global 483-579): "tapi tebal HP-nya cuma 8,25 milimeter."
#  phone turns to its edge (f5-30, side plane = 8.25 mm profile with the camera bump), camera settles; f34-41 a vernier caliper
#  closes on the edge, f41 chip "8,25 mm". Words: tapi 5, tebal 13, HP-nya 22, cuma 34, 8,25 41, milimeter 75
from xs import *

N = 97
s = Scene(N); c = s.c
parts = stage(s)
ph, pp = phone(s, 'HP_Misteri', side=True, gain=0.95)
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, 0), (5, 0), (30, -90)])
parts += pp
CPOS, CTGT = (0, 0, 9.0), (0, 0, 0)
parts.append(cam(s, [(0, (1.4, 0.5, 11.5)), (30, CPOS)], [(0, (0, -0.2, 0)), (30, CTGT)]))
img = finish3d(s, parts)
Y = 1142                                               # measuring height (px) on the phone edge
TH = 0.1534 / 9.0 / TH35 * 960                         # 8.25 mm edge width on screen (px)
XL, XR = 540 - TH / 2, 540 + TH / 2
S_ = 0.8
CYC = Y - 95 * S_
CX = XL + 300 * S_
c.g('Jangka_Sorong')
img = s.layer(img, 'CalFixed', 'a06_cal_fixed.png', center=P(num(CX / 1080.0), num(py(CYC))), size='(%s*%s)' % (num(S_), pop_expr(32, 8)), blend=on(32))
MX = slide(34, 7, (XR + 330) / 1080.0, (XR + 90 * S_) / 1080.0)
img = s.layer(img, 'CalMove', 'a06_cal_move.png', center=P(MX, num(py(CYC))), size='(%s*%s)' % (num(S_), pop_expr(32, 8)), blend=on(32))
img = ring2d(s, img, 'Kontak_Ukur', P(num(540 / 1080.0), num(py(Y))), 41, period=20, n=2, size=0.5, tex='ring_y.png', until=70)
img = pop(s, img, 'Chip_8_25mm', 'Mm', 'a06_mm.png', (0.5, py(1300)), 41, None, size=0.85)
img = caps(s, img, 6, [(5, 34), (34, 97)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 6)
