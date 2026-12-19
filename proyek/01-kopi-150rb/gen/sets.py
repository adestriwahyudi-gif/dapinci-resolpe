# sets.py - reusable 3D sets (Kedai Senja interior, Kafe Jago exterior, stage) built from lib textures
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from lib import *


def cam_anim(c, cam, kp, kt, mode='smooth'):
    for ax in 'XYZ':
        if ax in kp:
            c.set(cam, 'Transform3DOp.Translate.' + ax, Anim(kp[ax], mode))
        if ax in kt:
            c.set(cam, 'Transform3DOp.Target.' + ax, Anim(kt[ax], mode))
    return cam


def post(c, r, vig=0.30, glow=0.32):
    g = bloom(c, r, gain=glow)
    vig = vignette(c, vig)
    return merge(c, 'VigM', g, vig)


def kedai_set(c, board_kw=None, rina_kw=None, rina_pos=(0.25, 1.0, -1.75), pos_monitor=None, extras=None, wall_blur=None,
              board_blur=None, customers=(), busy=False):
    """Kedai Senja interior. returns list of 3D objects (without camera)."""
    wall = tex_brick_wall(c, 'Wall', 2400, 1800, 8.0, 6.0, pools=[(-1.0, 1.95, 1.4, 0.30), (1.0, 1.95, 1.4, 0.30), (0.0, 2.45, 1.6, 0.14)])
    if wall_blur:
        wall = dof_tex(c, 'WallD', wall, wall_blur[0], wall_blur[1])
    shelfL = tex_shelf_unit(c, 'ShelfL', seed=0)
    shelfR = tex_shelf_unit(c, 'ShelfR', seed=1)
    logo = tex_logo_sign(c, 'Logo')
    board = tex_menu_board(c, 'Board', **(board_kw or {}))
    if board_blur:
        board = dof_tex(c, 'BoardD', board, board_blur[0], board_blur[1])
    boardsh = tex_shadow_blob(c, 'BoardSh', 600, 450, alpha=0.6, soft=16)
    floor = tex_checker_floor(c, 'Floor', 2048, 2048, 10.0)
    cfront = tex_counter_front(c, 'CF', 1500, 475)
    ctop = tex_wood(c, 'CT', 1500, 300, WOOD_L)
    bcf = tex_back_counter(c, 'BC', 1600, 400)
    bct = tex_wood(c, 'BCT', 1600, 140, (0.70, 0.52, 0.34))
    esp = tex_espresso(c, 'Esp')
    cups = tex_cups(c, 'Cups')
    plant = tex_plant(c, 'Plant')
    lamp = tex_lamp(c, 'Lamp')
    beam = tex_beam(c, 'Beam')
    o = []
    o.append(plane(c, 'P_Floor', 10, 10, (0, 0, 0), (-90, 0, 0), floor))
    o.append(plane(c, 'P_Wall', 8, 6, (0, 3, -2.5), img=wall))
    o.append(plane(c, 'P_ShelfL', 1.0, 0.875, (-1.55, 1.78, -2.485), img=shelfL))
    o.append(plane(c, 'P_ShelfR', 1.0, 0.875, (1.55, 1.78, -2.485), img=shelfR))
    o.append(plane(c, 'P_Logo', 0.6, 0.6, (-1.55, 2.95, -2.485), img=logo))
    o.append(plane(c, 'P_BoardSh', 1.82, 1.36, (0.04, 2.39, -2.49), img=boardsh))
    o.append(plane(c, 'P_Board', 1.6, 1.2, (0, 2.45, -2.46), img=board))
    o.append(plane(c, 'P_BCF', 3.6, 0.9, (0, 0.45, -2.2), img=bcf))
    o.append(plane(c, 'P_BCT', 3.6, 0.32, (0, 0.9, -2.36), (-90, 0, 0), bct))
    o.append(plane(c, 'P_Esp', 0.6, 0.5, (-1.05, 1.15, -2.32), img=esp))
    o.append(plane(c, 'P_Cups', 0.6, 0.3, (1.05, 1.05, -2.32), img=cups))
    if rina_kw is not None:
        rina = char_rina(c, 'Rina', **rina_kw)
        o.append(plane(c, 'P_Rina', 1.0, 2.0, rina_pos, img=rina))
    for i, x in enumerate((-1.0, 1.0)):
        o.append(plane(c, 'P_Beam%d' % i, 1.3, 2.05, (x, 1.16, -1.66), img=beam))
        lp = plane(c, 'P_Lamp%d' % i, 0.3, 2.4, (x, 3.34, -1.7), img=lamp)
        c.set(lp, 'Transform3DOp.Pivot.Y', 1.2)
        c.set(lp, 'Transform3DOp.Rotate.Z', Expr('1.2*sin(time*0.06+%d)' % (i * 2), 0))
        o.append(lp)
    o.append(plane(c, 'P_CF', 3.0, 0.95, (0, 0.475, -1.0), img=cfront))
    o.append(plane(c, 'P_CT', 3.1, 0.62, (0, 0.951, -1.31), (-90, 0, 0), ctop))
    if pos_monitor is None:
        pos = tex_pos(c, 'Pos')
        o.append(plane(c, 'P_Pos', 0.45, 0.504, (-0.85, 1.20, -1.28), img=pos))
    o.append(plane(c, 'P_Plant', 0.35, 0.45, (1.2, 1.17, -1.22), img=plant))
    for i, (cu_kw, pos3, sc) in enumerate(customers):
        cu = char_customer(c, 'Cust%d' % i, **cu_kw)
        p = plane(c, 'P_Cust%d' % i, 1.0, 2.0, (pos3[0], sc, pos3[2]), img=cu, scale=sc)
        c.set(p, 'Transform3DOp.Translate.Y', Expr('%s + 0.008*abs(sin(time*0.09+%d))' % (num(sc), i), sc))
        o.append(p)
    if extras:
        o.extend(extras)
    return o
