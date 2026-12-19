# pauses_x.py - adez 2026-12-04 revision: "tambahkan jeda interval agar videonya lebih mudah dipahami".
# Extra pause after phrases: comma +6 f (0.2 s), sentence end +12 f (0.4 s), section change +18 f (0.6 s), a few special.
# Visuals are not frozen: inside a pause window the scene clock runs at SLOW (30 %) speed, so motion keeps breathing,
# captions stay up, and the window is placed so the clock is back in sync exactly when the voice resumes:
#   scene time T(u) = u - sum_i min(max((1-SLOW)*(u - w_i), 0), E_i)       (u = new local frame, w_i = window start)
#   voice silence of E_i frames is inserted at original local frame v_i = f_i + SLOW*E_i/(1-SLOW)
# Writes pauses_x.json: scenes [n, N_new, start_new, N_old, start_old] + per scene pauses [w_new, E, f_orig, v_orig].
# Original timing stays in scenes_x_v1.json (scene scripts aNN.py keep their original frame numbers).
import json, math, os
G = os.path.dirname(os.path.abspath(__file__))
SLOW = 0.3
K = SLOW / (1 - SLOW)                   # orig frames advanced per pause frame inside the window
# (phrase end, global orig frame from words_x.json segments, extra frames)
PAUSES = [(95, 6), (180, 12), (273, 6), (375, 18), (479, 6), (574, 12), (649, 6), (690, 12), (724, 6), (793, 6), (850, 18),
          (947, 6), (1007, 12), (1074, 6), (1177, 12), (1272, 6), (1337, 18), (1360, 10), (1463, 6), (1529, 12), (1605, 6),
          (1690, 12), (1765, 6), (1815, 8), (1865, 18), (1898, 8), (2062, 10), (2326, 6), (2399, 12), (2488, 6), (2547, 6),
          (2612, 12), (2678, 8)]


def plan():
    v1 = os.path.join(G, 'scenes_x_v1.json')
    if not os.path.exists(v1):
        json.dump(json.load(open(os.path.join(G, 'scenes_x.json'))), open(v1, 'w'))
    SC = json.load(open(v1))
    seg = json.load(open(os.path.join(G, 'words_x.json')))['segments']
    starts = sorted(round(a * 30) for a, b, t in seg)
    env = vo_env()
    out, per, t_new = [], {}, 0
    for n, N, st in SC:
        loc = []
        for fe, E in PAUSES:
            if st <= fe < st + N:
                # the silence goes in at the quietest point of the gap between this phrase and the next one (still inside
                # this scene); the slow window starts K*E frames earlier so the scene clock is back in sync on the next word
                nxt = min([s for s in starts if s > fe] + [10 ** 6])
                lo, hi = fe + 1.0, min(nxt - 1.0, st + N - 1.0)
                cands = [lo + 0.25 * i for i in range(int((hi - lo) / 0.25) + 1)]
                vg = min(cands, key=lambda x: (round(env(x), 0), abs(x - (fe + 3))))
                v = vg - st; f = v - K * E
                assert f >= 0 and v <= N - 1, ('pause does not fit', n, fe)
                loc.append([round(f, 4), E, round(v, 4)])
        loc.sort(); acc = 0; ps = []
        for f, E, v in loc:
            w = f + acc
            if ps: assert w >= ps[-1][0] + ps[-1][1] / (1 - SLOW), ('windows overlap', n)
            ps.append([round(w, 4), E, f, v]); acc += E
        per[n] = ps
        out.append([n, N + acc, t_new, N, st]); t_new += N + acc
    return out, per


def vo_env():
    """VO level (dB) around an original global frame position (+-0.5 frame)"""
    import wave
    import numpy as np
    w = wave.open(os.path.join(os.path.dirname(G), 'audio', 'vo_full_norm.wav'))
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).astype(float).mean(1) / 32768
    def env(x):
        c = int(x * 1600); seg = a[max(0, c - 800):c + 800]
        return 20 * math.log10(math.sqrt(float((seg ** 2).mean()) if len(seg) else 0) + 1e-9)
    return env


def T(ps, u):
    return u - sum(min(max((1 - SLOW) * (u - w), 0), E) for w, E, f, v in ps)


def newf(ps, f):
    """new local frame where the scene clock reaches original frame f (for SFX)"""
    acc = 0
    for w, E, f0, v in ps:
        if f < f0: break
        if f <= v: return w + (f - f0) / SLOW
        acc += E
    return f + acc


def remap_expr(ps, x):
    """Fusion expression for T(x) (x = an expression string such as 'time' or '(time+150)')"""
    if not ps: return x
    return '(%s%s)' % (x, ''.join('-min(max(%g*(%s-%g),0),%g)' % (1 - SLOW, x, w, E) for w, E, f, v in ps))


if __name__ == '__main__':
    sc, per = plan()
    json.dump({'slow': SLOW, 'scenes': sc, 'pauses': {str(k): v for k, v in per.items()}}, open(os.path.join(G, 'pauses_x.json'), 'w'), indent=1)
    json.dump([[n, Nn, sn] for n, Nn, sn, No, so in sc], open(os.path.join(G, 'scenes_x.json'), 'w'))
    end = sc[-1][1] + sc[-1][2]
    print('new end frame', end, '= %.2f s (was %d)' % (end / 30.0, 2758))
    for n, Nn, sn, No, so in sc: print(n, No, '->', Nn, 'start', sn, per[n])
