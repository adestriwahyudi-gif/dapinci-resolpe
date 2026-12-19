# Shot C (23.3-28.3 s, retimed to the ElevenLabs narration): "Sebulan berlalu" calendar days flip 1->30, whip to board: TERJUAL 0001 -> 0003
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from sets import *

N = 151


def build():
    c = Comp(N)
    day = 'min(30, 1 + floor(max(time-5,0)/1.35))'   # "Sebulan berlalu" f11-38: day 30 at f44
    sold = 'iif(time<112,1,iif(time<122,2,3))'       # "cuma laku tiga gelas" f110-146
    cal = tex_calendar(c, 'Cal', day)
    calp = plane(c, 'P_Cal', 0.55, 0.707, (-1.0, 2.1, -2.47), img=cal)
    c.set(calp, 'Transform3DOp.Rotate.X', Expr('iif(time<5 or time>45, 0, 4*abs(sin(time*1.31)))', 0))
    o = kedai_set(c, board_kw={'sold_expr': sold}, rina_kw=None, extras=[calp])
    cam = camera(c, 'Cam', 12.7, (-1.0, 2.1, -1.55), (-1.0, 2.1, -2.47))
    cam_anim(c, cam,
             {'X': [(0, -1.02), (44, -0.96), (58, 0.25), (150, 0.33)], 'Y': [(0, 2.12), (44, 2.10), (58, 2.70), (150, 2.70)],
              'Z': [(0, -1.45), (44, -1.62), (58, -1.20), (150, -1.30)]},
             {'X': [(0, -1.02), (44, -0.96), (58, 0.25), (150, 0.33)], 'Y': [(0, 2.12), (44, 2.10), (58, 2.70), (150, 2.70)],
              'Z': [(0, -2.47), (44, -2.47), (58, -2.47), (150, -2.47)]})
    o.append(cam)
    r = render3d(c, 'Render', merge3d(c, 'Scene', o))
    # whip-pan motion streak between the two framings
    wb = c.add('DirectionalBlur', 'Whip', {'Input': Conn(r), 'Type': 0, 'Angle': 20, 'Length': Expr('0.09*%s' % window_expr(46, 57, 5), 0)})
    g = post(c, wb)
    c.output(g)
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_c.comp'), len(c.tools), 'tools')
