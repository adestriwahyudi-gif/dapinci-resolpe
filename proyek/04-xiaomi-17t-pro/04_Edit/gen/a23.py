# a23.py - adegan 23 CTA (VO 87.30-91.67 s, global 2614-2757): "Pantes banyak yang buru-buru pengin beli, soalnya..."
#  bright stage with the three colours; "Pesanan baru!" notifications slide in and stack (f5/18/31), cart pops (f54), chip
#  "STOK MENIPIS" (f60); "soalnya..." (f73); f100-136 fast rewind (streaks, VHS lines, rewind icon); f126-144 dissolves into
#  the exact first frame of adegan 1 (dark banknote footage) so the Short loops. Words: Pantes 5, banyak 14, yang 23,
#  buru-buru 28, pengin 46, beli 54, soalnya 73 (VO ends f136)
from xs import *

N = 144
s = Scene(N); c = s.c
parts = stage(s, wall='wall_bright.png', beam=0.9)
for nm, tex, x, z, r in (('HP_Black', 'phone_back_black.png', -1.7, -0.9, 22), ('HP_Deep_Blue', 'phone_back_blue.png', 1.7, -0.9, -22)):
    p_, pp_ = phone(s, nm, tex=tex, pos=(x, 0, z), glow=False, rim=False)
    anim(c, p_, 'Transform3DOp.Rotate.Y', r); parts += pp_
ph, pp = phone(s, 'HP_Xiaomi_17T_Pro', tex='phone_back_violet.png')
anim(c, ph, 'Transform3DOp.Rotate.Y', [(0, 6), (144, -6)])
parts += pp
parts.append(cam(s, [(0, (0, 0.35, 14.0)), (144, (0, 0.3, 12.6))], [(0, (0, -0.35, 0)), (144, (0, -0.35, 0))]))
img = finish3d(s, parts, dim='(1-0.35*%s)' % sm('(time-3)/10'))
for k, (t0, y) in enumerate(((5, 300), (18, 520), (31, 740)), 1):
    c.g('Notifikasi_%d' % k)
    img = s.layer(img, 'Notif%d' % k, 'a23_notif%d.png' % k, center=P(slide(t0, 9, 1.5, 0.5), num(py(y))), size=0.82, blend=on(t0))
img = pop(s, img, 'Keranjang', 'Cart', 'a23_cart.png', (0.5, py(1040)), 54, None, size=0.85)
img = ring2d(s, img, 'Keranjang', (0.5, py(1040)), 56, period=24, n=2, size=1.1, tex='ring_w.png', until=100)
img = pop(s, img, 'Stok_Menipis', 'Stok', 'a23_stok.png', P('(0.5+%s)' % shake(66, 0.008, 9), num(py(1260))), 60, None, size=0.85)
img = caps(s, img, 23, [(5, 46), (46, 73), (73, 118)])
c.g('Efek_Rewind')
RW = '(%s*%s)' % (sm('(time-100)/10'), '(1-%s)' % sm('(time-130)/8'))
img = c.add('DirectionalBlur', 'RewindBlur', {'Input': Conn(img), 'Type': 0, 'Angle': 0, 'Length': Expr('(0.06*%s)' % RW)})
img = s.layer(img, 'Vhs', 'a23_vhs.png', center=P('0.5', '(0.5+((time*0.11)-floor(time*0.11))-0.5)'), blend='(0.7*%s)' % RW, apply='Screen')
img = s.layer(img, 'RewIcon', 'a23_rew.png', center=(0.5, py(900)), size='(0.8*(1+0.08*sin(time*1.2)))', blend='(%s*%s)' % (RW, blink(100, 12)))
c.g('Loop_ke_Adegan_1')
lp = xform(c, 'LoopZoom', s.loader('L_loop', 'a23_loop_src.png'), size=1.04)
lp = blur(c, 'LoopBlur', bc(c, 'LoopGelap', lp, gain=0.42, sat=0.8), 2.5)
lp = merge(c, 'LoopVigM', lp, vignette(c, strength=0.6, inner=0.4, name='LoopVignette'))
img = merge(c, 'LoopM', img, lp); c.set(img, 'Blend', Expr(sm('(time-126)/17')))
finish(s, img)
if __name__ == '__main__': save_scene(s, 23)
