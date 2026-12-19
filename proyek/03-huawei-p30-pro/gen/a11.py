# a11.py - adegan 11 (VO 48.3-52.63 s, 130 frames): "Update sistemnya juga cuma sampai Android 10. Ketinggalan jauh sekarang."
#  l4-60    Android version steps climb: 9, then 10 (l48); red stamp MENTOK slams on 10 (l60)
#  l81-130  "ketinggalan jauh": grey steps 11-14 keep climbing without it while the view zooms out
# Local frame l = global frame - 1449.  VO: Update l4, sistemnya l11, juga l26, cuma l35, sampai l41, Android l48, 10 l60,
# Ketinggalan l81, jauh l105, sekarang l111, VO ends l122.
from rest import *

N = 130
s = Scene(N); c = s.c
parts = stage(s, wall='wall_red.png', beam=0.45)
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (130, (0.4, 2.1, 8.0))], [(0, (0, 2.4, 0)), (130, (0.3, 2.3, 0))]))
img = finish3d(s, parts)

# all steps live on one transparent full-frame canvas, so the whole ladder can zoom out around step 10
c.g('Tangga_Android')
lad = bg(c, 'LadderCanvas', W, H, alpha=0.0)
T0 = {9: 8, 10: 48, 11: 84, 12: 91, 13: 98, 14: 105}
for v in range(9, 15):
    k = v - 9
    x, y = 0.24 + 0.19 * k, 1180 - 175 * k
    lad = merge(c, 'Step%dM' % v, lad, s.loader('L_step%d' % v, 'a11_step%d.png' % v))
    c.set(lad, 'Center', (x, py(y)))
    c.set(lad, 'Size', Expr('(1.0*%s)' % pop_expr(T0[v], 9)))
    c.set(lad, 'Blend', Expr(on(T0[v])))
c.g('Stempel_Mentok')
SS = '(0.85*(1+1.2*exp(-(time-60)/2.2))*%s)' % on(60)
lad = merge(c, 'StampM', lad, s.loader('L_stamp', 'a11_stamp.png'))
c.set(lad, 'Center', (0.43 + 0.04, py(1005 - 20))); c.set(lad, 'Size', Expr(SS)); c.set(lad, 'Blend', Expr(on(60)))
c.g('Tangga_Android')
Z = '(1-0.38*%s)' % sm('(time-82)/22')
lt = xform(c, 'LadderZoom', lad, center=(0.5, 0.5), pivot=(0.3, py(1050)))   # Center = translation, Pivot = zoom point
c.set(lt, 'Size', Expr(Z))
img = merge(c, 'LadderM', img, lt)
c.set(img, 'Center', Expr(P('(0.5+%s)' % shake(60, 0.015, 8), '0.5'), (0.5, 0.5)))
img = pop(s, img, 'Label_Android', 'LblAndroid', 'a11_lbl.png', (0.5, py(300)), 6, None, size=0.85)

img = caps(s, img, 11, [(4, 35), (35, 81), (81, 130)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 11)
