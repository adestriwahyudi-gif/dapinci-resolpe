# a08.py - adegan 8 (VO 23.37-28.35 s, global 696-857): "Cas 100 watt, 15 menit dapat 35 persen, 45 menit langsung penuh."
#  f5 big bolt + chip "100 W"; f37 the bolt moves up, clock appears: hand to 15 min while battery 0 -> 35 %; f103 hand to 45 min,
#  battery 35 -> 100 % at f147 "PENUH". Words: Cas 5, 100 9, watt 24, 15 37, menit 51, dapat 60, 35 68, persen 90, 45 103, menit 128, langsung 140, penuh 147
from xs import *

N = 162
s = Scene(N); c = s.c
parts = stage(s)
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (162, (0.3, 2.1, 7.6))], [(0, (0, 2.4, 0)), (162, (0.2, 2.3, 0))]))
img = finish3d(s, parts)
MV = sm('(time-34)/10')
BP = P('(0.5-0.28*%s)' % MV, '(%s+(%s-%s)*%s)' % (num(py(560)), num(py(330)), num(py(560)), MV))
c.g('Petir_100W')
img = s.layer(img, 'BoltGlow', 'glow_warm.png', center=BP, size='(2.6+0.3*sin(time*0.7))', blend='(0.7*%s)' % on(6), apply='Screen')
img = s.layer(img, 'Bolt', 'bolt.png', center=BP, size='((1-0.55*%s)*%s)' % (MV, pop_expr(5, 9)), blend=on(5))
img = pop(s, img, 'Chip_100W', 'W100', 'a08_100w.png', P('(0.5+0.12*%s)' % MV, '(%s+(%s-%s)*%s)' % (num(py(860)), num(py(330)), num(py(860)), MV)), 9, None, size=0.95)
c.g('Jam')
CC = (0.5, py(640)); CS = '(0.8*%s)' % pop_expr(37, 9)
img = s.layer(img, 'Clock', 'clock.png', center=CC, size=CS, blend=on(37))
MIN = '(15*%s+30*%s)' % (sm('(time-37)/30'), sm('(time-103)/37'))
hand = xform(c, 'HandSpin', s.loader('L_hand', 'clock_hand.png')); c.set(hand, 'Angle', Expr('(-6*%s)' % MIN))
img = place(s, img, 'Hand', hand, CC, CS, blend=on(37))
img = live(s, img, 'Menit', 'Min', (0.5, py(870)), 0.06, 'Text(string.format("%%d menit", floor(%s+0.5)))' % MIN, sizeexpr='(0.06*%s)' % pop_expr(37, 9), color=(1, 0.77, 0))
c.g('Baterai')
BX, BY, BS = 0.5, py(1140), 0.85
PCT = '(35*%s+65*%s)' % (sm('(time-40)/50'), sm('(time-103)/44'))
BPOP = pop_expr(37, 10)
img = s.layer(img, 'Batt', 'bat_shell.png', center=(BX, BY), size='(%s*%s)' % (num(BS), BPOP), blend=on(37))
fg = clip(s, 'Fill', 680, 300, s.loader('L_fill', 'bat_fill.png'), P('(-0.5+%s/100)' % PCT, '0.5'))
FX = (BX * W - 25 * BS) / W
img = place(s, img, 'Fill', fg, (FX, BY), '(%s*%s)' % (num(BS), BPOP), blend=on(37))
BUMP = '(1+0.2*iif(time>=147,exp(-(time-147)/4),0))'
img = live(s, img, 'Persen', 'Pct', (FX, BY), 0.08, 'Text(string.format("%%d%%%%", floor(%s+0.5)))' % PCT, sizeexpr='(0.08*%s*%s)' % (BPOP, BUMP))
img = s.layer(img, 'FullGlow', 'glow_white.png', center=(BX, BY), size=2.4, blend='(0.5*%s*exp(-(time-147)/8))' % on(147), apply='Screen')
img = pop(s, img, 'Penuh', 'Penuh', 'a08_penuh.png', (0.5, py(1320)), 147, None, size=0.85)
img = caps(s, img, 8, [(5, 37), (37, 103), (103, 162)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 8)
