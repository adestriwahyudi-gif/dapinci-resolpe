# tes_body.py - check of the 3D phone body (front/back/sides) before building the scenes
from k2d import *
HPM = HP(79, 144, 8.6, 8, 'mp_front.png', 'mp_back.png', 'mp_frame.png', 'mp_side_l.png', 'mp_side_r.png', 'mp_top.png', 'mp_bottom.png')
s = Scene(150); c = s.c
c.g('Latar'); bgc = bg(c, 'Paper', W, H, color=(0.93, 0.925, 0.9))
b = body(s, HPM, 'HP')
c.g('HP')
xf = move(s, b, rot=(0, [(0, -25), (149, 335)], 0), name='HPGerak')
cm = cam(s, [(0, (0, 0, 9.5))], [(0, (0, 0, 0))])
img = render(s, 'R3D', [xf], cm, grp='Render_3D')
img = merge(c, 'Komp', bgc, img)
finish(s, img)
print(s.save(B + 'tes/tes_body.comp'))
