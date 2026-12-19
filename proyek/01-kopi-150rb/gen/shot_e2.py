# Shot E2 (41.3-47.8 s, retimed to the ElevenLabs narration): "Rahasianya ada di kopi 25 ribu di sebelahnya. Kopi itu terjual lebih dari seribu gelas."
# Close on the board: 150.000 gets a red strike, camera drops to "Kopi Susu Senja 25.000" (row glows), its TERJUAL
# counter rolls 0 -> 1214 while the camera pushes in; badge "1.214 GELAS" pops.
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from sets import *

N = 196
BZ = -2.46  # board plane z


def build():
    c = Comp(N)
    cnt = '(1-(1-min(max((time-116)/64,0),1))^3)'   # "Kopi itu terjual ... seribu gelas" f114-193
    sold0 = 'floor(1214*%s+0.5)' % cnt
    board_kw = {'sold_expr': '3', 'price_strike_expr': clamp01('(time-10)/9'),
                'item_sold': [sold0, '386', '412', '297'], 'highlight_row': (0, window_expr(50, 999, 10))}
    o = kedai_set(c, board_kw=board_kw, rina_kw=None, wall_blur=(5, '1'))
    # camera: (x, y, distance-from-board) ; target sits on the board plane
    keys = [(0, 0.07, 2.72, 1.30), (26, 0.07, 2.70, 1.22), (52, 0.05, 2.42, 2.35), (90, 0.30, 2.43, 1.65), (195, 0.50, 2.43, 1.02)]
    kp = {'X': [(f, x) for f, x, y, d in keys], 'Y': [(f, y) for f, x, y, d in keys], 'Z': [(f, BZ + d) for f, x, y, d in keys]}
    kt = {'X': [(f, x) for f, x, y, d in keys], 'Y': [(f, y) for f, x, y, d in keys], 'Z': [(f, BZ) for f, x, y, d in keys]}
    cam = camera(c, 'Cam', 12.7, (0.07, 2.72, BZ + 1.3), (0.07, 2.72, BZ))
    cam_anim(c, cam, kp, kt)
    o.append(cam)
    r = render3d(c, 'Render', merge3d(c, 'Scene', o))
    g = post(c, r)
    b = badge(c, 'Gelas', '1.214 GELAS', (0.5, 0.42), 165, N + 20, w=0.46, h=0.08, size=0.054)
    c.output(merge(c, 'BadgeM', g, b))
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_e2.comp'), len(c.tools), 'tools')
