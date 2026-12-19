# vo_edit_poco.py - tighten the POCO M3 voice-over for the Short and make room for the comedy beats.
#   1. the take is sped up by TEMPO (ffmpeg atempo = WSOLA, pitch unchanged);
#   2. every pause between voiced runs gets a new length: comedy beats get the exact length in BEAT (room for the
#      cricket, drum roll, song, funeral march...), other pauses are only shortened (cap by punctuation);
#   3. pauses are cut or padded in their middle (5 ms fades), so no word edge is touched;
#   4. words_orig.json (vo_align on the original take) is mapped through the same time map -> words.json.
# python vo_edit_poco.py take.mp3 words_orig.json out.wav words.json
import json, re, subprocess, sys
import numpy as np
import vo_align

TEMPO = 1.15
SR = 48000
LEAD, TAIL = 0.10, 0.80
# final pause length after phrase i (index in words_orig.json segments)
BEAT = {1: 0.38, 7: 0.40, 8: 0.40, 10: 0.40, 11: 0.55, 14: 0.50, 15: 1.25, 19: 0.80, 20: 0.45, 26: 0.70, 27: 0.35,
        28: 1.00, 33: 0.30, 34: 6.44, 35: 0.45, 36: 2.27, 37: 0.30, 38: 0.40, 41: 0.35, 42: 0.40, 43: 0.35}
CAP_LINE, CAP_SENT, CAP_COMMA, CAP_INNER = 0.32, 0.26, 0.18, 0.15


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', 'atempo=%.4f' % TEMPO, '-ac', '1', '-ar', str(SR),
                          '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').copy()


def main(take, wjson, out_wav, out_json):
    w = json.load(open(wjson, encoding='utf-8'))
    segs = w['segments']
    db, dur = vo_align.energy(take)
    runs = vo_align.runs_of(db)                       # original-time voiced runs, same as the alignment used
    x = load(take)
    S = TEMPO
    # pauses = gaps between consecutive runs, in stretched time; find which phrase boundary (if any) each one is
    ends = {round(s[1], 2): i for i, s in enumerate(segs)}
    gaps = []
    for g in range(len(runs) - 1):
        a, b = runs[g][1], runs[g + 1][0]
        i = ends.get(round(a, 2))
        if i is not None and i + 1 < len(segs):
            txt = segs[i][2]
            if i in BEAT: tgt = BEAT[i]
            elif segs[i][3] != segs[i + 1][3]: tgt = min((b - a) / S, CAP_LINE)
            elif re.search(r'[.?!]$', txt): tgt = min((b - a) / S, CAP_SENT)
            else: tgt = min((b - a) / S, CAP_COMMA)
        else:
            tgt = min((b - a) / S, CAP_INNER)
        gaps.append((a / S, b / S, tgt, i))
    first, last = runs[0][0] / S, runs[-1][1] / S
    # build output + time map (src stretched time -> dst time), breakpoints at every kept piece
    pieces, tmap, t_out = [], [], 0.0
    def take_piece(s0, s1):
        nonlocal t_out
        i0, i1 = int(round(s0 * SR)), int(round(s1 * SR))
        seg = x[i0:i1].copy()
        f = min(240, len(seg) // 2)                      # 5 ms fades
        if f > 0:
            seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        tmap.append((s0, t_out)); pieces.append(seg); t_out += len(seg) / SR; tmap.append((s1, t_out))
    def silence(d):
        nonlocal t_out
        n = int(round(d * SR)); pieces.append(np.zeros(n, np.float32)); t_out += n / SR
    silence(LEAD)
    cur = first
    for a, b, tgt, i in gaps:
        L = b - a
        if tgt >= L:                                      # keep the whole gap, pad the middle
            m = (a + b) / 2
            take_piece(cur, m); silence(tgt - L); cur = m
        else:                                             # cut the middle
            take_piece(cur, a + tgt / 2); cur = b - tgt / 2
    take_piece(cur, last)
    silence(TAIL)
    y = np.concatenate(pieces)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                    out_wav], input=y.astype('<f4').tobytes(), check=True)
    src = np.array([p[0] for p in tmap]); dst = np.array([p[1] for p in tmap])
    def M(t):                                             # original time -> final time
        return float(np.interp(t / S, src, dst))
    w2 = {'duration': len(y) / SR,
          'segments': [[round(M(s[0]), 3), round(M(s[1]), 3)] + s[2:] for s in segs],
          'words': [dict(q, t0=round(M(q['t0']), 3), t1=round(M(q['t1']), 3)) for q in w['words']],
          'tempo': TEMPO, 'source': take}
    json.dump(w2, open(out_json, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    print('final %.2f s (take %.2f s, tempo %.2f)' % (len(y) / SR, dur, S))
    for k, s in enumerate(w2['segments']):
        nxt = w2['segments'][k + 1][0] - s[1] if k + 1 < len(segs) else w2['duration'] - s[1]
        print('%2d %s %6.2f-%6.2f  gap %.2f  %s' % (k, s[3], s[0], s[1], nxt, s[2]))


if __name__ == '__main__':
    main(*sys.argv[1:5])
