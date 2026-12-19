# a09.py - adegan 9 (VO 38.33-44.0 s, 170 frames): "Tapi layarnya masih Full HD dan 60 Hz, belum yang mulus kayak HP sekarang."
#  l0-6     black beat, then "TAPI..." slams in on a red stage (low hit, red flash, shake)
#  l25-108  the phone turns its screen to us (lit list), red spec chips FULL HD+ (l61) and 60 Hz (l80)
#  l108-170 two screens side by side: 60 Hz list scrolls in visible steps vs 120 Hz smooth (illustration)
# Local frame l = global frame - 1150.  VO: Tapi l6, layarnya l25, masih l54, Full l61, HD l66, dan l75, 60 l80, Hz l99,
# belum l111, yang l121, mulus l126, kayak l136, HP l143, sekarang l150, VO ends l163.
from rest import *

N = 170
s = Scene(N); c = s.c
parts = stage(s, wall='wall_red.png', beam=0.45)

c.g('HP_Layar')
scr = s.loader('L_front', 'phone_front.png')
lst = clip(s, 'PhList', 404, 844, s.loader('L_plist', 'a09_list.png'), P('0.5', '((-456+3*(time-25))/844)'))
scr = place(s, scr, 'PhList', lst, (0.5, 0.5), 2.2, blend='(0.92*%s)' % sm('(time-30)/10'))
scr = place(s, scr, 'PhFrameTop', s.loader('L_front2', 'phone_front.png'), (0.5, 0.5), 1.0,
            blend='(0.35*%s)' % sm('(time-30)/10'))                                   # glass + notch back on top of the list
ph, pp = phone(s, 'HP_Layar', tex_node=scr, pos=(0, 0, 0), refl_op='(0.15*%s)' % sm('(time-34)/6'))
IN = sm('(time-22)/16')
anim(c, ph, 'Transform3DOp.Translate.Y', '(-3.4*(1-%s))' % IN)
anim(c, ph, 'Transform3DOp.Rotate.Y', '(-35*(1-%s)+6*%s)' % (IN, sm('(time-38)/132')))
parts += pp
parts.append(cam(s, [(0, (0, 0.9, 8.6)), (60, (0, 0.8, 7.6)), (170, (0.2, 0.7, 7.0))], [(0, (0, 0.6, 0)), (60, (0, 0.5, 0)), (170, (0.1, 0.4, 0))]))
img = finish3d(s, parts, dim='(1-0.7*%s)' % sm('(time-106)/8'))

c.g('Kilat_Merah')
rf = bg(c, 'RedFlash', W, H, color=(0.9, 0.05, 0.05))
img = merge(c, 'RedFlashM', img, rf); c.set(img, 'Blend', Expr('(0.55*%s*exp(-(time-6)/5))' % on(6)))
c.g('Tulisan_TAPI')
TS = '((1+1.3*exp(-(time-6)/2.2))*%s)' % outk(26, 5)
img = s.layer(img, 'Tapi', 'a09_tapi.png', center=P('(0.5+%s)' % shake(7, 0.025, 10), '(%s+%s)' % (py(760), shake(8, 0.012, 10))),
              size=TS, blend=on(6, 26))
img = pop(s, img, 'Chip_Full_HD', 'ChipFhd', 'a09_chip_fhd.png', (0.27, py(300)), 61, 108, size=0.8)
img = pop(s, img, 'Chip_60Hz', 'Chip60', 'a09_chip_60.png', (0.73, py(300)), 80, 108, size=0.8)

# ---------- 60 Hz vs 120 Hz ----------
for nm_, x, step, lbl, t0 in [('Layar_60Hz', 0.28, 4, 'a09_lbl_60.png', 110), ('Layar_120Hz', 0.72, 1, 'a09_lbl_120.png', 114)]:
    c.g(nm_)
    OFF = '(22*%d*floor((time-%d)/%d))' % (step, t0, step) if step > 1 else '(22*(time-%d))' % t0
    l = clip(s, nm_ + 'List', 404, 844, s.loader('L_' + nm_, 'a09_list.png'), P('0.5', '((-456+max(%s,0))/844)' % OFF))
    SZ = '(0.85*%s)' % pop_expr(t0 - 2, 9)
    img = place(s, img, nm_ + 'L', l, (x, py(760)), SZ, blend=on(t0 - 2))
    img = s.layer(img, nm_ + 'F', 'a09_screen.png', center=(x, py(760)), size=SZ, blend=on(t0 - 2))
    img = s.layer(img, nm_ + 'Lbl', lbl, center=(x, py(270)), size='(0.68*%s)' % pop_expr(t0, 8), blend=on(t0))

c.g('Layar_Hitam_Awal')
blk = bg(c, 'StartBlack', W, H)
img = merge(c, 'StartBlackM', img, blk); c.set(img, 'Blend', Expr('iif(time<6,1,0)'))
img = caps(s, img, 9, [(25, 61), (61, 111), (111, 170)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 9)
