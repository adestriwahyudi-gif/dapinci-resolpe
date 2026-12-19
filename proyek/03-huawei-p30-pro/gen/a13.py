# a13.py - adegan 13 (VO 60.23-62.63 s, 72 frames): "Kenalin, Huawei P30 Pro."  THE REVEAL (first time logos are shown)
#  l0-23    out of the black, the real phone (Breathing Crystal + HUAWEI / LEICA markings) rises on a bright stage
#  l23      "Huawei": the only boom of the video - white flash, rings, HUAWEI wordmark
#  l26-42   a light glint runs across the glass back
#  l23-44   the front view and the other colours (Aurora, Amber Sunrise, Black) fan out behind it, camera pulls back
#  l41      "P30": big glowing P30 PRO letters pop under the HUAWEI wordmark
# Local frame l = global frame - 1807.  VO: Kenalin l5, Huawei l23, P30 l41, Pro l60, VO ends l64.
from rest import *

N = 72
s = Scene(N); c = s.c
parts = stage(s, wall='wall_bright.png', beam='(0.5+0.5*%s)' % sm('(time-20)/6'))

c.g('Cincin_Boom')
parts += ring_burst(s, 'BoomRing', 0, 0.2, -0.5, 23, n=3, gap=5, period=30, scale=(0.4, 4.5), tex='ring_w.png', size=1.0)

c.g('HP_Reveal_Tekstur')
tex = s.loader('L_reveal', 'phone_back_reveal.png')
GX = '(-0.1+1.2*%s)' % sm('(time-26)/16')
tex = s.layer(tex, 'Glint', 'a06_sweep.png', center=P(GX, '0.5'), size=1.8, blend='(0.8*%s*%s)' % (cl('(time-26)/2'), cl('(44-time)/3')), apply='Screen')
ph, pp = phone(s, 'HP_Reveal', tex_node=tex, refl_op='(0.15*%s)' % sm('(time-16)/7'))
RISE = sm('(time-1)/22')
anim(c, ph, 'Transform3DOp.Translate.Y', '(-3.3*(1-%s))' % RISE)
anim(c, ph, 'Transform3DOp.Rotate.Y', '(30*(1-%s)-4*%s)' % (RISE, sm('(time-23)/49')))

# ---------- lineup (adez 2026-12-04): front view + the other colours fan out from behind the hero on the boom ----------
OUT = sm('(time-23)/15')
VIS = cl('(time-23)/3')
LINE = [('HP_Tampak_Depan', 'phone_front_lit.png', (-0.86, 0.1, -0.9), 12, 26),
        ('HP_Aurora', 'phone_back_aurora.png', (0.86, 0.1, -0.9), -16, 26),
        ('HP_Amber_Sunrise', 'phone_back_amber.png', (-1.15, 0.6, -2.2), 26, 29),
        ('HP_Black', 'phone_back_black.png', (1.15, 0.6, -2.2), -26, 29)]
for nm_, tx, (x, y, z), ry, t0 in LINE:
    o = sm('(time-23)/%d' % (t0 - 23 + 12))
    vp, vparts = phone(s, nm_, tex=tx, glow=False, rim=nm_ != 'HP_Tampak_Depan', vis=VIS)
    for ax, a1 in zip('XYZ', (x, y, z)):
        anim(c, vp, 'Transform3DOp.Translate.' + ax, '(%s+%s*%s)' % (num(0.0 if ax != 'Z' else -0.4), num(a1 - (0.0 if ax != 'Z' else -0.4)), o))
    anim(c, vp, 'Transform3DOp.Rotate.Y', '(%s*%s)' % (num(ry), o))
    parts += vparts
parts += pp
parts.append(cam(s, [(0, (0, -0.5, 7.6)), (21, (0, 1.0, 8.6)), (44, (0, 1.25, 12.4)), (72, (0.15, 1.25, 11.8))],
                 [(0, (0, 0.4, 0)), (21, (0, 0.85, 0)), (44, (0, 0.95, 0)), (72, (0.05, 0.95, 0))]))
img = finish3d(s, parts, glow_gain=0.85)

c.g('Kilat_Boom')
fl = bg(c, 'Flash', W, H, color=(1, 1, 1))
img = merge(c, 'FlashM', img, fl); c.set(img, 'Blend', Expr('(0.9*%s*exp(-(time-23)/3))' % on(23)))
img = pop(s, img, 'Logo_HUAWEI', 'Wordmark', 'a13_huawei.png', P('0.5', '(%s+%s)' % (py(215), shake(23, 0.01, 8))), 23, None, size=0.85, dur=10)
img = pop(s, img, 'Tulisan_P30_PRO', 'P30Pro', 'a13_p30pro.png', (0.5, py(395)), 41, None, size=0.62, dur=10)
c.g('Muncul_Dari_Hitam')
blk = bg(c, 'StartBlack', W, H)
img = merge(c, 'StartBlackM', img, blk); c.set(img, 'Blend', Expr('(1-%s)' % sm('time/10')))
img = caps(s, img, 13, [(5, 23), (23, 72)])
c.g('Layar_Hitam_Akhir')
c.output(s.end(img))

if __name__ == '__main__':
    save_scene(s, 13)
