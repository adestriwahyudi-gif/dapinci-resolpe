# Shot H (67.9-70.6 s, retimed to the ElevenLabs narration: shock on "sadar" f44): "Dan Bang Jago baru sadar..." - Bang Jago in front of his (quiet) cafe, shocked; snap zoom + shake.
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from lib import *

N = 81


def build():
    c = Comp(N)
    shock = clamp01('(time-41)/3')
    sky = tex_sky(c, 'Sky')
    facade = tex_facade_jago(c, 'Fac')
    facade_d = dof_tex(c, 'FacD', facade, 12, '1')
    pav = tex_pavers(c, 'Pav')
    topi = tex_topiary(c, 'Topi')
    awn = tex_wood(c, 'Awn', 1200, 300, (0.08, 0.08, 0.09), slats=10, vertical=True, dark=0.5)
    jago = char_jago(c, 'Jago', arms='hips',
                     mouth_open=Expr('(%s)*(0.085+0.006*sin(time*0.9))' % shock, 0), smirk=Expr('1-%s' % shock, 1),
                     eyes_open=Expr('0.65 + 0.75*(%s)' % shock), brow_raise=Expr('0.035*(%s)' % shock, 0),
                     head_dy=Expr('0.02*(%s)' % shock, 0), body_dy=Expr('0.004*sin(time*0.3)', 0), res=(1000, 2000))
    o = [plane(c, 'P_Sky', 40, 22, (0, 8, -14), img=sky),
         plane(c, 'P_Facade', 8, 6, (0, 3, -2.0), img=facade_d),
         plane(c, 'P_Awning', 6.5, 0.9, (0, 3.2, -1.6), (-62, 0, 0), awn),
         plane(c, 'P_Pav', 10, 10, (0, 0, 2.0), (-90, 0, 0), pav)]
    for i, x in enumerate((-1.05, 1.05)):
        o.append(plane(c, 'P_Topi%d' % i, 0.6, 1.2, (x, 0.6, -1.7), img=topi))
    o.append(plane(c, 'P_Jago', 1.0, 2.0, (0.0, 1.0, 0.0), img=jago))
    cam = camera(c, 'Cam', 12.7, (0, 1.6, 2.6), (0, 1.45, 0))
    shake = '0.012*(%s)*sin(time*2.7)*exp(-max(time-43,0)/14)' % shock
    c.set(cam, 'Transform3DOp.Translate.X', Expr(shake, 0))
    c.set(cam, 'Transform3DOp.Translate.Y', Anim([(0, 1.60), (40, 1.60), (45, 1.58), (N - 1, 1.57)], 'linear'))
    c.set(cam, 'Transform3DOp.Translate.Z', Anim([(0, 2.75), (40, 2.5), (45, 1.15), (N - 1, 1.05)], 'linear'))
    c.set(cam, 'Transform3DOp.Target.Y', Anim([(0, 1.45), (40, 1.46), (45, 1.52), (N - 1, 1.53)], 'linear'))
    o.append(cam)
    r = render3d(c, 'Render', merge3d(c, 'Scene', o))
    # snap-zoom streak
    zb = c.add('DirectionalBlur', 'Snap', {'Input': Conn(r), 'Type': 3, 'Length': Expr('0.06*%s' % window_expr(39, 46, 2), 0)})
    g = bloom(c, zb)
    vig = vignette(c, 0.36)
    c.output(merge(c, 'VigM', g, vig))
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_h.comp'), len(c.tools), 'tools')
