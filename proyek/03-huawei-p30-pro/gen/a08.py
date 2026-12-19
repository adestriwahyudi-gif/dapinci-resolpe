# a08.py - adegan 8 (VO 34.77-38.33 s, 107 frames): "Bahkan bisa ngecas HP lain cuma dengan ditempel di punggungnya."
#  l0-48    crystal phone (back to camera), chip REVERSE WIRELESS CHARGING (l27)
#  l48-71   another phone (screen side towards us) slides in and lands on the crystal phone's back (l71 "ditempel")
#  l71-107  charge rings pulse from the contact, the other phone's screen shows a bolt and its battery rising
# Local frame l = global frame - 1043.  VO: Bahkan l3, bisa l20, ngecas l27, HP l37, lain l48, cuma l55, dengan l63,
# ditempel l71, di l83, punggungnya l86, VO ends l98.
from rest import *

N = 107
s = Scene(N); c = s.c
parts = stage(s)
ph, pp = phone(s, 'HP_Kristal', pos=(-0.45, 0, 0))
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, -20), (107, -8)])
parts += pp

# ---------- the other phone: screen texture with battery + bolt (texture space 1000 x 2131) ----------
c.g('HP_Lain_Layar')
scr = s.loader('L_front', 'phone_front.png')
scr = s.layer(scr, 'ScrBatt', 'a07_batt.png', center=(0.488, 0.47), size=0.6)
F = '(0.15+0.5*%s)' % sm('(time-75)/32')
fill = clip(s, 'ScrFill', 680, 300, s.loader('L_fill', 'a07_fill.png'), P('(-0.5+%s)' % F, '0.5'))
scr = place(s, scr, 'ScrFill', fill, ((488 - 25 * 0.6) / 1000.0, 0.47), 0.6, blend=on(0))
scr = s.layer(scr, 'ScrBolt', 'a07_bolt.png', center=(0.5, 0.64), size='(0.55*%s)' % pop_expr(71, 9))
scr = s.layer(scr, 'ScrGlow', 'glow_warm.png', center=(0.5, 0.47), size=3.0, blend='(0.35*%s)' % sm('(time-71)/8'), apply='Screen')
oth, op = phone(s, 'HP_Lain', tex_node=scr, glow=False, rim=False, pos=(0.2, 0, 0.35))
IN = sm('(time-48)/23')
anim(c, oth, 'Transform3DOp.Translate.X', '(0.2+2.4*(1-%s))' % IN)
anim(c, oth, 'Transform3DOp.Rotate.Y', '(8-45*(1-%s))' % IN)
parts += op

c.g('Gelombang_Cas')
parts += ring_burst(s, 'ChargeRing', 0.05, 0.1, 0.5, 71, n=3, gap=7, period=22, scale=(0.3, 2.4), tex='ring_w.png', size=1.0)
parts.append(cam(s, [(0, (0.0, 0.6, 9.8)), (107, (-0.1, 0.5, 8.9))], [(0, (-0.05, 0.3, 0)), (107, (-0.1, 0.3, 0))]))
img = finish3d(s, parts)

c.g('Kilat_Kontak')
fl = bg(c, 'Flash', W, H, color=(1, 1, 1))
img = merge(c, 'FlashM', img, fl); c.set(img, 'Blend', Expr('(0.45*%s*%s)' % (on(71), cl('(77-time)/6'))))
img = pop(s, img, 'Chip_Reverse_Charging', 'Chip', 'a08_chip.png', (0.5, py(300)), 27, None, size=0.85)

img = caps(s, img, 8, [(3, 55), (55, 107)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 8)
