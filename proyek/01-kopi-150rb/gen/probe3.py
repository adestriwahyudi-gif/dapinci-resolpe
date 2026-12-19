import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from lib import *

def build():
    c = Comp(60)
    base = bg(c, 'BG', W, H, (0.25, 0.27, 0.30))
    T = []
    T.append(text(c, 'T_iif', 'X', W, H, (0.5, 0.95), 0.045, expr='Text(iif(time<30,"IIF-A","IIF-B"))'))
    T.append(text(c, 'T_fmt', 'X', W, H, (0.5, 0.90), 0.045, expr='Text(string.format("FMT %04d", floor(time*3)))'))
    T.append(text(c, 'T_cat', 'X', W, H, (0.5, 0.85), 0.045, expr='Text("CAT " .. floor(time))'))
    T.append(text(c, 'T_num', 'X', W, H, (0.5, 0.80), 0.045, expr='Text(floor(time))'))
    T.append(text(c, 'T_mod', 'X', W, H, (0.5, 0.75), 0.045, expr='Text("MOD " .. (time % 7))'))
    T.append(text(c, 'T_pt', 'PT', W, H, (0.2, 0.70), 0.045))
    c.set(T[-1], 'Center', Expr('Point(0.2+time/100, 0.70)', (0.2, 0.7)))
    T.append(text(c, 'T_anim', 'ANIM', W, H, (0.5, 0.64), 0.03))
    c.set(T[-1], 'Size', Anim([(0, 0.03), (59, 0.08)], 'ease'))
    band = srender(c, 'BandR', rect(c, 'Band', 0, (0.56 - 0.5) * 16 / 9.0, 1.0, 0.12, (0.85, 0.85, 0.85)), W, H)
    T.append(band)
    T.append(text(c, 'T_sh', 'SHADOW Poppins', W, H, (0.5, 0.56), 0.06, shadow=(0.0, -0.004, 6, 0.75)))
    T.append(text(c, 'T_left', 'LEFT', W, H, (0.1, 0.50), 0.04, anchor=-1))
    T.append(text(c, 'T_right', 'RIGHT', W, H, (0.9, 0.50), 0.04, anchor=1))
    T.append(text(c, 'T_seg', 'Segoe Script 150.000', W, H, (0.5, 0.46), 0.04, 'Segoe Script', 'Regular'))
    T.append(text(c, 'T_lm', 'LEMON MILK KAFE JAGO', W, H, (0.5, 0.42), 0.04, 'LEMON MILK', 'Regular'))
    # shapes row (shape y units: (v-0.5)*16/9)
    Y = lambda v: (v - 0.5) * 16 / 9.0
    s = []
    s.append(poly(c, 'Tri', [(-0.40, Y(0.33)), (-0.30, Y(0.33)), (-0.35, Y(0.38))], (1, 0.5, 0.1)))
    s.append(rect(c, 'R05', -0.15, Y(0.355), 0.2, 0.08, (0.2, 0.8, 0.3), radius=0.5))
    s.append(rect(c, 'R005', 0.10, Y(0.355), 0.2, 0.08, (0.2, 0.5, 0.9), radius=0.05))
    s.append(ell(c, 'Arc', 0.35, Y(0.355), 0.12, 0.08, (1, 1, 1), border=0.01, write=(0.5, 0.5)))
    s.append(line(c, 'Ln', -0.45, Y(0.30), 0.45, Y(0.28), 0.01, (1, 1, 0)))
    T.append(srender(c, 'ShapesR', smerge(c, 'Shapes', s), W, H))
    cur = base
    for k, t in enumerate(T):
        cur = merge(c, 'M%d' % k, cur, t)
    # 3D tests: cube, sphere, cylinder + lights, software vs OpenGL renderer
    o = []
    for i, (fu, x) in enumerate((('SurfaceCubeInputs', -1.3), ('SurfaceSphereInputs', 0), ('SurfaceCylinderInputs', 1.3))):
        o.append(c.add('Shape3D', 'Sh_%d' % i, {'Shape': FuID(fu), 'Transform3DOp.Translate.X': x, 'Transform3DOp.Rotate.Y': 30, 'Transform3DOp.Rotate.X': 20,
                                                'MtlStdInputs.Diffuse.Color.Red': 0.9, 'MtlStdInputs.Diffuse.Color.Green': 0.4, 'MtlStdInputs.Diffuse.Color.Blue': 0.2}))
    o.append(c.add('LightDirectional', 'LDir', {'Transform3DOp.Rotate.X': -40, 'Transform3DOp.Rotate.Y': 35}))
    o.append(c.add('LightAmbient', 'LAmb', {}))
    o.append(camera(c, 'Cam3', 20, (0, 0, 7), (0, 0, 0)))
    sc = merge3d(c, 'Sc', o)
    r_sw = render3d(c, 'R_SW', sc, 1080, 540, lighting=True, shadows=True)
    r_gl = c.add('Renderer3D', 'R_GL', dict(gen_common(c, 1080, 540), **{'SceneInput': Conn(sc), 'RendererType': FuID('RendererOpenGL')}))
    cur = merge(c, 'M3D1', cur, r_sw, center=(0.5, 0.20), size=0.5)
    cur = merge(c, 'M3D2', cur, r_gl, center=(0.5, 0.07), size=0.5)
    c.output(cur)
    return c

if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/probe3.comp'))
