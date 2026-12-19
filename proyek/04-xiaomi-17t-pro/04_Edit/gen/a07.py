# a07.py - adegan 7 (VO 19.50-23.01 s, global 580-695): "Dipakai normal bisa tahan sampai 2 hari, baru perlu dicas lagi."
#  calendar HARI 1 -> HARI 2 (flip at f52), sun/moon cycling, battery drains 100 -> 8 % (red below 20 %), f93 charge plug pops
#  Words: Dipakai 5, normal 17, bisa 26, tahan 34, sampai 44, 2 52, hari 61, baru 75, perlu 84, dicas 93, lagi 101
from xs import *

N = 116
s = Scene(N); c = s.c
parts = stage(s)
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (116, (-0.3, 2.1, 7.8))], [(0, (0, 2.4, 0)), (116, (-0.2, 2.3, 0))]))
img = finish3d(s, parts)
CAL = (0.3, py(520)); CS = 0.5
FL = '(abs(cos(%s*3.14159)))' % sm('(time-46)/12')     # fake page flip: scale Y 1 -> 0 -> 1 around f52
c.g('Kalender_Hari')
for k, (t0, t1) in enumerate(((0, 52), (52, None)), 1):
    L = xform(c, 'CalXf%d' % k, s.loader('L_cal%d' % k, 'a07_cal%d.png' % k))
    c.set(L, 'UseSizeAndAspect', 0); c.set(L, 'XSize', 1.0); c.set(L, 'YSize', Expr(FL))
    img = place(s, img, 'Cal%d' % k, L, CAL, '(%s*%s)' % (num(CS), pop_expr(5, 10)), blend=on(max(t0, 5), t1))
DAY = '(0.5+0.5*cos((time-30)*0.22))'                   # sun / moon alternate from f30 (days passing)
c.g('Matahari_Bulan')
img = s.layer(img, 'Sun', 'a07_sun.png', center=(0.72, py(470)), size='(0.8*%s)' % pop_expr(8, 10), blend='iif(time<30,%s,%s)' % (on(8), DAY))
img = s.layer(img, 'Moon', 'a07_moon.png', center=(0.72, py(470)), size=0.8, blend='iif(time<30,0,1-%s)' % DAY)
c.g('Baterai')
BX, BY, BS = 0.5, py(1060), 0.95
PCT = '(100-92*%s+7*%s)' % (sm('(time-5)/70'), sm('(time-95)/21'))
img = s.layer(img, 'Batt', 'bat_shell.png', center=(BX, BY), size='(%s*%s)' % (num(BS), pop_expr(3, 10)), blend=on(3))
F = '(%s/100)' % PCT
FC = P('(-0.5+%s)' % F, '0.5')
fg = clip(s, 'Fill', 680, 300, s.loader('L_fill', 'bat_fill.png'), FC)
fr = clip(s, 'FillR', 680, 300, s.loader('L_fillr', 'bat_fill_red.png'), FC)
FX = (BX * W - 25 * BS) / W
img = place(s, img, 'Fill', fg, (FX, BY), '(%s*%s)' % (num(BS), pop_expr(3, 10)), blend=on(3))
img = place(s, img, 'FillR', fr, (FX, BY), '(%s*%s)' % (num(BS), pop_expr(3, 10)), blend='(%s*%s)' % (on(3), cl('(24-%s)/6' % PCT)))
img = live(s, img, 'Persen', 'Pct', (FX, BY), 0.085, 'Text(string.format("%%d%%%%", floor(%s+0.5)))' % PCT, sizeexpr='(0.085*%s)' % pop_expr(3, 10))
img = pop(s, img, 'Colokan_Cas', 'Plug', 'a07_plug.png', (0.84, py(880)), 93, None, size=0.8)
img = ring2d(s, img, 'Gelombang_Cas', (0.84, py(880)), 95, period=22, n=2, size=0.7, tex='ring_w.png')
img = caps(s, img, 7, [(5, 44), (44, 75), (75, 116)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 7)
