# a19.py - adegan 19 REVEAL (VO 75.37-77.53 s, global 2255-2328): "Kenalin, Xiaomi 17T Pro,"
#  from darkness the real phone (Deep Violet with xiaomi wordmark + LEICA) rises (f0-26); boom + white flash on "Xiaomi" (f31):
#  bright stage, logo "Xiaomi 17T Pro"; f44-66 the Black and Deep Blue versions fan out behind it.
#  Words: Kenalin 6, Xiaomi 31, 17T 44, Pro 67
from xs import *

N = 74
s = Scene(N); c = s.c
parts = stage(s, wall='wall_bright.png', beam=0.9)
FAN = sm('(time-44)/22')
for nm, tex, xs_, rot in (('HP_Black', 'phone_back_black.png', -1.45, 22), ('HP_Deep_Blue', 'phone_back_blue.png', 1.45, -22)):
    p_, pp_ = phone(s, nm, tex=tex, pos=(0, 0, -0.9), glow=False, rim=False, refl_op='(0.15*%s)' % FAN)
    anim(c, p_, 'Transform3DOp.Translate.X', '(%s*%s)' % (num(xs_), FAN))
    anim(c, p_, 'Transform3DOp.Rotate.Y', '(%s*%s)' % (num(rot), FAN))
    parts += pp_
ph, pp = phone(s, 'HP_Xiaomi_17T_Pro', tex='phone_back_violet.png', refl_op='(0.15*%s)' % sm('(time-24)/8'))
anim(c, ph, 'Transform3DOp.Translate.Y', '(-3.3+3.3*%s)' % sm('time/26'))
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, -20), (31, 0), (74, 6)])
parts += pp
parts.append(cam(s, [(0, (0, 0.1, 11.0)), (31, (0, 0.2, 12.0)), (74, (0, 0.4, 15.5))], [(0, (0, -0.3, 0)), (31, (0, -0.4, 0)), (74, (0, -0.35, 0))]))
img = finish3d(s, parts, dim='(0.16+0.84*%s)' % sm('(time-29)/3'))
img = flash(s, img, 31, peak=0.95, d=9)
c.g('Logo_Xiaomi_17T_Pro')
img = s.layer(img, 'Logo', 'logo_x17tpro.png', center=(0.5, py(250)), size='(0.8*%s)' % pop_expr(31, 10), blend=on(31))
img = s.layer(img, 'LogoGlow', 'glow_white.png', center=(0.5, py(250)), size=3.0, blend='(0.35*%s*exp(-(time-31)/10))' % on(31), apply='Screen')
img = caps(s, img, 19, [(6, 31)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 19)
