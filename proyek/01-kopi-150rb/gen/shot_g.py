# Shot G (62.4-67.9 s, retimed to the ElevenLabs narration): "Menu termahal tidak dibuat untuk dijual, tapi untuk membuat menu lain terlihat murah."
# Back in Kedai Senja: a customer points up at "Kopi Susu Senja 25.000" (row glows), Bu Rina smiles; badge "TERLIHAT MURAH".
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from sets import *

N = 165


def build():
    c = Comp(N)
    board_kw = {'sold_expr': '3', 'item_sold': ['1214', '386', '412', '297'], 'highlight_row': (0, window_expr(120, 999, 10))}
    rina_kw = dict(mouth='smile', arms='counter', head_rot=Expr('3*sin(time*0.06)', 0), body_dy=Expr('0.004*sin(time*0.1)', 0), res=(600, 1200))
    cust = char_customer(c, 'Pointer', shirt=(0.85, 0.55, 0.20), hair_col=(0.35, 0.22, 0.12), arms='point', hair='long', res=(600, 1200))
    cp = plane(c, 'P_Pointer', 1.0, 2.0, (-0.78, 0.95, -0.35), img=cust, scale=0.95)
    # arm "jab" towards the board: tiny bob on Y
    c.set(cp, 'Transform3DOp.Translate.Y', Expr('0.95 + 0.012*abs(sin(time*0.16))', 0.95))
    o = kedai_set(c, board_kw=board_kw, rina_kw=rina_kw, rina_pos=(0.30, 1.0, -1.75), extras=[cp], wall_blur=(4, '1'))
    cam = camera(c, 'Cam', 12.7, (-0.25, 1.75, 2.1), (0.0, 2.05, -2.4))
    cam_anim(c, cam,
             {'X': [(0, -0.30), (N - 1, -0.12)], 'Y': [(0, 1.75), (N - 1, 1.85)], 'Z': [(0, 2.25), (N - 1, 1.45)]},
             {'X': [(0, 0.0), (N - 1, 0.05)], 'Y': [(0, 2.05), (N - 1, 2.20)], 'Z': [(0, -2.4), (N - 1, -2.4)]})
    o.append(cam)
    r = render3d(c, 'Render', merge3d(c, 'Scene', o))
    g = post(c, r)
    b = badge(c, 'Murah', 'TERLIHAT MURAH', (0.5, 0.42), 135, N + 20, w=0.54, h=0.08, size=0.050)
    c.output(merge(c, 'BadgeM', g, b))
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_g.comp'), len(c.tools), 'tools')
