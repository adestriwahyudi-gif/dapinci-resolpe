# a12.py - adegan 12 (VO 52.63-60.23 s, 228 frames): "Dulu harganya Rp12.999.000. Sekarang bekasnya sekitar Rp3 jutaan."
#  l4-149   white price tag slides in, chip HARGA RILIS 2019, price counts up to Rp12.999.000 (l46-80)
#  l149-170 red slash, the old tag drains grey and drops away
#  l168-216 chip BEKAS, yellow tag with "Rp3 jutaan" (l192)
#  l205-228 lights go down to black: silence before the reveal
# Local frame l = global frame - 1579.  VO: Dulu l4, harganya l18, Rp12.999.000 l46-136, Sekarang l149, bekasnya l168,
# sekitar l179, Rp3 l192, jutaan l201, VO ends l216.
from rest import *

N = 228
s = Scene(N); c = s.c
parts = stage(s, wall='wall_red.png', beam='(0.45*(1-%s))' % sm('(time-200)/20'))
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (228, (-0.3, 2.0, 7.4))], [(0, (0, 2.4, 0)), (228, (-0.2, 2.3, 0))]))
img = finish3d(s, parts)

# ---------- old price ----------
c.g('Label_Harga_Lama')
IN = sm('(time-4)/12'); DROP = sm('(time-152)/16')
TX = '(0.5+0.8*(1-%s))' % IN
TY = '(%s-0.45*%s*%s)' % (py(760), DROP, DROP)
tag = s.loader('L_tag', 'a12_tag.png')
V = '(1000000+11999000*%s)' % sm('(time-46)/34')
pt = text(c, 'OldPrice', '', 980, 380, center=(0.556, 0.5), size=0.105, color=(0.08, 0.09, 0.12),
          expr='Text(string.format("Rp%%d.%%03d.%%03d", floor(%s/1000000), floor(%s/1000)%%1000, floor(%s)%%1000))' % (V, V, V))
c.set(pt, 'Size', Expr('(0.105*%s)' % sm('(time-40)/6')))
tg = merge(c, 'OldPriceM', tag, pt)
grey = c.add('BrightnessContrast', 'OldGrey', {'Input': Conn(tg), 'Saturation': Expr('(1-%s)' % sm('(time-150)/8')), 'Gain': Expr('(1-0.45*%s)' % sm('(time-150)/8'))})
img = place(s, img, 'OldTag', grey, P(TX, TY), 0.95, blend='(%s*%s)' % (on(4), cl('(172-time)/4')))
c.set(img, 'Angle', Expr('(-14*%s)' % DROP))
c.g('Coret_Merah')
img = s.layer(img, 'Slash', 'a12_slash.png', center=P(TX, TY), size='(0.95*%s)' % pop_expr(149, 6), blend='(%s*%s)' % (on(149), cl('(172-time)/4')))
c.set(img, 'Angle', Expr('(-14*%s)' % DROP))
img = pop(s, img, 'Chip_Harga_Rilis', 'Chip2019', 'a12_chip_2019.png', (0.5, py(520)), 18, 150, size=0.85)

# ---------- second-hand price ----------
img = pop(s, img, 'Chip_Bekas', 'ChipBekas', 'a12_chip_bekas.png', (0.5, py(520)), 168, None, size=0.95)
c.g('Label_Harga_Bekas')
IN2 = sm('(time-174)/12')
img = s.layer(img, 'NewTag', 'a12_tag2.png', center=P('(0.5-0.8*(1-%s))' % IN2, py(780)), size=0.95, blend=on(174))
img = s.layer(img, 'New3jt', 'a12_3jt.png', center=P('(0.535-0.8*(1-%s))' % IN2, py(780)), size='(0.95*%s)' % pop_expr(192, 9), blend=on(192))

c.g('Gelap_Sebelum_Reveal')
blk = bg(c, 'FadeBlack', W, H)
img = merge(c, 'FadeBlackM', img, blk); c.set(img, 'Blend', Expr(sm('(time-206)/20')))
img = caps(s, img, 12, [(4, 46), (46, 149), (149, 192), (192, 218)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 12)
