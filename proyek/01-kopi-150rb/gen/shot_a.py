# Shot A (0-11.4 s, retimed to the ElevenLabs narration): menu board close-up -> pull back -> tilt to list -> wide with Bu Rina behind the counter
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from lib import *

N = 342


def build():
    c = Comp(N)
    # ---------------- textures
    wall = tex_brick_wall(c, 'Wall', 2400, 1800, 8.0, 6.0,
                          pools=[(-1.0, 1.95, 1.4, 0.30), (1.0, 1.95, 1.4, 0.30), (0.0, 2.45, 1.6, 0.14)])
    shelfL = tex_shelf_unit(c, 'ShelfL', seed=0)
    shelfR = tex_shelf_unit(c, 'ShelfR', seed=1)
    logo = tex_logo_sign(c, 'Logo')
    board = tex_menu_board(c, 'Board')
    boardsh = tex_shadow_blob(c, 'BoardSh', 600, 450, alpha=0.6, soft=16)
    floor = tex_checker_floor(c, 'Floor', 2048, 2048, 10.0)
    cfront = tex_counter_front(c, 'CF', 1500, 475)
    ctop = tex_wood(c, 'CT', 1500, 300, WOOD_L)
    bcf = tex_back_counter(c, 'BC', 1600, 400)
    bct = tex_wood(c, 'BCT', 1600, 140, (0.70, 0.52, 0.34))
    esp = tex_espresso(c, 'Esp')
    cups = tex_cups(c, 'Cups')
    pos = tex_pos(c, 'Pos')
    plant = tex_plant(c, 'Plant')
    fgplant = blur(c, 'FgPlantBlur', plant, 9)
    lamp = tex_lamp(c, 'Lamp')
    beam = tex_beam(c, 'Beam')
    rina = char_rina(c, 'Rina', mouth='smile', arms='counter', body_dy=Expr('0.006*sin(time*0.11)', 0),
                     head_rot=Expr('2.5*sin(time*0.045)', 0))
    # ---------------- 3D set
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
    o.append(plane(c, 'P_Rina', 1.0, 2.0, (0.25, 1.0, -1.75), img=rina))
    for i, x in enumerate((-1.0, 1.0)):
        o.append(plane(c, 'P_Beam%d' % i, 1.3, 2.05, (x, 1.16, -1.66), img=beam))
        lp = plane(c, 'P_Lamp%d' % i, 0.4, 3.2, (x, 3.64, -1.7), img=lamp)
        c.set(lp, 'Transform3DOp.Pivot.Y', 1.6)
        c.set(lp, 'Transform3DOp.Rotate.Z', Expr('1.2*sin(time*0.06+%d)' % (i * 2), 0))
        o.append(lp)
    o.append(plane(c, 'P_CF', 3.0, 0.95, (0, 0.475, -1.0), img=cfront))
    o.append(plane(c, 'P_CT', 3.1, 0.62, (0, 0.951, -1.31), (-90, 0, 0), ctop))
    o.append(plane(c, 'P_Pos', 0.45, 0.504, (-0.85, 1.20, -1.28), img=pos))
    o.append(plane(c, 'P_Plant', 0.35, 0.45, (1.2, 1.17, -1.22), img=plant))
    o.append(plane(c, 'P_FgPlant', 1.0, 1.29, (-1.05, 0.64, 1.7), img=fgplant))
    cam = camera(c, 'Cam', 12.7, (0.25, 2.73, -0.72), (0.25, 2.73, -2.47))
    keys_pos = {'X': [(0, 0.25), (126, 0.05), (213, -0.05), (341, 0.20)],
                'Y': [(0, 2.73), (126, 2.56), (213, 2.27), (341, 1.66)],
                'Z': [(0, -0.72), (126, 0.85), (213, -0.12), (341, 3.55)]}
    keys_tgt = {'X': [(0, 0.25), (126, 0.0), (213, 0.0), (341, 0.05)],
                'Y': [(0, 2.73), (126, 2.50), (213, 2.22), (341, 1.52)],
                'Z': [(0, -2.47), (126, -2.47), (213, -2.47), (341, -2.0)]}
    for ax in 'XYZ':
        c.set(cam, 'Transform3DOp.Translate.' + ax, Anim(keys_pos[ax]))
        c.set(cam, 'Transform3DOp.Target.' + ax, Anim(keys_tgt[ax]))
    o.append(cam)
    scene = merge3d(c, 'Scene', o)
    r = render3d(c, 'Render', scene)
    # ---------------- 2D post
    g = bloom(c, r)
    vig = vignette(c, 0.30)
    g = merge(c, 'VigM', g, vig)
    b = badge(c, 'Badge25', '± 25 RIBU', (0.5, 0.40), 163, 214)  # "dua puluhan ribu" f166
    g = merge(c, 'BadgeM', g, b)
    c.output(g)
    return c


if __name__ == '__main__':
    c = build()
    p = c.save('/mnt/project-files/resolve-anim/comps/shot_a.comp')
    print(p, len(c.tools), 'tools', len(c.text()) // 1024, 'KB')
