# a15.py - adegan 15 (VO 67.1-72.7 s, 168 frames): "Sempat jadi raja foto malam dan zoom, sebelum nasib Huawei berubah
# karena larangan dagang Amerika."
#  l3-68    bright stage, a crown drops onto the phone (l22 "raja"), moon icon (l41 "malam") and 50x badge (l56 "zoom")
#  l68-123  "sebelum nasib Huawei berubah": lights drop, the stage turns red, the crown slides off, the phone dims
#  l124     red stamp LARANGAN DAGANG AMERIKA slams down
# Local frame l = global frame - 2013.  VO: Sempat l3, jadi l13, raja l22, foto l32, malam l41, dan l51, zoom l56,
# sebelum l68, nasib l82, Huawei l92, berubah l100, karena l111, larangan l124, dagang l135, Amerika l142, VO ends l159.
from rest import *

N = 168
s = Scene(N); c = s.c
RED = sm('(time-68)/14')
parts = stage(s, wall='wall_bright.png', wall2='wall_red.png', mix2=RED, beam='(1-0.75*%s)' % RED)
ph, pp = phone(s, 'HP_Reveal', tex='phone_back_reveal.png', gain='(1-0.45*%s-0.2*%s)' % (sm('(time-70)/16'), sm('(time-123)/8')))
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, -14), (168, 8)])
parts += pp

c.g('Mahkota')
crown = plane(c, 'CrownP', 1.1, 1.1 * 460 / 600.0, img=s.loader('L_crown', 'a15_crown.png'))
cx = xform3d(c, 'CrownXf', crown)
DROP = 'iif(time<14,0,1-exp(-(time-14)/2.6)*abs(cos((time-14)*0.42)))'          # falls and bounces onto the phone
OFF = sm('(time-72)/20')
anim(c, cx, 'Transform3DOp.Translate.Y', '(4.2-(4.2-1.95)*%s-3.2*%s*%s)' % (DROP, OFF, OFF))
anim(c, cx, 'Transform3DOp.Translate.X', '(1.6*%s)' % OFF)
anim(c, cx, 'Transform3DOp.Rotate.Z', '(-8+8*%s-70*%s)' % (sm('(time-14)/10'), OFF))
c.set(crown, 'MtlStdInputs.Diffuse.Opacity', Expr('(%s*(1-%s))' % (on(14), sm('(time-80)/12'))))
parts.append(cx)
parts.append(cam(s, [(0, (0, 1.4, 9.2)), (168, (0.2, 1.2, 8.0))], [(0, (0, 1.25, 0)), (168, (0.1, 1.0, 0))]))
img = finish3d(s, parts)

img = pop(s, img, 'Ikon_Bulan', 'Moon', 'a01_moon.png', (0.17, py(760)), 41, 72, size=0.2)
img = badge_counter(s, img, 'Badge_Zoom_50x', (0.83, py(760)), 56, 72, 'Text("50x")', size=0.8, ts=0.07)
c.g('Tint_Merah')
tint = bg(c, 'RedTint', W, H, color=(0.6, 0.0, 0.02))
img = merge(c, 'RedTintM', img, tint, apply='Multiply'); c.set(img, 'Blend', Expr('(0.35*%s)' % RED))
SH = '(0.9*(1+1.3*exp(-(time-124)/2.2))*%s)' % on(124)
c.g('Stempel_Larangan')
img = s.layer(img, 'Stamp', 'a15_stamp.png', center=P('(0.5+%s)' % shake(124, 0.02, 9), '(%s+%s)' % (py(760), shake(125, 0.01, 9))),
              size=SH, blend=on(124))

img = caps(s, img, 15, [(3, 51), (51, 68), (68, 111), (111, 168)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 15)
