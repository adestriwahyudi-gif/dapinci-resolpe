# Shot I (70.6-75 s, retimed to the ElevenLabs narration): "...jebakan itu sudah bekerja sejak hari pertama." - wide shot of a busy Kedai Senja, camera pulls back.
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from sets import *

N = 132


def build():
    c = Comp(N)
    board_kw = {'sold_expr': '3', 'item_sold': ['1214', '386', '412', '297']}
    rina_kw = dict(mouth='smile', arms='counter', head_rot=Expr('3*sin(time*0.08)', 0), body_dy=Expr('0.004*sin(time*0.1)', 0))
    shirts = [(0.25, 0.45, 0.80), (0.85, 0.55, 0.20), (0.45, 0.65, 0.35), (0.70, 0.35, 0.60), (0.20, 0.60, 0.65)]
    hairs = [HAIR, (0.35, 0.22, 0.12), HAIR, (0.12, 0.10, 0.10), (0.30, 0.18, 0.10)]
    customers = []
    for i, (x, z) in enumerate([(-1.05, -0.35), (-0.45, 0.05), (0.40, -0.20), (1.00, 0.15), (0.0, 0.55)]):
        kw = dict(shirt=shirts[i], hair_col=hairs[i], hair='short' if i % 2 == 0 else 'long', mouth='smile')
        customers.append((kw, (x, 0, z), 0.90 + 0.04 * (i % 3)))
    o = kedai_set(c, board_kw=board_kw, rina_kw=rina_kw, customers=customers)
    cam = camera(c, 'Cam', 12.7, (0, 2.1, 2.6), (0, 1.75, -2.0))
    cam_anim(c, cam, {'X': [(0, 0.0), (N - 1, 0.0)], 'Y': [(0, 2.05), (N - 1, 2.25)], 'Z': [(0, 2.6), (N - 1, 4.4)]},
             {'X': [(0, 0.0), (N - 1, 0.0)], 'Y': [(0, 1.80), (N - 1, 1.85)], 'Z': [(0, -2.0), (N - 1, -2.0)]})
    o.append(cam)
    r = render3d(c, 'Render', merge3d(c, 'Scene', o))
    c.output(post(c, r))
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_i.comp'), len(c.tools), 'tools')
