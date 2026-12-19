# Shot B (11.4-23.3 s, retimed to the ElevenLabs narration): Kafe Jago exterior. wide -> push to Jago laughing -> close-up talking -> pull back to promo banner + queue
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from lib import *

N = 356


def build():
    c = Comp(N)
    laugh = window_expr(68, 127, 5)   # "langsung tertawa" f71-98
    talk = window_expr(132, 228, 4)   # quote "Siapa ... kopi?" f135-226
    sky = tex_sky(c, 'Sky')
    facade = tex_facade_jago(c, 'Fac')
    # background blur during the close-up
    facade_d = dof_tex(c, 'FacD', facade, 14, window_expr(66, 240, 14))
    pav = tex_pavers(c, 'Pav')
    road = tex_wood(c, 'Road', 1200, 600, (0.22, 0.22, 0.24), grain=True)
    banner = tex_banner(c, 'Ban')
    topi = tex_topiary(c, 'Topi')
    awn = tex_wood(c, 'Awn', 1200, 300, (0.08, 0.08, 0.09), slats=10, vertical=True, dark=0.5)
    jago = char_jago(c, 'Jago', arms='folded',
                     mouth_open=Expr('(%s)*0.085*(0.75+0.25*sin(time*1.25)) + (%s)*0.06*abs(sin(time*0.85))' % (laugh, talk), 0),
                     smirk=Expr('1-max(%s,%s)' % (laugh, talk), 1),
                     eyes_open=Expr('0.65 - 0.5*(%s) + 0.2*(%s)' % (laugh, talk)),
                     brow_raise=Expr('0.012*(%s)' % talk, 0),
                     head_dy=Expr('(%s)*0.014*abs(sin(time*0.62))' % laugh, 0),
                     head_rot=Expr('(%s)*(-5) + (%s)*2.5*sin(time*0.21)' % (laugh, talk), 0),
                     body_dy=Expr('(%s)*0.008*abs(sin(time*0.62)) + 0.004*sin(time*0.1)' % laugh, 0),
                     res=(1000, 2000))
    shirts = [(0.25, 0.45, 0.80), (0.85, 0.55, 0.20), (0.45, 0.65, 0.35), (0.70, 0.35, 0.60)]
    hairs = [HAIR, (0.35, 0.22, 0.12), HAIR, (0.12, 0.10, 0.10)]
    custs = [char_customer(c, 'Cust%d' % i, shirt=shirts[i], hair_col=hairs[i], hair='short' if i % 2 == 0 else 'long',
                           mouth='smile' if i != 1 else 'flat') for i in range(4)]
    o = []
    o.append(plane(c, 'P_Sky', 40, 22, (0, 8, -14), img=sky))
    o.append(plane(c, 'P_Facade', 8, 6, (0, 3, -2.0), img=facade_d))
    o.append(plane(c, 'P_Awning', 6.5, 0.9, (0, 3.2, -1.6), (-62, 0, 0), awn))
    o.append(plane(c, 'P_Pav', 10, 10, (0, 0, 2.0), (-90, 0, 0), pav))
    o.append(plane(c, 'P_Road', 14, 6, (0, -0.02, 9.5), (-90, 0, 0), road))
    for i, x in enumerate((-1.05, 1.05)):
        o.append(plane(c, 'P_Topi%d' % i, 0.6, 1.2, (x, 0.6, -1.7), img=topi))
    ban = plane(c, 'P_Banner', 3.0, 1.2, (2.35, 2.45, -1.95), img=banner)
    c.set(ban, 'Transform3DOp.Pivot.Y', 0.6)
    c.set(ban, 'Transform3DOp.ScaleLock', 0)
    c.set(ban, 'Transform3DOp.Scale.Y', Expr(pop_expr(290, 14), 0))
    o.append(ban)
    o.append(plane(c, 'P_Jago', 1.0, 2.0, (-0.6, 1.0, 0.0), img=jago))
    for i, cu in enumerate(custs):
        sc = 0.88 + 0.06 * (i % 2)
        p = plane(c, 'P_Cust%d' % i, 1.0, 2.0, (1.25 + i * 0.55, sc, -0.9 + i * 0.35), img=cu, scale=sc)
        c.set(p, 'Transform3DOp.Translate.Y', Expr('%s + 0.01*abs(sin(time*0.09+%d))' % (num(sc), i), sc))
        o.append(p)
    cam = camera(c, 'Cam', 12.7, (0, 2.2, 6.0), (0, 2.6, -2))
    kp = {'X': [(0, 0.0), (62, -0.45), (78, -0.6), (228, -0.62), (355, 1.3)],
          'Y': [(0, 2.2), (62, 1.66), (78, 1.62), (228, 1.60), (355, 2.0)],
          'Z': [(0, 6.0), (62, 2.4), (78, 1.10), (228, 0.98), (355, 4.6)]}
    kt = {'X': [(0, 0.0), (62, -0.55), (78, -0.6), (228, -0.60), (355, 1.6)],
          'Y': [(0, 2.6), (62, 1.45), (78, 1.56), (228, 1.56), (355, 1.8)],
          'Z': [(0, -2.0), (62, 0.0), (78, 0.0), (228, 0.0), (355, -1.0)]}
    for ax in 'XYZ':
        c.set(cam, 'Transform3DOp.Translate.' + ax, Anim(kp[ax]))
        c.set(cam, 'Transform3DOp.Target.' + ax, Anim(kt[ax]))
    o.append(cam)
    r = render3d(c, 'Render', merge3d(c, 'Scene', o))
    g = bloom(c, r)
    vig = vignette(c, 0.30)
    g = merge(c, 'VigM', g, vig)
    c.output(g)
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_b.comp'), len(c.tools), 'tools')
