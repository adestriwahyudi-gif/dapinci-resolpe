# build_grup.py - write the grouped (tidy) version of every shot comp to comps/grup/ (adez, 2026-12-02)
# usage: python3 build_grup.py [shots...] [--style direct|alias] [--out DIR]
import sys, importlib, os
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
import build_all, fgroup
from timing import SHOTS

args = sys.argv[1:]
style = args[args.index('--style') + 1] if '--style' in args else 'direct'
out = args[args.index('--out') + 1] if '--out' in args else '/mnt/project-files/resolve-anim/comps/grup/'
only = [a for a in args if not a.startswith('--') and a not in (style, out)]
os.makedirs(out, exist_ok=True)
for i, s in enumerate(build_all.ORDER):
    if only and s not in only:
        continue
    m = importlib.import_module(build_all.MODULE.get(s, 'shot_' + s))
    c = m.build()
    assert c.n == SHOTS[i][2]
    build_all.add_edge_whip(c, head=(i > 0), tail=(i < len(build_all.ORDER) - 1))
    p, members = fgroup.save(c, os.path.join(out, 'shot_%s.comp' % s), style)
    grouped = sum(len(v) for v in members.values())
    print('%s: %d tools, %d groups hold %d, top level %d | %s' % (
        p, len(c.tools), len(members), grouped, len(c.tools) - grouped,
        ' '.join('%s:%d' % (g, len(v)) for g, v in sorted(members.items()))))
