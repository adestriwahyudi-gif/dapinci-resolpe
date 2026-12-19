# a11.py - adegan 11 (VO 33.93-39.23 s, global 1013-1181): "Zoom 10 kali hasilnya masih bagus, dan bisa ditarik sampai 120 kali pakai AI."
#  5x -> 10x (f5-28) still sharp, chip "MASIH BAGUS" (f54); f82-104 push on, f104 digital jump: blocky mosaic while the
#  counter climbs to 120x (f136); f140-158 AI scan pass cleans it up, chip "AI" (f155).
#  Words: Zoom 5, 10 15, kali 28, hasilnya 35, masih 46, bagus 54, dan 69, bisa 74, ditarik 82, sampai 95, 120 104, kali 136, pakai 147, AI 155
from vf import *

N = 169
s = Scene(N); c = s.c
parts = stage(s)
parts.append(cam(s, [(0, (0, 2.2, 8.3)), (169, (0, 2.0, 7.4))], [(0, (0, 2.35, 0)), (169, (0, 2.3, 0))]))
img = finish3d(s, parts, dim=0.5)
Z = '(5*exp(%s*%s))' % (num(math.log(2)), sm('(time-5)/23'))
K = '(1+1.6*%s*%s)' % (cl('(time-82)/22'), cl('(time-82)/22'))           # accelerating push f82-104
ZD = 'iif(time<82,%s,10*exp(%s*%s))' % (Z, num(math.log(12)), sm('(time-82)/54'))
c.g('Foto_Zoom')
z5 = zl(s, 'Z5', 'a10_z5.png', 5, Z)
z10 = zl(s, 'Z10', 'a11_z10.png', 10, Z)
ph = merge(c, 'Z10M', z5, z10); c.set(ph, 'Blend', Expr(cl('(%s-8.3)/1.4' % Z)))
CROWN = 0.556
push = c.add('Transform', 'PushXf', {'Input': Conn(ph), 'Pivot': (0.5, CROWN), 'Size': Expr(K)})
pb = c.add('DirectionalBlur', 'PushBlur', {'Input': Conn(push), 'Type': 3, 'Center': (0.5, CROWN), 'Length': Expr('(0.05*%s)' % cl('(time-86)/18'))})
pix = s.loader('L_pix', 'a11_z120_pix.png'); ai = s.loader('L_ai', 'a11_z120_ai.png')
c.g('Foto_120x_AI')
AIR = sm('(time-140)/18')
p120 = merge(c, 'AiM', pix, ai); c.set(p120, 'Blend', Expr(AIR))
p120 = s.layer(p120, 'AiGrid', 'a11_grid.png', blend='(0.8*%s*%s)' % (cl('(time-138)/4'), cl('(162-time)/6')), apply='Screen')
p120 = s.layer(p120, 'AiScan', 'a11_scan.png', center=P('0.5', '(1-%s)' % cl('(time-140)/18')), blend='(%s*%s)' % (cl('(time-139)/2'), cl('(160-time)/3')), apply='Screen')
ph = merge(c, 'J120M', pb, p120); c.set(ph, 'Blend', Expr(on(104)))
c.g('Kotak_Fokus')
ph = s.layer(ph, 'FocusY', 'focus_y.png', center=(0.5, 0.5), size=0.9, blend='(%s*(1-%s))' % (on(0), cl('(time-82)/6')))
img = viewfinder(s, img, ph)
img = flash(s, img, 104, peak=0.7, d=6)
img = zoom_pill(s, img, ZD)
img = pop(s, img, 'Masih_Bagus', 'Bagus', 'a11_bagus.png', (0.5, py(560)), 54, 74, size=0.95)
img = pop(s, img, 'Badge_AI', 'Ai', 'a11_ai.png', (0.5, py(560)), 155, None, size=0.95)
img = caps_at(s, img, 11, [(5, 35), (35, 69), (69, 147), (147, 169)], 1640)
finish(s, img)
if __name__ == '__main__': save_scene(s, 11)
