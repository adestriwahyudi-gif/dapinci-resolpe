# Shot F, 2D version (47.8-62.4 s): the explainer stage built WITHOUT Renderer3D. The 3D version stalled Resolve's
# render (f1 and f2, >7 min on one frame), so the stage is painted on one 3000x3000 canvas (world units, 600 px each)
# and the "camera" is a 2D pan (Transform) + zoom (Merge size). Same props, framings and narration timing as shot_f.py.
#  f0-107   "Dalam psikologi bisnis, ini disebut efek jangkar." neon sign flickers on (f52-64), anchor slams down (f96)
#  f108-221 "Otak kita memakai angka pertama ... sebagai patokan." brain rises (f112-128), badge + bubble (f144/150),
#           chain to the anchor on "sebagai patokan" (f190-206)
#  f222-437 "Tanpa pembanding ... mahal. Setelah melihat 150 ribu ... murah." tube 25.000 (f262), meter -> MAHAL (f300-322),
#           tube 150.000 (f352), marker -> MURAH (f404-428)
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from stage import *
from shot_f import CAM1, CAM3, K, PROP_Z, screen, meter2d, label2d

# f2d review: the brain was cut at the left edge with shot_f's CAM2 (-0.50, 1.60, 3.7) -> pull back a little
CAM2 = (-0.52, 1.62, 4.1)

N = 438
PPU = 600                  # canvas pixels per world unit
X0, Y0 = -1.7, -0.45       # world coords of the canvas bottom-left corner
CW = CH = 3000             # canvas = 5 x 5 world units
XC, YC = X0 + CW / 2.0 / PPU, Y0 + CH / 2.0 / PPU   # canvas centre in world units (0.8, 2.05)


def U(x):
    return (x - X0) * PPU / float(CW)


def V(y):
    return (y - Y0) * PPU / float(CH)


def fit(px_w, tex_w):
    """Merge size that shows a tex_w-pixel-wide texture px_w canvas pixels wide (Merge keeps pixel scale)"""
    return px_w / float(tex_w)


def ease_out(t0, dur):
    return '(1-(1-min(max((time-%s)/%s,0),1))^3)' % (num(t0), num(dur))


def grow_from(c, name, img, axis, e):
    """scale an image along one axis by expression e (0..1) keeping its left (axis X) / bottom (axis Y) edge fixed"""
    i = {'Input': Conn(img), 'UseSizeAndAspect': 0, 'XSize': 1.0, 'YSize': 1.0}
    if axis == 'X':
        i['XSize'] = Expr(e, 0)
        i['Center'] = Expr('Point(0.5*(%s), 0.5)' % e, (0.0, 0.5))
    else:
        i['YSize'] = Expr(e, 0)
        i['Center'] = Expr('Point(0.5, 0.5*(%s))' % e, (0.5, 0.0))
    return c.add('Transform', name, i)


def squash(c, name, img, ys):
    return c.add('Transform', name, {'Input': Conn(img), 'UseSizeAndAspect': 0, 'XSize': 1.0, 'YSize': ys})


def fade(c, name, img, w, h, e):
    return merge(c, name, bg(c, name + 'Clr', w, h, (0, 0, 0), alpha=0.0), img, blend=Expr(e, 0))


def bubble2d(c, P, s, center, t_in, t_out, th=0.007):
    """thought bubble with ONE outer outline: ink ellipses (grown by th) under the white puffs"""
    puffs = [(0, 0, 0.36, 0.17), (-0.13, 0.02, 0.16, 0.14), (0.13, 0.03, 0.17, 0.15), (0.0, 0.06, 0.20, 0.13),
             (-0.12, -0.11, 0.05, 0.04), (-0.16, -0.16, 0.03, 0.025)]
    ink = [ell(c, P + 'K%d' % i, x, y, ww + 2 * th, hh + 2 * th, INK) for i, (x, y, ww, hh) in enumerate(puffs)]
    fill = [ell(c, P + 'Pf%d' % i, x, y, ww, hh, (1, 1, 1)) for i, (x, y, ww, hh) in enumerate(puffs)]
    r = srender(c, P + 'R', smerge(c, P + 'S', ink + fill), W, H)
    t = text(c, P + 'T', s, W, H, (0.5, 0.5 + 0.02 * W / H), 0.075, 'Poppins', 'ExtraBold', RED)
    g = merge(c, P + 'M', r, t)
    size_e = '(%s)*%s' % (pop_expr(t_in, 12), clamp01('(%s-time)/6' % num(t_out)))
    return xform(c, P + 'X', g, center=center, size=Expr(size_e, 0))


def build(overlays=True):
    c = Comp(N)
    cv = bg(c, 'Canvas', CW, CH, (0.03, 0.02, 0.03))
    # ---------------- set: back floor, curtain, valance, neon sign
    fb = tex_wood(c, 'FloorB', CW, 360, (0.50, 0.30, 0.16), slats=5, vertical=False, dark=0.6)
    fb = merge(c, 'FloorBShM', fb, bg(c, 'FloorBSh', CW, 360, grad=[(0, (0, 0, 0, 0.05)), (1, (0, 0, 0, 0.60))],
                                     start=(0.5, 0.0), end=(0.5, 1.0)))
    cv = merge(c, 'FloorBM', cv, fb, center=(0.5, V(0.30)))
    curt = tex_curtain(c, 'Curt', w=CW, h=2340, folds=7)
    cv = merge(c, 'CurtM', cv, curt, center=(0.5, V(0.58 + 1.95)))
    val = tex_valance(c, 'Val', w=CW, h=420)
    cv = merge(c, 'ValM', cv, val, center=(0.5, V(4.20)))
    on = 'iif(time<52,0,iif(time<55,1,iif(time<58,0.25,iif(time<62,1,iif(time<64,0.4,1)))))'
    sign = tex_neon_sign(c, 'Neon', on_expr=on)
    cv = merge(c, 'SignM', cv, sign, center=(U(0.0), V(3.05)), size=fit(960, 1600), blend=Expr(clamp01('(144-time)/8'), 1))
    # ---------------- spotlight cones (behind the props) ; pools come after the front floor
    spot = tex_spot(c, 'Spot')
    pool = squash(c, 'PoolSq', tex_pool(c, 'Pool', 800, 800), 0.22)
    beams = [(0.0, window_expr(8, 290, 10)), (-1.05, window_expr(112, 999, 10)), (1.95, window_expr(232, 999, 10))]
    for i, (x, win) in enumerate(beams):
        cv = merge(c, 'ConeM%d' % i, cv, fade(c, 'SpotF%d' % i, spot, 600, 1400, win), center=(U(x), V(2.60)), size=fit(1140, 600))
    # ---------------- brain on its podium, rising through a trapdoor (hidden by the front floor until it rises)
    rise = '(-2.0*(1-%s))' % ease_expr([(112, 0), (128, 1)])
    pod = tex_podium(c, 'Pod')
    cv = merge(c, 'PodM', cv, pod, size=fit(0.85 * PPU, 700))
    c.set(cv, 'Center', Expr('Point(%s, %s + %s*%s)' % (num(U(-1.05)), num(V(0.485)), rise, num(PPU / float(CH))), (U(-1.05), V(0.485))))
    brain = char_brain(c, 'Brain')
    cv = merge(c, 'BrainM', cv, brain, size=fit(0.95 * PPU, 900))
    c.set(cv, 'Center', Expr('Point(%s, %s + (%s + 0.02*sin(time*0.12))*%s)' % (num(U(-1.05)), num(V(1.42)), rise, num(PPU / float(CH))),
                             (U(-1.05), V(1.42))))
    # ---------------- front floor (in front of the trapdoor)
    ff = tex_wood(c, 'FloorF', CW, 270, (0.55, 0.33, 0.18), slats=2, vertical=False, dark=0.6)
    ff = merge(c, 'FloorFShM', ff, bg(c, 'FloorFSh', CW, 270, grad=[(0, (0, 0, 0, 0.35)), (1, (0, 0, 0, 0.0))],
                                     start=(0.5, 0.0), end=(0.5, 1.0)))
    cv = merge(c, 'FloorFM', cv, ff, center=(0.5, V(-0.225)))
    for i, (x, win) in enumerate(beams):
        cv = merge(c, 'PoolM%d' % i, cv, fade(c, 'PoolF%d' % i, pool, 800, 800, win), center=(U(x), V(0.04)), size=fit(2.0 * PPU, 800))
    # ---------------- anchor: shadow, drop (gravity) + damped bounce on "jangkar", wobble
    ash = blur(c, 'AncShB', srender(c, 'AncShR', ell(c, 'AncShS', 0, 0, 0.80, 0.80 * 140 / 600.0, (0, 0, 0), alpha=0.75), 600, 140), 12)
    cv = merge(c, 'AncShM', cv, fade(c, 'AncShF', ash, 600, 140, clamp01('(time-77)/19')), center=(U(0.0), V(0.02)), size=fit(1.1 * PPU, 600))
    ay = 'iif(time<79,6,iif(time<96,6-5.25*((time-79)/17)^2,0.75+0.23*abs(sin((time-96)*0.3142))*exp(-(time-96)/5)))'
    anchor = tex_anchor(c, 'Anc')
    cv = merge(c, 'AncM', cv, anchor, size=fit(1.0 * PPU, 1000))
    c.set(cv, 'Center', Expr('Point(%s, (%s + %s)*%s)' % (num(U(0.0)), ay, num(-Y0), num(PPU / float(CH))), (U(0.0), V(6.0))))
    c.set(cv, 'Angle', Expr('iif(time<96,0,-7*sin((time-96)*0.6)*exp(-(time-96)/7))', 0))
    # ---------------- tubes (grow up from their base, no overshoot)
    fill1 = ease_expr([(270, 0), (298, 0.85)])
    t1 = grow_from(c, 'Tube1G', tex_tube(c, 'Tube1', '25.000', fill1, w=400, h=1200), 'Y', ease_out(262, 12))
    cv = merge(c, 'Tube1M', cv, t1, center=(U(1.55), V(0.63)), size=fit(0.42 * PPU, 400))
    fill2 = ease_expr([(360, 0), (382, 0.92)])
    t2 = grow_from(c, 'Tube2G', tex_tube(c, 'Tube2', '150.000', fill2, w=400, h=2200), 'Y', ease_out(352, 14))
    cv = merge(c, 'Tube2M', cv, t2, center=(U(2.35), V(1.155)), size=fit(0.42 * PPU, 400))
    # ---------------- chain brain -> anchor ring on "sebagai patokan"
    x0, y0, x1, y1 = -0.66, 1.38, -0.05, 1.33
    L = math.hypot(x1 - x0, y1 - y0)
    ch = grow_from(c, 'ChainG', tex_chain(c, 'Chain', links=6), 'X', ease_expr([(190, 0), (206, 1)]))
    cv = merge(c, 'ChainM', cv, ch, center=(U((x0 + x1) / 2), V((y0 + y1) / 2)), size=fit(L * PPU, 1400),
               angle=math.degrees(math.atan2(y1 - y0, x1 - x0)))
    # ---------------- camera: pan (move the looked-at world point to the canvas centre) + zoom (visible height hv)
    def keys(i, hv=False):
        if hv:
            return [(0, K * (CAM1[2] + 0.25 - PROP_Z)), (108, K * (CAM1[2] - PROP_Z)), (124, K * (CAM2[2] - PROP_Z)),
                    (222, K * (CAM2[2] - PROP_Z)), (240, K * (CAM3[2] - PROP_Z)), (N - 1, K * (CAM3[2] - 0.15 - PROP_Z))]
        a, b, cc = CAM1[i], CAM2[i], CAM3[i]
        return [(0, a), (108, a), (124, b), (222, b), (240, cc), (N - 1, cc)]
    wx, wy, hv = ease_expr(keys(0)), ease_expr(keys(1)), ease_expr(keys(0, hv=True))
    shk = window_expr(96, 105, 1)
    pan = c.add('Transform', 'CamPan', {'Input': Conn(cv), 'Center': Expr(
        'Point(0.5+(%s-(%s))*%s+0.004*sin(time*3.1)*%s, 0.5+(%s-(%s))*%s+0.006*cos(time*2.3)*%s)' % (
            num(XC), wx, num(PPU / float(CW)), shk, num(YC), wy, num(PPU / float(CH)), shk), (0.5, 0.5))})
    out = merge(c, 'CamZoom', bg(c, 'Frame', W, H, (0.03, 0.02, 0.03)), pan)
    c.set(out, 'Size', Expr('%s/(%s)' % (num(H / float(PPU)), hv), 0.7))
    g = bloom(c, out, gain=0.45, threshold=0.80, size=34)
    cur = merge(c, 'VigM', g, vignette(c, 0.45))
    if not overlays:
        c.output(cur)
        return c
    # ---------------- 2D overlays (screen positions from the static framings, same as shot_f)
    bx, by = screen(CAM2, -0.90, 2.50)
    cur = merge(c, 'BubM', cur, bubble2d(c, 'Bub', '150.000', (bx, by), 150, 222))
    cur = merge(c, 'B1M', cur, badge(c, 'First', 'ANGKA PERTAMA', (0.5, 0.875), 144, 222, w=0.56, h=0.08, size=0.050))
    mk = '%s - 2*%s' % (ease_expr([(300, 0), (322, 1)]), ease_expr([(404, 0), (428, 1)]))
    mk = '(%s + 0.03*sin(time*0.9)*%s)' % (mk, window_expr(322, 404, 6))
    cur = merge(c, 'MeterM', cur, meter2d(c, 'Meter', (0.5, 0.875), 236, mk))
    u1, v1 = screen(CAM3, 1.55, 1.30)
    u2, v2 = screen(CAM3, 2.35, 2.36)
    cur = merge(c, 'L1M', cur, label2d(c, 'Lbl1', '25.000', (u1, v1), 276))
    cur = merge(c, 'L2M', cur, label2d(c, 'Lbl2', '150.000', (u2, v2), 364))
    c.output(cur)
    return c


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_f2d.comp'), len(c.tools), 'tools')
