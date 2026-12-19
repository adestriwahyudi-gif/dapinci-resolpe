# fgroup.py - write a fgen.Comp as a tidy Fusion comp for hand revision (adez, 2026-12-02):
# one GroupOperator per asset (TOKOH_BangJago, PAPAN_Menu, LATAR_Dinding, ...), the assembly / camera / post tools stay
# at top level, and every node is laid out left-to-right by data flow. A group only holds tools whose inputs all come
# from inside the same group, so groups have outputs only (no group inputs). Rendering is unchanged.
import re
from fgen import Conn, Anim, Expr, lua_str, ser_val, spline_text, FPS

# tool-name prefix -> group name (first match wins). Category prefix = tile colour.
RULES = [
    (r'^Jago', 'TOKOH_BangJago'), (r'^Rina', 'TOKOH_BuRina'), (r'^Brain', 'TOKOH_Otak'),
    (r'^Cust(\d)', lambda m: 'TOKOH_Pembeli%d' % (int(m.group(1)) + 1)), (r'^Pointer', 'TOKOH_Penunjuk'),
    (r'^Board', 'PAPAN_Menu'), (r'^Neon', 'PAPAN_Neon'),
    (r'^ShelfL', 'RAK_Kiri'), (r'^ShelfR', 'RAK_Kanan'),
    (r'^Wall', 'LATAR_Dinding'), (r'^Floor', 'LATAR_Lantai'), (r'^Fac', 'LATAR_Gedung'), (r'^Pav', 'LATAR_Trotoar'),
    (r'^Val', 'LATAR_TiraiAtas'), (r'^Curt', 'LATAR_Tirai'),
    (r'^(Plant|Topi)', 'PROP_Tanaman'), (r'^Lamp', 'PROP_Lampu'), (r'^Logo', 'PROP_Logo'), (r'^Cups', 'PROP_Gelas'),
    (r'^Esp', 'PROP_MesinKopi'), (r'^(CFW|CF|CT)', 'PROP_Meja'), (r'^BC', 'PROP_Lemari'), (r'^Pos', 'PROP_MesinKasir'),
    (r'^Mon', 'PROP_LayarKasir'), (r'^Cal', 'PROP_Kalender'), (r'^Awn', 'PROP_Kanopi'), (r'^Ban', 'PROP_Banner'),
    (r'^Pod', 'PROP_Podium'), (r'^Anc', 'PROP_Jangkar'), (r'^Chain', 'PROP_Rantai'),
    (r'^Badge25', 'BADGE_25Ribu'), (r'^Gelas', 'BADGE_1000Gelas'), (r'^Murah', 'BADGE_Murah'), (r'^Lipat', 'BADGE_2xLipat'),
    (r'^First', 'BADGE_Angka1'), (r'^Bub', 'BALON_Teks'),
    (r'^Meter', 'GRAFIK_Meter'), (r'^Tube1', 'GRAFIK_Tabung1'), (r'^Tube2', 'GRAFIK_Tabung2'),
    (r'^(Grid\d|Bar|Hi[A-Z0-9]?|Side|Axis)', 'GRAFIK_Batang'),
    (r'^Pool', 'LAMPU_Genangan'), (r'^Spot', 'LAMPU_Sorot'), (r'^Beam', 'LAMPU_Sinar'),
    (r'^(Scr|Glow|Scan)', 'LAYAR_Grafik'),
]
COLORS = {'TOKOH': (0.62, 0.38, 0.86), 'PAPAN': (0.24, 0.60, 0.36), 'LATAR': (0.60, 0.42, 0.26),
          'RAK': (0.22, 0.52, 0.60), 'PROP': (0.22, 0.52, 0.60), 'BADGE': (0.93, 0.76, 0.20),
          'GRAFIK': (0.92, 0.52, 0.20), 'LAMPU': (0.96, 0.88, 0.50), 'LAYAR': (0.30, 0.45, 0.85), 'BALON': (0.90, 0.56, 0.66)}


def group_of(name):
    for pat, g in RULES:
        m = re.match(pat, name)
        if m:
            return g(m) if callable(g) else g
    return None


def plan(c, min_size=3):
    """-> members {group: set(tool)}, gof {tool: group}, srcs {tool: [source tools]}"""
    srcs = {t[0]: [v.op for v in t[2].values() if isinstance(v, Conn) and v.op in c.byname] for t in c.tools}
    members = {}
    for t in c.tools:
        g = group_of(t[0])
        if g:
            members.setdefault(g, set()).add(t[0])
    changed = True
    while changed:  # drop tools fed from outside their group (assembly merges etc. stay at top level)
        changed = False
        for g, ms in members.items():
            for n in list(ms):
                if any(s not in ms for s in srcs[n]):
                    ms.discard(n)
                    changed = True
    members = {g: ms for g, ms in members.items() if len(ms) >= min_size}
    gof = {n: g for g, ms in members.items() for n in ms}
    changed = True
    while changed:  # an asset's placement (P_Jago plane, MonGrp...) joins its group when fed only from it
        changed = False
        for t in c.tools:
            n = t[0]
            if n in gof or not srcs[n]:
                continue
            gs = {gof.get(s) for s in srcs[n]}
            if len(gs) == 1 and None not in gs:
                g = gs.pop()
                if n.startswith('P_') or group_of(n) == g:
                    members[g].add(n)
                    gof[n] = g
                    changed = True
    return members, gof, srcs


def layout(nodes, edges, dx, dy):
    """left-to-right layered layout. nodes: ordered list; edges: list of (src, dst). -> {node: (x, y)}"""
    idx = {n: i for i, n in enumerate(nodes)}
    preds = {n: [] for n in nodes}
    succs = {n: [] for n in nodes}
    for a, b in edges:
        if a in idx and b in idx and a != b and a not in preds[b]:
            preds[b].append(a)
            succs[a].append(b)
    # topological order (Kahn), creation order breaks ties
    indeg = {n: len(preds[n]) for n in nodes}
    order, ready = [], [n for n in nodes if indeg[n] == 0]
    while ready:
        ready.sort(key=idx.get)
        n = ready.pop(0)
        order.append(n)
        for s in succs[n]:
            indeg[s] -= 1
            if indeg[s] == 0:
                ready.append(s)
    order += [n for n in nodes if n not in order]  # (cycles cannot happen in a comp, but stay safe)
    depth = {}
    for n in order:
        depth[n] = 1 + max((depth[p] for p in preds[n] if p in depth), default=-1)
    for n in reversed(order):  # pull sources next to their first consumer
        if not preds[n] and succs[n]:
            depth[n] = max(0, min(depth[s] for s in succs[n]) - 1)
    cols = {}
    for n in nodes:
        cols.setdefault(depth[n], []).append(n)
    y = {}
    for d in sorted(cols, reverse=True):  # right to left: sit next to consumers
        col = cols[d]
        want = {n: (sum(y[s] for s in succs[n] if s in y) / max(1, len([s for s in succs[n] if s in y]))
                    if any(s in y for s in succs[n]) else 0.0) for n in col}
        col.sort(key=lambda n: (want[n], idx[n]))
        prev = None
        for n in col:
            v = want[n] if prev is None else max(want[n], prev + dy)
            y[n] = v
            prev = v
        shift = (sum(want.values()) - sum(y[n] for n in col)) / len(col)
        for n in col:
            y[n] += shift
    return {n: (int(round(depth[n] * dx)), int(round(y[n]))) for n in nodes}


def _inputs_text(name, inputs, ref, spl, ind):
    out = []
    for k, v in inputs.items():
        key = k if re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', k) else '["%s"]' % k
        if isinstance(v, Conn):
            op, src = ref(v.op, v.src)
            body = 'Input { SourceOp = %s, Source = %s, }' % (lua_str(op), lua_str(src))
        elif isinstance(v, Anim):
            sn = name + re.sub(r'[^A-Za-z0-9]', '', k)
            spl.append(spline_text(sn, v))
            body = 'Input { SourceOp = %s, Source = "Value", }' % lua_str(sn)
        elif isinstance(v, Expr):
            body = 'Input { %sExpression = %s, }' % (('Value = %s, ' % ser_val(v.value)) if v.value is not None else '', lua_str(v.e))
        else:
            body = 'Input { Value = %s, }' % ser_val(v)
        out.append('%s\t\t%s = %s,\n' % (ind, key, body))
    return ''.join(out)


def _tool_text(t, ref, spl, pos, ind):
    name, typ, inputs, _ = t
    return ('%s%s = %s {\n%s\tInputs = {\n%s%s\t},\n%s\tViewInfo = OperatorInfo { Pos = { %d, %d } },\n%s},\n'
            % (ind, name, typ, ind, _inputs_text(name, inputs, ref, spl, ind), ind, ind, pos[0], pos[1], ind))


def text(c, style='direct'):
    """comp text with groups. style 'direct' (default, tested in Resolve 21.1 on 2026-12-02: pixel-identical render, and
    it is how Fusion itself saves group links): outside tools read the inner tool by name and the group publishes it as
    MainOutputN. style 'alias' (SourceOp = group, Source = MainOutputN) is NOT connected by Fusion on import."""
    members, gof, srcs = plan(c)
    tools = {t[0]: t for t in c.tools}
    outs = {g: [] for g in members}

    def ref_top(op, src):
        g = gof.get(op)
        if not g:
            return op, src
        if (op, src) not in outs[g]:
            outs[g].append((op, src))
        return (g, 'MainOutput%d' % (outs[g].index((op, src)) + 1)) if style == 'alias' else (op, src)

    def ref_in(op, src):
        return op, src

    # top-level graph: groups collapse to one node
    top = []
    for t in c.tools:
        node = gof.get(t[0], t[0])
        if node not in top:
            top.append(node)
    top_edges = []
    for t in c.tools:
        b = gof.get(t[0], t[0])
        for s in srcs[t[0]]:
            a = gof.get(s, s)
            if a != b:
                top_edges.append((a, b))
    if c.out_src:
        top.append('MediaOut1')
        top_edges.append((gof.get(c.out_src, c.out_src), 'MediaOut1'))
    pos = layout(top, top_edges, 165, 55)

    body = []
    for node in top:
        if node == 'MediaOut1':
            continue
        if node not in members:
            spl = []
            body.append(_tool_text(tools[node], ref_top, spl, pos[node], '\t\t'))
            body.extend(spl)
    mo = ''
    if c.out_src:
        op, src = ref_top(c.out_src, 'Output')
        mo = ('\t\tMediaOut1 = MediaOut {\n\t\t\tInputs = {\n\t\t\t\tIndex = Input { Value = "0", },\n'
              '\t\t\t\tInput = Input { SourceOp = %s, Source = %s, },\n\t\t\t},\n'
              '\t\t\tViewInfo = OperatorInfo { Pos = { %d, %d } },\n\t\t},\n' % (lua_str(op), lua_str(src),
                                                                             pos['MediaOut1'][0], pos['MediaOut1'][1]))
    # groups (their outputs are known only after every outside reader was written)
    gbody = []
    for g in [n for n in top if n in members]:
        inner = [t[0] for t in c.tools if t[0] in members[g]]
        ipos = layout(inner, [(s, n) for n in inner for s in srcs[n]], 120, 42)
        spl, itxt = [], []
        for n in inner:
            itxt.append(_tool_text(tools[n], ref_in, spl, ipos[n], '\t\t\t\t'))
        xs = [p[0] for p in ipos.values()]
        ys = [p[1] for p in ipos.values()]
        w, h = max(xs) - min(xs) + 240, max(ys) - min(ys) + 120
        col = COLORS.get(g.split('_')[0], (0.5, 0.5, 0.5))
        outs_txt = ''.join('\t\t\t\tMainOutput%d = InstanceOutput { SourceOp = %s, Source = %s, },\n'
                           % (i + 1, lua_str(op), lua_str(src)) for i, (op, src) in enumerate(outs[g]))
        gbody.append(
            '\t\t%s = GroupOperator {\n\t\t\tCtrlWZoom = false,\n\t\t\tNameSet = true,\n'
            '\t\t\tOutputs = {\n%s\t\t\t},\n'
            '\t\t\tViewInfo = GroupInfo {\n\t\t\t\tPos = { %d, %d },\n'
            '\t\t\t\tFlags = { Expanded = false, AllowPan = false, AutoSnap = true, RemoveRouters = true },\n'
            '\t\t\t\tSize = { %d, %d, 63, 22 },\n\t\t\t\tDirection = "Horizontal",\n\t\t\t\tPipeStyle = "Direct",\n'
            '\t\t\t\tScale = 1,\n\t\t\t\tOffset = { %d, %d }\n\t\t\t},\n'
            '\t\t\tTools = ordered() {\n%s%s\t\t\t},\n'
            '\t\t\tColors = { TileColor = { R = %.3f, G = %.3f, B = %.3f }, },\n\t\t},\n'
            % (g, outs_txt, pos[g][0], pos[g][1], w, h, -min(xs) + 60, -min(ys) + 60, ''.join(itxt), ''.join(spl),
               col[0], col[1], col[2]))
    last = c.n - 1
    head = ('Composition {\n\tCurrentTime = 0,\n\tRenderRange = { 0, %d },\n\tGlobalRange = { 0, %d },\n' % (last, last) +
            '\tCurrentID = %d,\n\tPlaybackUpdateMode = 0,\n\tStereoMode = false,\n\tVersion = "DaVinci Resolve Studio 21.1.0.0014",\n'
            '\tSavedOutputs = 0,\n\tHeldTools = 0,\n\tDisabledTools = 0,\n\tLockedTools = 0,\n\tAudioOffset = 0,\n\tResumable = true,\n'
            '\tOutputClips = {\n\t},\n\tTools = ordered() {\n' % (len(c.tools) + len(members) + 10))
    tail = ('\t},\n\tFrames = {\n\t},\n\tPrefs = {\n\t\tComp = {\n\t\t\tFrameFormat = {\n\t\t\t\tWidth = %d,\n\t\t\t\tHeight = %d,\n'
            '\t\t\t\tRate = %d,\n\t\t\t\tDepthFull = 3,\n\t\t\t\tDepthPreview = 3,\n\t\t\t\tDepthInteractive = 3,\n\t\t\t},\n'
            '\t\t\tUnsorted = {\n\t\t\t\tGlobalEnd = %d\n\t\t\t},\n\t\t}\n\t},\n}\n' % (c.w, c.h, FPS, last))
    return head + ''.join(gbody) + ''.join(body) + mo + tail, members


def save(c, path, style='direct'):
    s, members = text(c, style)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)
    return path, members
