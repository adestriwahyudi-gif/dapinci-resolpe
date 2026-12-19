# a20.py - adegan 20 (VO 77.80-79.98 s, global 2329-2401): "versi paling tinggi dari seri 17T."
#  bright stage, giant "17T" behind; series steps: 17T (grey, low) and 17T Pro (gold, high, f17) with the phone on top,
#  crown (f21) + chip "TERTINGGI" (f24). Words: versi 5, paling 13, tinggi 21, dari 29, seri 37, 17T 47
from xs import *

N = 73
s = Scene(N); c = s.c
parts = stage(s, wall='wall_bright.png', beam=0.9)
parts.append(cam(s, [(0, (0, 2.3, 8.8)), (73, (0.2, 2.2, 8.2))], [(0, (0, 2.4, 0)), (73, (0.1, 2.35, 0))]))
img = finish3d(s, parts, dim=0.9)
c.g('Teks_17T_Raksasa')
img = s.layer(img, 'Big17T', 'a20_17t_big.png', center=P('(0.5+0.01*sin(time*0.05))', num(py(760))), size='(1.15+0.002*time)', blend='(0.16*%s)' % cl('time/8'))
img = pop(s, img, 'Tangga_17T', 'Step17', 'a20_step_17t.png', (0.3, py(1200)), 9, None, size=1.0)
img = pop(s, img, 'HP_17T', 'Ph17', 'thumb_dark.png', (0.3, py(885)), 11, None, size=0.7)
img = pop(s, img, 'Tangga_17T_Pro', 'StepPro', 'a20_step_pro.png', (0.7, py(1130)), 15, None, size=1.0)
img = pop(s, img, 'HP_17T_Pro', 'PhPro', 'thumb_violet.png', (0.7, py(703)), 17, None, size=0.85)
c.g('HP_17T_Pro')
img = s.layer(img, 'ProGlow', 'glow_warm.png', center=(0.7, py(703)), size='(4.0+0.3*sin(time*0.4))', blend='(0.5*%s)' % sm('(time-17)/8'), apply='Screen')
img = pop(s, img, 'Mahkota', 'Crown', 'crown.png', (0.7, py(350)), 21, None, size=0.42)
img = pop(s, img, 'Chip_Tertinggi', 'Top', 'a20_tinggi.png', (0.7, py(200)), 24, None, size=0.72)
img = caps(s, img, 20, [(5, 37), (37, 73)])
finish(s, img)
if __name__ == '__main__': save_scene(s, 20)
