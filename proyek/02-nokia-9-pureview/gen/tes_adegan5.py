# Scene 5 (18.12-22.73 s, 138 fr): "Udah jepret, fokus sama blur latarnya masih bisa kamu atur ulang. Gokil, kan?"
from common import *
N = 138; S = Scene(N); c = S.c
parts = S.stage()
CY = 1.3; CZ = 0.6
rot = {'Rotate.Y': [(0, -8), (138, 6)]}
base = S.card('FishBg', 'fish_bg.png', 1.2, 1.6, pos=(0, CY, CZ), keys=rot, scale=pop_expr(0, 8))
top = S.card('FishFace', 'fish_face.png', 1.2, 1.6, pos=(0, CY, CZ + 0.005), keys=rot, scale=pop_expr(0, 8))
c.set('FishFace', 'MtlStdInputs.Diffuse.Opacity', Expr(ease_expr([(60, 0), (78, 1)])))
ch = S.card('Cross', 'crosshair.png', 0.32, 0.32, keys={'Translate.X': [(30, -0.33), (40, -0.33), (60, 0.056)], 'Translate.Y': [(30, CY + 0.5), (40, CY + 0.5), (60, CY + 0.152)],
            'Translate.Z': [(0, CZ + 0.02)], 'Rotate.Y': [(0, -8), (138, 6)]}, scale='%s*(1+0.25*%s)' % (pop_expr(30, 8), '(%s*%s)' % (clamp01('(time-60)/3'), clamp01('(70-time)/6'))))
cam = S.camera([[(0, 0.25), (138, -0.1)], [(0, 1.2), (138, 1.15)], [(0, 7.9), (138, 7.4)]], [[(0, 0), (138, 0)], [(0, 1.15), (138, 1.15)], [(0, CZ), (138, CZ)]])
knob = 'Point(0.775-0.55*%s, 0.2)' % ease_expr([(62, 0), (92, 1)])
S.finish2(parts + [base, top, ch, cam],
          [('i', 'C_fokus', 'chip_fokus.png', (0.5, 0.9), 1.0, 26, 150),
           ('i', 'Track', 'slider_track.png', (0.5, 0.2), 1.0, 40, 150),
           ('i', 'Knob', 'slider_knob.png', knob, 1.0, 42, 150),
           ('t', 'T_f18', 'f/1.8', (0.09, 0.2), 0.065, 40, 150, (1, 1, 1)),
           ('t', 'T_f16', 'f/16', (0.91, 0.2), 0.065, 40, 150, (1, 1, 1)),
           ('i', 'C_gokil', 'chip_gokil.png', (0.5, 0.09), 1.0, 106, 150)],
          flashes=[(19, 0.8, (1, 1, 1))])
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan5.comp'))
