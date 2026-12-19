# build_all.py - regenerate every shot comp (+ whip-pan blur on the cut edges) and the caption comps, then validate
import sys, importlib, subprocess
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from fgen import *
from timing import SHOTS

ORDER = ['a', 'b', 'c', 'd', 'e', 'e2', 'f', 'g', 'h', 'i']
MODULE = {'f': 'shot_f2d'}   # 2D stage: the 3D shot_f.py stalled Resolve's render (f1, f2)
OUT = '/mnt/project-files/resolve-anim/comps/'


def add_edge_whip(c, head=True, tail=True, k=4, length=0.06):
    parts = []
    if head:
        parts.append(clamp01('(%d-time)/%d' % (k, k)))
    if tail:
        parts.append(clamp01('(time-%d)/%d' % (c.n - 1 - k, k)))
    if not parts:
        return
    e = parts[0] if len(parts) == 1 else 'max(%s,%s)' % tuple(parts)
    wb = c.add('DirectionalBlur', 'EdgeWhip', {'Input': Conn(c.out_src), 'Type': 0, 'Angle': 0,
                                               'Length': Expr('%s*%s' % (num(length), e), 0)})
    c.output(wb)


def main(only=None):
    paths = []
    for i, s in enumerate(ORDER):
        if only and s not in only:
            continue
        m = importlib.import_module(MODULE.get(s, 'shot_' + s))
        c = m.build()
        assert c.n == SHOTS[i][2], ('shot %s has %d frames, timing.py says %d' % (s, c.n, SHOTS[i][2]))
        add_edge_whip(c, head=(i > 0), tail=(i < len(ORDER) - 1))
        p = c.save(OUT + 'shot_%s.comp' % s)
        paths.append(p)
        print(p, len(c.tools), 'tools')
    import captions2
    wins = captions2.chunk_windows()
    for name, st, n in SHOTS:
        c, used = captions2.build_shot(st, n, wins=wins)
        paths.append(c.save(OUT + 'cap_%s.comp' % name))
    print(subprocess.run([sys.executable, '/mnt/project-files/resolve-anim/gen/validate.py'] + paths, capture_output=True, text=True).stdout)


if __name__ == '__main__':
    main(sys.argv[1:] or None)
