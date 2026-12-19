# mkscenes.py [split_phrase_index ...] - scene plan from words.json: one scene per sentence (plus extra cuts at the
# given phrase indices). A cut sits 0.15 s before the first word (never earlier than 0.03 s after the previous
# phrase), so the new picture lands just before the voice. Writes scenes.json = [[n, N_frames, start_frame], ...].
import json, os, sys
G = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(G, 'words.json'), encoding='utf-8'))
segs = d['segments']; extra = {int(x) for x in sys.argv[1:]}
if not extra and os.path.exists(os.path.join(G, 'scene_splits.json')):
    extra = set(json.load(open(os.path.join(G, 'scene_splits.json'))))
firsts = [i for i, s in enumerate(segs) if i == 0 or s[4] != segs[i - 1][4] or i in extra]
cuts = []
for j, i in enumerate(firsts):
    if j == 0: cuts.append(0); continue
    a = segs[i][0]; pe = segs[i - 1][1]
    cuts.append(int(round(max(pe + 0.03, a - 0.15) * 30)))
end = int(round(d['duration'] * 30))
sc = [[j + 1, (cuts[j + 1] if j + 1 < len(cuts) else end) - f, f] for j, f in enumerate(cuts)]
json.dump(sc, open(os.path.join(G, 'scenes.json'), 'w'))
if extra: json.dump(sorted(extra), open(os.path.join(G, 'scene_splits.json'), 'w'))
for (n, N, st), i in zip(sc, firsts):
    print('adegan %02d  start %4d  N %3d  (%.2f s)  %s' % (n, st, N, N / 30.0, segs[i][2]))
print('end', end)
