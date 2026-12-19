# mkscenes_oppo.py - scene plan for the Oppo A57 Short: one scene per script line ([L01]..[L15] in words.json).
# A cut sits LEAD seconds before the line's first word (default 0.15 s; longer where a sound has to land on the cut:
# the hit + tense music at 08 ("Tapi"), the reveal flash at 13), never earlier than 0.03 s after the previous line.
# Writes scenes.json = [[n, N_frames, start_frame], ...] at 30 fps.
import json, os
G = os.path.dirname(os.path.abspath(__file__))
LEAD = {15: 0.25}
TAIL = 0.75   # seconds held after the last word (loop back to the hook)
d = json.load(open(os.path.join(G, 'words.json'), encoding='utf-8'))
segs = d['segments']
firsts = [i for i, s in enumerate(segs) if i == 0 or s[3] != segs[i - 1][3]]
cuts = []
for j, i in enumerate(firsts):
    if j == 0: cuts.append(0); continue
    a = segs[i][0]; pe = segs[i - 1][1]
    cuts.append(int(round(max(pe + 0.03, a - LEAD.get(j + 1, 0.15)) * 30)))
end = int(round((segs[-1][1] + TAIL) * 30))
sc = [[j + 1, (cuts[j + 1] if j + 1 < len(cuts) else end) - f, f] for j, f in enumerate(cuts)]
json.dump(sc, open(os.path.join(G, 'scenes.json'), 'w'))
for (n, N, st), i in zip(sc, firsts):
    print('adegan %02d  start %4d  N %3d  (%5.2f s)  %s' % (n, st, N, N / 30.0, segs[i][2]))
print('end', end, '(%.2f s)' % (end / 30.0))
