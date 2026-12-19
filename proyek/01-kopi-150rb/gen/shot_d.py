# Shot D (28.3-37.4 s, retimed to the ElevenLabs narration): Bang Jago inside Kedai Senja sneers "Menu konyolmu gagal total!"; Bu Rina calmly turns the POS monitor
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from sets import *

N = 274


def build():
    c = Comp(N)
    talk = window_expr(88, 164, 4)   # "Menu konyolmu gagal total!" f90-163
    jago = char_jago(c, 'Jago', arms='point',
                     mouth_open=Expr('(%s)*0.065*abs(sin(time*0.95))' % talk, 0), smirk=Expr('1-%s' % talk, 1),
                     eyes_open=Expr('0.6+0.25*(%s)' % talk), brow_raise=Expr('-0.01*(%s)' % talk, 0),
                     head_rot=Expr('(%s)*3*sin(time*0.25) - 3' % talk, 0), body_dy=Expr('0.004*sin(time*0.1)', 0), res=(900, 1800))
    # monitor group rotates from facing Rina (180) to facing camera (0) on "memutar layar kasirnya" (f230-269)
    mon_front = tex_monitor(c, 'Mon')
    mon_back = tex_shadow_blob(c, 'MonBack', 300, 260, alpha=1.0, soft=2)
    pf = plane(c, 'P_MonF', 0.62, 0.523, (0, 0, 0.004), img=mon_front)
    pb = plane(c, 'P_MonB', 0.58, 0.45, (0, 0.02, -0.004), (0, 180, 0), color=(0.25, 0.25, 0.27), img=mon_back)
    mon = merge3d(c, 'MonGrp', [pf, pb], pos=(0.0, 1.215, -1.28))
    c.set(mon, 'Transform3DOp.Rotate.Y', Expr(ease_expr([(222, 180), (252, 0)]), 180))
    rina_kw = dict(mouth='smile', arms='reach', arm_r_rot=Expr(ease_expr([(200, 35), (222, 0), (252, -8), (271, 30)]), 30),
                   head_rot=Expr('2*sin(time*0.05)', 0), body_dy=Expr('0.005*sin(time*0.11)', 0), res=(700, 1400))
    jp = plane(c, 'P_Jago', 1.0, 2.0, (-0.62, 1.0, -0.25), img=jago)
    o = kedai_set(c, board_kw={'sold_expr': '3'}, rina_kw=rina_kw, rina_pos=(0.32, 1.0, -1.75), pos_monitor=True,
                  extras=[mon, jp], board_blur=(6, window_expr(178, 400, 20)), wall_blur=(5, '1'))
    cam = camera(c, 'Cam', 12.7, (-0.1, 1.65, 2.6), (-0.1, 1.45, -1.2))
    cam_anim(c, cam,
             {'X': [(0, -0.15), (176, -0.05), (226, 0.0), (273, 0.0)], 'Y': [(0, 1.70), (176, 1.60), (226, 1.38), (273, 1.30)],
              'Z': [(0, 2.7), (176, 2.1), (226, 0.45), (273, 0.10)]},
             {'X': [(0, -0.15), (176, -0.05), (226, 0.0), (273, 0.0)], 'Y': [(0, 1.55), (176, 1.45), (226, 1.24), (273, 1.22)],
              'Z': [(0, -1.2), (176, -1.2), (226, -1.28), (273, -1.28)]})
    o.append(cam)
    r = render3d(c, 'Render', merge3d(c, 'Scene', o))
    c.output(post(c, r))
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_d.comp'), len(c.tools), 'tools')
