# a01.py - adegan 1 (HOOK, VO 0.11-3.18 s, frames 0-101): "Chipnya sama kayak HP seharga hampir Rp15 juta,"
#  f0-102  falling banknotes (Mixkit footage, dark) + glowing mystery chip pops (f3) with light rays and rings
#  f32     two grey "other" flagship phones slide in left/right; f56 price tag "± Rp15 JUTA" swings in
# Local words: Chipnya 3, sama 14, kayak 23, HP 32, seharga 43, hampir 56, Rp15 65, juta 87
from xs import *

N = 102
s = Scene(N); c = s.c
c.g('Footage_Uang')
Lf = s.seq('L_uang', B + 'footage/uang_jatuh_v.mp4', 197)
fz = xform(c, 'UangZoom', Lf); c.set(fz, 'Size', Expr('(1.04+0.0009*time)'))
fd = bc(c, 'UangGelap', fz, gain=0.42, sat=0.8)
img = blur(c, 'UangBlur', fd, 2.5)
img = merge(c, 'VigM', img, vignette(c, strength=0.6, inner=0.4))

CX, CY0 = 0.5, py(690)
FLOAT = '(%s+0.006*sin(time*0.09))' % num(CY0)
CPOS = P(num(CX), FLOAT)
c.g('Sinar_Chip')
img = s.layer(img, 'Rays', 'rays_violet.png', center=CPOS, size='(1.5*%s)' % pop_expr(3, 14), blend='(0.85*%s)' % on(3), apply='Screen')
c.set(img, 'Angle', Expr('(time*0.35)'))
img = ring2d(s, img, 'Cincin_Chip', CPOS, 6, period=26, size=1.3)
c.g('Chip_Misteri')
img = s.layer(img, 'Chip', 'chip_blank.png', center=CPOS, size='(0.95*%s)' % pop_expr(3, 10), blend=on(3))
c.set(img, 'Angle', Expr('(3*sin(time*0.07))'))

for side, x0, x1, ang in (('Kiri', -0.25, 0.19, 9), ('Kanan', 1.25, 0.81, -9)):
    c.g('HP_Lain_' + side)
    L = bc(c, 'GreyDim' + side, s.loader('L_grey' + side, 'thumb_grey.png'), gain=0.85)
    img = place(s, img, 'Grey' + side, L, P(slide(32, 12, x0, x1), num(py(1110))), 1.05, blend=on(32))
    c.set(img, 'Angle', ang)
c.g('Tag_Harga')
img = s.layer(img, 'Tag', 'tag_15jt.png', center=(0.5, py(1150)), size='(0.66*%s)' % pop_expr(56, 10), blend=on(56))
c.set(img, 'Angle', Expr(swing(56, 9, 16)))
img = caps(s, img, 1, [(3, 32), (32, 56), (56, 102)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 1)
