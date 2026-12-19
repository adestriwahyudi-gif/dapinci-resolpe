# ftest.py - bisect the shot F render stall: each comp holds one part of shot F (textures, overlays, 3D scene, post)
import sys
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from stage import *
import shot_f

OUT = '/mnt/project-files/resolve-anim/comps/'
NT = 30


def on_black(c, img, size=1.0, center=(0.5, 0.5)):
    return merge(c, 'OnBlack', bg(c, 'Black', W, H, (0.05, 0.05, 0.05)), img, size=size, center=center)


def t_overlays():
    c = Comp(NT)
    cur = bg(c, 'Black', W, H, (0.05, 0.05, 0.05))
    cur = merge(c, 'BubM', cur, shot_f.bubble2d(c, 'Bub', '150.000', (0.3, 0.7), 0, 999))
    cur = merge(c, 'B1M', cur, badge(c, 'First', 'ANGKA PERTAMA', (0.5, 0.875), 0, 999, w=0.56, h=0.08, size=0.050))
    cur = merge(c, 'MeterM', cur, shot_f.meter2d(c, 'Meter', (0.5, 0.5), 0, '0.5'))
    cur = merge(c, 'L1M', cur, shot_f.label2d(c, 'Lbl1', '25.000', (0.3, 0.3), 0))
    c.output(cur)
    return c


def t_tex(fn):
    def b():
        c = Comp(NT)
        c.output(on_black(c, fn(c)))
        return c
    return b


def t_brain():
    c = Comp(NT)
    cur = bg(c, 'Black', W, H, (0.05, 0.05, 0.05))
    cur = merge(c, 'M1', cur, char_brain(c, 'Brain'), size=0.5, center=(0.5, 0.75))
    cur = merge(c, 'M2', cur, tex_podium(c, 'Pod'), size=0.5, center=(0.5, 0.45))
    cur = merge(c, 'M3', cur, tex_chain(c, 'Chain', links=6), size=0.8, center=(0.5, 0.2))
    c.output(cur)
    return c


def t_tubes():
    c = Comp(NT)
    cur = bg(c, 'Black', W, H, (0.05, 0.05, 0.05))
    cur = merge(c, 'M1', cur, tex_tube(c, 'Tube1', '25.000', '0.5', w=400, h=1200), size=0.5, center=(0.3, 0.5))
    cur = merge(c, 'M2', cur, tex_tube(c, 'Tube2', '150.000', '0.0', w=400, h=2200), size=0.5, center=(0.7, 0.5))
    c.output(cur)
    return c


def t_spot():
    c = Comp(NT)
    cur = bg(c, 'Black', W, H, (0.05, 0.05, 0.05))
    cur = merge(c, 'M1', cur, tex_wood(c, 'Stage', 1600, 1600, (0.50, 0.30, 0.16), slats=24, vertical=False, dark=0.6), size=0.6, center=(0.5, 0.3))
    cur = merge(c, 'M2', cur, tex_spot(c, 'Spot'), size=0.8, center=(0.3, 0.6))
    cur = merge(c, 'M3', cur, tex_pool(c, 'Pool'), size=0.8, center=(0.7, 0.6))
    c.output(cur)
    return c


TESTS = [('ft01_overlays', t_overlays), ('ft02_curtain', t_tex(lambda c: tex_curtain(c, 'Curt'))),
         ('ft03_valance', t_tex(lambda c: tex_valance(c, 'Val'))), ('ft04_sign', t_tex(lambda c: tex_neon_sign(c, 'Neon'))),
         ('ft05_anchor', t_tex(lambda c: tex_anchor(c, 'Anc'))), ('ft06_brain', t_brain), ('ft07_tubes', t_tubes), ('ft08_spot', t_spot),
         ('ft09_set', lambda: shot_f.build(overlays=False, post_fx=False, props=())),
         ('ft10_cones', lambda: shot_f.build(overlays=False, post_fx=False, props=('cones',))),
         ('ft11_anchor', lambda: shot_f.build(overlays=False, post_fx=False, props=('cones', 'anchor'))),
         ('ft12_brain', lambda: shot_f.build(overlays=False, post_fx=False, props=('cones', 'anchor', 'brain'))),
         ('ft13_chain', lambda: shot_f.build(overlays=False, post_fx=False, props=('cones', 'anchor', 'brain', 'chain'))),
         ('ft14_tubes', lambda: shot_f.build(overlays=False, post_fx=False)),
         ('ft15_post', lambda: shot_f.build(overlays=False))]

if __name__ == '__main__':
    import subprocess
    paths = []
    for name, fn in TESTS:
        c = fn()
        paths.append(c.save(OUT + name + '.comp'))
        print(name, c.n, len(c.tools), 'tools')
    print(subprocess.run([sys.executable, '/mnt/project-files/resolve-anim/gen/validate.py'] + paths, capture_output=True, text=True).stdout)
