# a07.py - adegan 7 (VO 28.57-34.77 s, 186 frames): "Baterainya 4.200 mAh, cas 40 watt, 30 menit langsung terisi 70 persen."
#  l5-71    big battery pops, fills up while the capacity counts to 4.200 mAh
#  l72-82   empties again; lightning bolt pops ("40 watt", l82), chip 40 WATT
#  l105-186 clock hand spins ("30 menit"), battery charges 0 -> 70 % with a live percentage (lands on 70 at l170)
# Local frame l = global frame - 857.  VO: Baterainya l5, 4.200 l20, mAh l50, cas l79, 40 l82, watt l99, 30 l111, menit l129,
# langsung l140, terisi l151, 70 l159, persen l170, VO ends l181.
from rest import *

N = 186
s = Scene(N); c = s.c
parts = stage(s)
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (186, (-0.4, 2.0, 7.6))], [(0, (0, 2.4, 0)), (186, (-0.2, 2.3, 0))]))
img = finish3d(s, parts)

BX, BY, BS = 0.5, py(760), 0.95
c.g('Baterai')
img = s.layer(img, 'Batt', 'a07_batt.png', center=(BX, BY), size='(%s*%s)' % (num(BS), pop_expr(5, 10)), blend=on(5))
F = '(%s*(1-%s)+0.7*%s)' % (sm('(time-20)/30'), sm('(time-72)/8'), sm('(time-111)/56'))
c.g('Isi_Baterai')
fill = clip(s, 'Fill', 680, 300, s.loader('L_fill', 'a07_fill.png'), P('(-0.5+%s)' % F, '0.5'))
img = place(s, img, 'Fill', fill, ((BX * W - 25 * BS) / W, BY), '(%s*%s)' % (num(BS), pop_expr(5, 10)), blend=on(5))
c.g('Angka_Baterai')
MAH = '(4200*%s)' % sm('(time-20)/30')
PCT = '(70*%s)' % sm('(time-111)/56')
TXT = ('Text(iif(time<76, iif(%s>=1000, string.format("%%d.%%03d mAh", floor(%s/1000), floor(%s)%%1000), string.format("%%d mAh", floor(%s))),'
       ' string.format("%%d%%%%", floor(%s+0.5))))' % (MAH, MAH, MAH, MAH, PCT))
BUMP = '(1+0.18*iif(time>=170,exp(-(time-170)/4),0))'
t = label(s, 'BattText', '', ((BX * W - 25 * BS) / W, BY), 0.085, color=(1, 1, 1), expr=TXT, sizeexpr='(0.085*%s*%s)' % (pop_expr(18, 8), BUMP))
c.set(t, 'Enabled2', 1); c.set(t, 'Thickness2', 0.08); c.set(t, 'Red2', 0); c.set(t, 'Green2', 0); c.set(t, 'Blue2', 0); c.set(t, 'Alpha2', 0.6)
img = merge(c, 'BattTextM', img, t)

img = pop(s, img, 'Petir_40W', 'Bolt', 'a07_bolt.png', (0.72, py(330)), 82, None, size=0.75, dur=8)
c.g('Petir_40W')
img = s.layer(img, 'BoltGlow', 'glow_warm.png', center=(0.72, py(330)), size='(2.0+0.3*sin(time*0.7))', blend='(0.6*%s)' % on(84), apply='Screen')
c.g('Jam_30_Menit')
CS = '(0.75*%s)' % pop_expr(108, 9)
img = s.layer(img, 'Clock', 'a07_clock.png', center=(0.28, py(330)), size=CS, blend=on(108))
hand = xform(c, 'HandSpin', s.loader('L_hand', 'a07_hand.png'))
c.set(hand, 'Angle', Expr('(-720*%s)' % sm('(time-111)/29')))
img = place(s, img, 'Hand', hand, (0.28, py(330)), CS, blend=on(108))

img = caps(s, img, 7, [(5, 78), (78, 111), (111, 140), (140, 186)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 7)
