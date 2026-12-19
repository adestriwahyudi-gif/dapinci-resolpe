# Shot F (47.8-62.4 s): explainer stage, retimed to the ElevenLabs narration (frame = word start, shot-local).
#  f0-107   "Dalam psikologi bisnis, ini disebut efek jangkar." neon sign flickers on (f52-64), golden anchor slams down on
#           "jangkar" (f96)
#  f108-221 "Otak kita memakai angka pertama ... sebagai patokan." brain rises on a podium (f112-128), badge "ANGKA PERTAMA"
#           + thought bubble "150.000" on "angka pertama" (f144/150), chain to the anchor on "sebagai patokan" (f190-206)
#  f222-437 "Tanpa pembanding, 25 ribu terasa mahal. Setelah melihat 150 ribu, terasa murah." tube 25.000 (f262), meter -> MAHAL
#           on "terasa mahal" (f300-322), tall tube 150.000 (f352), marker slides to MURAH on "terasa murah" (f404-428)
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from stage import *
from sets import cam_anim

N = 438
K = 0.9354  # visible height / distance for FLength 12.7 (vertical AoV ~50.1 deg)

# static framings (camera looks straight down -Z, no tilt -> easy screen-space overlays)
CAM1 = (0.0, 2.05, 4.6)     # sign + anchor
CAM2 = (-0.50, 1.60, 3.7)   # brain + anchor
CAM3 = (1.95, 1.45, 3.6)    # tubes
PROP_Z = -0.1


def screen(cam, x, y, z=PROP_Z):
    d = cam[2] - z
    hv = K * d
    return 0.5 + (x - cam[0]) / (hv * W / H), 0.5 + (y - cam[1]) / hv


def meter2d(c, P, center, t_in, marker_expr, w=0.78):
    """horizontal MURAH..MAHAL meter (2D overlay). marker_expr -1 (MURAH) .. +1 (MAHAL)"""
    seg = w / 3.0
    s = [rect(c, P + 'Back', 0, 0, w + 0.05, 0.075, (0.05, 0.06, 0.12), radius=1.0, alpha=0.85),
         rect(c, P + 'G', -seg, 0, seg, 0.030, (0.25, 0.80, 0.40), radius=1.0),
         rect(c, P + 'Y', 0, 0, seg, 0.030, (0.98, 0.80, 0.18)),
         rect(c, P + 'R', seg, 0, seg, 0.030, (0.92, 0.25, 0.22), radius=1.0)]
    mk = smerge(c, P + 'Mk', [tri(c, P + 'Tri', 0, 0.045, 0.045, 0.040, (1, 1, 1), angle=180),
                              ell(c, P + 'Dot', 0, 0, 0.040, 0.040, (1, 1, 1))])
    mk = strans(c, P + 'MkT', mk)
    c.set(mk, 'XOffset', Expr('%s*(%s)' % (num(w / 2.0 - 0.02), marker_expr), 0))
    r = srender(c, P + 'Rn', smerge(c, P + 'S', s + [mk]), W, H)
    lo = text(c, P + 'Lo', 'MURAH', W, H, (0.5 - w / 2 + 0.06, 0.5 + 0.055), 0.034, 'Poppins', 'ExtraBold', (0.40, 0.92, 0.52),
              shadow=(0, -0.003, 3, 0.7))
    hi = text(c, P + 'Hi', 'MAHAL', W, H, (0.5 + w / 2 - 0.06, 0.5 + 0.055), 0.034, 'Poppins', 'ExtraBold', (1.0, 0.45, 0.40),
              shadow=(0, -0.003, 3, 0.7))
    g = merge(c, P + 'M2', merge(c, P + 'M1', r, lo), hi)
    return xform(c, P + 'X', g, center=center, size=Expr(pop_expr(t_in, 12), 0))


def label2d(c, P, s, center, t_in, size=0.060, col=YELLOW):
    t = text(c, P, s, W, H, (0.5, 0.5), size, 'Poppins', 'ExtraBold', col, shadow=(0, -0.004, 5, 0.9))
    return xform(c, P + 'X', t, center=center, size=Expr(pop_expr(t_in, 12), 0))


def build(overlays=True, post_fx=True, props=('anchor', 'brain', 'chain', 'tubes', 'cones')):
    c = Comp(N)
    # ---------------- set
    floor = tex_wood(c, 'Stage', 1600, 1600, (0.50, 0.30, 0.16), slats=24, vertical=False, dark=0.6)
    curtain = tex_curtain(c, 'Curt')
    valance = tex_valance(c, 'Val')
    on = 'iif(time<52,0,iif(time<55,1,iif(time<58,0.25,iif(time<62,1,iif(time<64,0.4,1)))))'
    sign = tex_neon_sign(c, 'Neon', on_expr=on)
    o = [plane(c, 'P_Floor', 12, 8, (0.5, 0, 0), (-90, 0, 0), floor),
         plane(c, 'P_Curtain', 12, 6.5, (0.5, 3.25, -2.2), img=curtain),
         plane(c, 'P_Valance', 12, 1.2, (0.5, 5.3, -2.0), img=valance),
         plane(c, 'P_Sign', 2.1, 0.68, (0.0, 3.35, -1.5), img=sign)]
    # spotlights (cone + floor pool) per beat
    spot = tex_spot(c, 'Spot')
    pool = tex_pool(c, 'Pool')
    # fades are done on the textures (Merge blend over a clear frame); animated material opacity on 3D planes
    # is untested in Resolve and shot F stalled there in test f1
    for i, (x, win) in enumerate([(0.0, window_expr(8, 290, 10)), (-1.05, window_expr(112, 999, 10)), (1.95, window_expr(232, 999, 10))]):
        spot_i = merge(c, 'SpotF%d' % i, bg(c, 'SpotClr%d' % i, 600, 1400, (0, 0, 0), alpha=0.0), spot, blend=Expr(win, 0))
        pool_i = merge(c, 'PoolF%d' % i, bg(c, 'PoolClr%d' % i, 800, 400, (0, 0, 0), alpha=0.0), pool, blend=Expr(win, 0))
        if 'cones' in props:
            o.append(plane(c, 'P_Cone%d' % i, 2.2, 5.4, (x, 2.75, -0.7), img=spot_i))
            o.append(plane(c, 'P_Pool%d' % i, 2.0, 1.1, (x, 0.004, PROP_Z), (-90, 0, 0), img=pool_i))
    # ---------------- beat 13: anchor drop
    anchor = tex_anchor(c, 'Anc')
    ap = plane(c, 'P_Anchor', 1.0, 1.5, (0.0, 0.75, PROP_Z), img=anchor)
    c.set(ap, 'Transform3DOp.Translate.Y', Anim([(0, 6.0), (79, 6.0), (96, 0.75), (101, 0.98), (106, 0.75), (110, 0.80), (113, 0.75)], 'linear'))
    c.set(ap, 'Transform3DOp.Rotate.Z', Anim([(0, 0), (96, 0), (100, -7), (105, 4), (110, -1.5), (115, 0)], 'smooth'))
    if 'anchor' in props:
        o.append(ap)
    ash = tex_shadow_blob(c, 'AncSh', 600, 300, alpha=0.7, soft=18)
    ash = merge(c, 'AncShF', bg(c, 'AncShClr', 600, 300, (0, 0, 0), alpha=0.0), ash, blend=Expr(clamp01('(time-77)/19'), 0))
    ashp = plane(c, 'P_AncSh', 1.1, 0.45, (0.0, 0.006, PROP_Z + 0.05), (-90, 0, 0), img=ash)
    if 'anchor' in props:
        o.append(ashp)
    # ---------------- beat 14: brain on podium rising from a trapdoor, chain, thought bubble
    rise = Expr('-1.7*(1-%s)' % ease_expr([(112, 0), (128, 1)]).replace('+(1)*', '+'), -1.7)
    podium = tex_podium(c, 'Pod')
    brain = char_brain(c, 'Brain')
    pod = plane(c, 'P_Podium', 0.85, 0.97, (0, 0.485, 0), img=podium)
    br = plane(c, 'P_Brain', 0.95, 0.95, (0, 1.42, 0.02), img=brain)
    c.set(br, 'Transform3DOp.Translate.Y', Expr('1.42 + 0.02*sin(time*0.12)', 1.42))
    grp = merge3d(c, 'BrainGrp', [pod, br], pos=(-1.05, 0, PROP_Z))
    c.set(grp, 'Transform3DOp.Translate.Y', rise)
    if 'brain' in props:
        o.append(grp)
    chain = tex_chain(c, 'Chain', links=6)
    x0, y0, x1, y1 = -0.66, 1.38, -0.05, 1.33   # brain right side -> anchor ring
    L = math.hypot(x1 - x0, y1 - y0)
    ch = plane(c, 'P_Chain', L, 0.10, ((x0 + x1) / 2, (y0 + y1) / 2, PROP_Z + 0.03), (0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), chain)
    c.set(ch, 'Transform3DOp.Pivot.X', -L / 2)
    c.set(ch, 'Transform3DOp.ScaleLock', 0)
    c.set(ch, 'Transform3DOp.Scale.X', Expr(ease_expr([(190, 0), (206, 1)]), 0))
    if 'chain' in props:
        o.append(ch)
    # ---------------- beat 15: tubes
    fill1 = ease_expr([(270, 0), (298, 0.85)])
    tube1 = tex_tube(c, 'Tube1', '25.000', fill1, w=400, h=1200)
    t1 = plane(c, 'P_Tube1', 0.42, 1.26, (1.55, 0.63, PROP_Z), img=tube1)
    c.set(t1, 'Transform3DOp.Pivot.Y', -0.63)
    c.set(t1, 'Transform3DOp.ScaleLock', 0)
    c.set(t1, 'Transform3DOp.Scale.Y', Expr(pop_expr(262, 12), 0))
    if 'tubes' in props:
        o.append(t1)
    fill2 = ease_expr([(360, 0), (382, 0.92)])
    tube2 = tex_tube(c, 'Tube2', '150.000', fill2, w=400, h=2200)
    t2 = plane(c, 'P_Tube2', 0.42, 2.31, (2.35, 1.155, PROP_Z), img=tube2)
    c.set(t2, 'Transform3DOp.Pivot.Y', -1.155)
    c.set(t2, 'Transform3DOp.ScaleLock', 0)
    c.set(t2, 'Transform3DOp.Scale.Y', Expr(pop_expr(352, 14), 0))
    if 'tubes' in props:
        o.append(t2)
    # ---------------- camera: three static framings with eased pans + landing shake
    def keys(i):
        a, b, cc = CAM1[i], CAM2[i], CAM3[i]
        return [(0, a + (0.25 if i == 2 else 0)), (108, a), (124, b), (222, b), (240, cc), (N - 1, cc - (0.15 if i == 2 else 0))]
    cam = camera(c, 'Cam', 12.7, CAM1, (CAM1[0], CAM1[1], PROP_Z))
    kp = {'X': keys(0), 'Y': keys(1), 'Z': keys(2)}
    kt = {'X': keys(0), 'Y': keys(1), 'Z': [(0, PROP_Z), (N - 1, PROP_Z)]}
    cam_anim(c, cam, kp, kt, mode='ease')
    o.append(cam)
    r = render3d(c, 'Render', merge3d(c, 'Scene', o))
    if not post_fx:
        c.output(r)
        return c
    shake = c.add('Transform', 'Shake', {'Input': Conn(r), 'Center': Expr('Point(0.5 + 0.006*sin(time*3.1)*%s, 0.5 + 0.010*cos(time*2.3)*%s)' % (
        window_expr(96, 105, 1), window_expr(96, 105, 1)), (0.5, 0.5)), 'Edges': 3})
    g = bloom(c, shake, gain=0.45, threshold=0.80, size=34)
    vig = vignette(c, 0.45)
    cur = merge(c, 'VigM', g, vig)
    if not overlays:
        c.output(cur)
        return c
    # ---------------- 2D overlays (screen positions from the static framings)
    bx, by = screen(CAM2, -0.90, 2.50)
    bub = bubble2d(c, 'Bub', '150.000', (bx, by), 150, 222)
    cur = merge(c, 'BubM', cur, bub)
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


def bubble2d(c, P, s, center, t_in, t_out):
    puffs = [(0, 0, 0.36, 0.17), (-0.13, 0.02, 0.16, 0.14), (0.13, 0.03, 0.17, 0.15), (0.0, 0.06, 0.20, 0.13)]
    sh = [ell(c, P + 'Pf%d' % i, x, y, ww, hh, (1, 1, 1)) for i, (x, y, ww, hh) in enumerate(puffs)]
    sh += [ell(c, P + 'Tr1', -0.12, -0.11, 0.05, 0.04, (1, 1, 1)), ell(c, P + 'Tr2', -0.16, -0.16, 0.03, 0.025, (1, 1, 1))]
    body = smerge(c, P + 'S', sh)
    body = outlined(c, P + 'O', c.add('sChangeStyle', P + 'C', {'Input': Conn(body), 'Red': 1, 'Green': 1, 'Blue': 1, 'Alpha': 1}), 0.006)
    r = srender(c, P + 'R', body, W, H)
    t = text(c, P + 'T', s, W, H, (0.5, 0.5 + 0.02 * W / H), 0.060, 'Poppins', 'ExtraBold', RED)
    g = merge(c, P + 'M', r, t)
    size_e = '(%s)*%s' % (pop_expr(t_in, 12), clamp01('(%s-time)/6' % num(t_out)))
    return xform(c, P + 'X', g, center=center, size=Expr(size_e, 0))


if __name__ == '__main__':
    c = build()
    print(c.save('/mnt/project-files/resolve-anim/comps/shot_f.comp'), len(c.tools), 'tools')
    for nm, cam, pts in (('cam2', CAM2, [(-1.05, 1.42), (0, 1.35), (-0.90, 2.50)]), ('cam3', CAM3, [(1.55, 1.30), (2.35, 2.36), (1.55, 0), (2.35, 0)])):
        print(nm, [tuple(round(v, 3) for v in screen(cam, x, y)) for x, y in pts])
