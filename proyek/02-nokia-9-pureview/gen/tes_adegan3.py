# Scene 3 (9.85-13.99 s, 124 fr): "Semuanya 12 MP, jepret barengan, terus digabung jadi satu foto."
# Lens rings pop (5 x 12 MP), flash on "jepret" (fr 54), five tinted photo cards fly out of the lenses into a fan,
# converge (80-98) and become one full-colour photo that grows toward camera.
from common import *
N = 124
S = Scene(N); c = S.c
parts = S.stage()
Lp = S.loader('L_phone', 'phone_back.png'); Lr = S.loader('L_ring', 'ring.png')
PH, PW = 3.0, 3.0 * 900 / 1851
PY, PZ = -0.4, -0.5
phone_dark = bc(c, 'PhoneDark', Lp, gain=0.62, sat=0.9)
lens = [(0.0, 1.243), (-0.215, 0.870), (0.0, 0.998), (0.215, 0.870), (0.0, 0.746)]
pulse = '(%s*%s)' % (clamp01('(time-54)/2'), clamp01('(62-time)/6'))
pp = [plane(c, 'Phone', PW, PH, img=phone_dark)]
for k, (x, y) in enumerate(lens):
    pp.append(plane(c, 'Ring%d' % (k + 1), 0.21, 0.21, pos=(x, y, 0.03), img=Lr,
                    scale=Expr('%s*(1+0.7*%s)' % (pop_expr(6 + 5 * k, 9), pulse))))
ph = xform3d(c, 'PhoneXf', merge3d(c, 'PhoneGrp', pp), pos=(0, PY, PZ))
c.set(ph, 'Transform3DOp.Rotate.Y', Expr(ease_expr([(0, -14), (124, -4)])))
refl = xform3d(c, 'PhoneRefl', plane(c, 'PhoneReflP', PW, PH, img=phone_dark, opacity=0.15), pos=(0, -3.0 - PY, PZ), scale=(1, -1, 1))
c.set(refl, 'Transform3DOp.Rotate.Y', Expr('PhoneXf.Transform3DOp.Rotate.Y'))
CW, CH = 0.75, 1.0
CEN = (0.0, 1.3, 0.6)
cards = []
for k, fn in enumerate(['card_r.png', 'card_g.png', 'card_b.png', 'card_m1.png', 'card_m2.png']):
    Lc = S.loader('L_card%d' % k, fn)
    lx, ly = lens[k]
    fx = [-0.76, -0.38, 0, 0.38, 0.76][k]; fy = [1.9, 2.05, 2.15, 2.05, 1.9][k]; fz = 0.3 + 0.02 * k; fr = [14, 7, 0, -7, -14][k]
    xf = xform3d(c, 'Card%dXf' % k, plane(c, 'Card%d' % k, CW, CH, img=Lc))
    for ax, keys in [('Translate.X', [(54, lx), (72 + 2 * k, fx), (80, fx), (98, CEN[0])]),
                     ('Translate.Y', [(54, ly + PY), (72 + 2 * k, fy), (80, fy), (98, CEN[1])]),
                     ('Translate.Z', [(54, PZ), (72 + 2 * k, fz), (80, fz), (98, CEN[2])]),
                     ('Rotate.Z', [(54, 0), (72 + 2 * k, fr), (80, fr), (98, 0)]),
                     ('Rotate.Y', [(54, 70), (72 + 2 * k, 0)])]:
        c.set(xf, 'Transform3DOp.' + ax, Expr(ease_expr(keys)))
    c.set(xf, 'Transform3DOp.Scale.X', Expr('%s*iif(time<99,1,0)' % pop_expr(54 + k, 10)))
    cards.append(xf)
Lf = S.loader('L_final', 'card_final.png')
fin = xform3d(c, 'FinalXf', plane(c, 'Final', CW, CH, img=Lf), pos=(CEN[0], CEN[1], CEN[2] + 0.1))
c.set(fin, 'Transform3DOp.Scale.X', Expr('%s*(1+0.5*%s)' % (pop_expr(97, 10), ease_expr([(98, 0), (124, 1)]))))
cam = S.camera([[(0, 0.35), (50, 0.2), (78, 0.0), (124, 0.0)], [(0, 0.55), (50, 0.5), (76, 1.1), (124, 1.2)],
                [(0, 3.1), (40, 2.6), (54, 3.0), (76, 9.5), (124, 7.5)]],
               [[(0, 0), (124, 0)], [(0, 0.45), (50, 0.45), (76, 1.2), (124, 1.3)], [(0, PZ), (50, PZ), (76, 0.0), (124, 0.5)]])
sc = merge3d(c, 'Scene', parts + [refl, ph] + cards + [fin, cam])
img = softglow(c, 'Glow', render3d(c, 'Render3D', sc), size=18, gain=0.7, threshold=0.55)
img = merge(c, 'VigM', img, vignette(c, strength=0.55, inner=0.45))
fl = bg(c, 'Flash', W, H, color=(1, 1, 1))
img = merge(c, 'FlashM', img, fl); c.set(img, 'Blend', Expr('0.85*%s*%s' % (clamp01('(time-53)/1'), clamp01('(61-time)/7'))))
fl2 = bg(c, 'Flash2', W, H, color=(1, 0.95, 0.8))
img = merge(c, 'Flash2M', img, fl2); c.set(img, 'Blend', Expr('0.5*%s*%s' % (clamp01('(time-96)/1'), clamp01('(104-time)/7'))))
for nm, s, cen, sz, a, b, col in [('T_12', '5 × 12 MP', (0.5, 0.87), 0.14, 6, 50, (1, 1, 1)),
                                  ('T_jep', 'JEPRET BARENGAN!', (0.5, 0.87), 0.10, 53, 96, (1.0, 0.77, 0.0)),
                                  ('T_1', '5 FOTO JADI 1', (0.5, 0.10), 0.12, 100, 140, (1.0, 0.77, 0.0))]:
    t = text(c, nm, s, W, H, center=cen, size=sz, font='Poppins', style='Black', color=col, shadow=(0.004, -0.006, 6, 0.8))
    c.set(t, 'Size', Expr('%s*%s' % (num(sz), pop_expr(a, 10))))
    img = merge(c, nm + 'M', img, t); c.set(img, 'Blend', Expr(window_expr(a, b, 5)))
c.output(img)
print(S.save('/mnt/project-files/nokia9/tes/tes_adegan3.comp'), 'tools')
