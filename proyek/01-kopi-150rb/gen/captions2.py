# captions2.py - 2-word captions WITHOUT big expressions (one Text+ per chunk, Size keyframes = pop + visibility)
# Importing a comp with a 7 KB iif() expression froze Resolve for ~25 min, so every chunk is its own Text+ whose
# Size pops (0.85 -> 1.10 -> 0.98 -> 1.0) when it appears; its Merge Blend (0/1 keyframes) shows/hides it.
# Chunk times come from the word timings of adez's ElevenLabs narration (words_id.json, see words_id.py).
import sys, json, re
sys.path.insert(0, '/mnt/project-files/resolve-anim/gen')
from fgen import *
from timing import SHOTS

WORDS = '/mnt/project-files/resolve-anim/gen/words_id.json'
# spoken number words -> one caption token (easier to read, matches the prices on the menu board)
NUMBERS = [('seratus lima puluh ribu', '150 ribu'), ('dua puluh lima ribu', '25 ribu'), ('dua puluhan ribu', '20-an ribu'),
           ('sepuluh ribu', '10 ribu'), ('seribu', '1.000'),
           # word groups that must stay on one caption
           ('dua kali lipat', 'dua kali lipat'), ('angka pertama', 'angka pertama'), ('bang jago', 'Bang Jago'), ('bu rina', 'Bu Rina')]
JOIN_MAX = 14   # a word may share a caption with a following group if the text stays this short
LEAD = 2        # frames a chunk appears before its first word
HOLD = 0.4      # s a segment's last chunk stays after the voice stops
MIN_GAP = 8     # frames: shorter blanks between chunks are closed


def clean(w):
    return re.sub(r'[",.:;]', '', w)


def tokens(words):
    """merge number words into one token: [(t0, t1, text, seg)]"""
    out, i = [], 0
    while i < len(words):
        for spoken, shown in NUMBERS:
            k = len(spoken.split())
            grp = words[i:i + k]
            if len(grp) == k and ' '.join(clean(w['w']).lower() for w in grp) == spoken and len(set(w['seg'] for w in grp)) == 1:
                tail = re.sub(r'^[^?!]*', '', grp[-1]['w'].replace('"', ''))
                out.append((grp[0]['t0'], grp[-1]['t1'], shown + tail, grp[0]['seg'], 2, bool(re.search(r'[,.:;?!]', grp[-1]['w']))))
                i += k
                break
        else:
            w = words[i]
            out.append((w['t0'], w['t1'], re.sub(r'[",.:;]', '', w['w']), w['seg'], 1, bool(re.search(r'[,.:;?!]', w['w']))))
            i += 1
    return out  # (t0, t1, text, seg, weight, ends_clause)


def group(toks, words_per=2):
    """2 words per caption; a number/name group fills a caption on its own; never across a comma"""
    groups, cur, wt = [], [], 0
    for t in toks:
        if cur and t[4] > 1 and len(' '.join(x[2] for x in cur + [t])) > JOIN_MAX:
            groups.append(cur); cur, wt = [], 0
        cur.append(t); wt += t[4]
        if wt >= words_per or t[5]:
            groups.append(cur); cur, wt = [], 0
    if cur:
        groups.append(cur)
    # a dangling short word joins the previous caption (unless a comma separates them)
    if len(groups) > 1 and len(groups[-1]) == 1 and groups[-1][0][4] == 1 and len(groups[-1][0][2]) <= 6 and not groups[-2][-1][5]:
        groups[-2] = groups[-2] + groups[-1]
        groups.pop()
    return groups


def chunk_windows(words_per=2):
    d = json.load(open(WORDS))
    segs = {}
    for t in tokens(d['words']):
        segs.setdefault(t[3], []).append(t)
    seg_end = {w['seg']: w['seg_t1'] for w in d['words']}
    chunks = []  # (start_frame, seg, text)
    for si in sorted(segs):
        for g in group(segs[si], words_per):
            chunks.append((int(round(g[0][0] * FPS)) - LEAD, si, ' '.join(t[2] for t in g)))
    wins = []
    for i, (f, si, s) in enumerate(chunks):
        nxt = chunks[i + 1][0] if i + 1 < len(chunks) else None
        if nxt is not None and chunks[i + 1][1] == si:
            end = nxt
        else:
            end = int(round((seg_end[si] + HOLD) * FPS))
            if nxt is not None and (nxt - end < MIN_GAP or end > nxt):
                end = nxt
        wins.append((max(f, 0), end, s))
    return wins


def size_anim(t0, t1, n, S):
    """pop when the chunk appears (never 0: visibility is handled by the Merge Blend)"""
    if t0 < 0:
        return S
    keys = [(t0 + dt, S * k) for dt, k in [(0, 0.85), (2, 1.10), (4, 0.98), (6, 1.0)] if t0 + dt < n]
    return Anim(keys, 'linear') if len(keys) > 1 else S


def blend_anim(t0, t1, n):
    keys = []
    if t0 >= 1:
        keys += [(t0 - 1, 0.0), (t0, 1.0)]
    else:
        keys += [(0, 1.0)]
    if t1 < n:
        keys += [(t1 - 1, 1.0), (t1, 0.0)]
    else:
        keys += [(n - 1, 1.0)]
    d = {}
    for f, v in keys:
        d[f] = v
    return Anim(sorted(d.items()), 'linear')


def build_shot(start, n, size=0.11, y=0.30, wins=None, outline=0.14):
    wins = wins if wins is not None else chunk_windows()
    c = Comp(n)
    base = bg(c, 'CapBase', W, H, (0, 0, 0), alpha=0.0)
    cur = base
    used = []
    for k, (a, b, s) in enumerate(wins):
        t0, t1 = a - start, b - start
        if t1 <= 0 or t0 >= n:
            continue
        S = min(size, 950.0 / (330.0 * max(len(s), 1)))  # test 3: Size 0.058 = ~18 px per char, keep lines < 950 px
        t = text(c, 'Cap%02d' % k, s, W, H, (0.5, y), S, 'Poppins', 'Bold', (1, 1, 1), shadow=(0.0, -0.005, 7, 0.85),
                 outline=(outline, (0, 0, 0)) if outline else None)
        if outline:
            c.set(t, 'OutsideOnly2', 1)
        c.set(t, 'Size', size_anim(t0, t1, n, S))
        cur = c.add('Merge', 'CapM%02d' % k, {'Background': Conn(cur), 'Foreground': Conn(t), 'PerformDepthMerge': 0,
                                              'Blend': blend_anim(t0, t1, n)})
        used.append((t0, t1, s))
    c.output(cur)
    return c, used


if __name__ == '__main__':
    wins = chunk_windows()
    for name, st, n in SHOTS:
        c, used = build_shot(st, n, wins=wins)
        p = c.save('/mnt/project-files/resolve-anim/comps/cap_%s.comp' % name)
        print(p, len(used), 'chunks', used[:3])
