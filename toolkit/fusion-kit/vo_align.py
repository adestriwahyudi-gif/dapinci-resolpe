# vo_align.py - phrase + word timings for a voice-over without a speech recogniser (none on this PC, and an online one
# would upload adez's audio). Same idea as words_x.py (Xiaomi), but the phrase boundaries are found automatically:
#   1. the script (01_Naskah_VO/*-final.txt) is split into phrases at , . : ? ! ; and every word gets a SPOKEN form
#      (numbers and units written out the way the Indonesian voice reads them) for a syllable count;
#   2. the voice-over is split into voiced runs at pauses (>= 80 ms below -42 dB, 10 ms frames);
#   3. dynamic programming puts each phrase boundary into one of the pauses so that every phrase gets a voiced time
#      close to (its syllables x the average speaking rate), preferring long pauses at sentence ends;
#   4. words are spread over the voiced time of their phrase in proportion to syllables.
# PINS (optional, per video): {phrase_index: start_seconds} forces a phrase start when the automatic choice is wrong.
# Output: words.json = {duration, segments:[[t0,t1,text,section,sentence]], words:[{seg,t0,t1,w}]}
import json, math, os, re, subprocess, sys
import numpy as np

SAT = ['nol', 'satu', 'dua', 'tiga', 'empat', 'lima', 'enam', 'tujuh', 'delapan', 'sembilan']


def terbilang(n):
    n = int(n)
    if n < 10: return SAT[n]
    if n == 10: return 'sepuluh'
    if n == 11: return 'sebelas'
    if n < 20: return SAT[n - 10] + ' belas'
    if n < 100: return SAT[n // 10] + ' puluh' + ('' if n % 10 == 0 else ' ' + SAT[n % 10])
    if n < 200: return 'seratus' + ('' if n == 100 else ' ' + terbilang(n - 100))
    if n < 1000: return SAT[n // 100] + ' ratus' + ('' if n % 100 == 0 else ' ' + terbilang(n % 100))
    if n < 2000: return 'seribu' + ('' if n == 1000 else ' ' + terbilang(n - 1000))
    if n < 10 ** 6: return terbilang(n // 1000) + ' ribu' + ('' if n % 1000 == 0 else ' ' + terbilang(n % 1000))
    if n < 10 ** 9: return terbilang(n // 10 ** 6) + ' juta' + ('' if n % 10 ** 6 == 0 else ' ' + terbilang(n % 10 ** 6))
    return terbilang(n // 10 ** 9) + ' miliar' + ('' if n % 10 ** 9 == 0 else ' ' + terbilang(n % 10 ** 9))


UNITS = {'mah': 'em a ha', 'mp': 'em pe', 'mm': 'mili meter', 'gb': 'ge be', 'tb': 'te be', 'hz': 'herts', 'fps': 'ef pe es',
         'k': 'ka', 'w': 'wat', 'cm': 'senti meter', 'nits': 'nits', 'x': 'kali'}
WORDS = {'9to5google': 'nain tu faif gugel', 'amoled': 'a mo led', 'led': 'el i di', 'usb': 'yu es bi', 'snapdragon': 'snep dragon',
         'gen': 'jen', 'iphone': 'ai fon', 'ipad': 'ai pet', 'tkdn': 'te ka de en', 'pixel': 'pik sel', "tom's": 'toms',
         'youtube': 'yu tub', 'android': 'en droid', 'play': 'plei', 'store': 'stor', 'reviewer': 'ri viu wer',
         'nothing': 'na thing', 'samsung': 'sam sung', 'galaxy': 'ge lek si', 'trifold': 'trai fold', 'vivo': 'vi vo',
         'zeiss': 'zais', 'telephoto': 'te le fo to', 'extender': 'eks ten der', 'kit': 'kit', 'phonearena': 'fon a ri na',
         'engadget': 'en ga jet', 'central': 'sen tral', 'grip': 'grip', 'tripod': 'trai pod', 'elite': 'e lit',
         'air': 'er', 'keyboard': 'ki bor', 'gimmick': 'gi mik', 'minimal': 'mi ni mal', 'phone': 'fon', 'pro': 'pro',
         'stylus': 'stai lus', 'zoom': 'zum', 'power': 'pa wer', 'jack': 'jek', 'audio': 'au di o', 'update': 'ap deit',
         'timer': 'tai mer', 'nonstop': 'non stop', 'ip48': 'ai pi empat delapan', 'ip65': 'ai pi enam lima',
         'ip68': 'ai pi enam delapan', 'ip69': 'ai pi enam sembilan', '(4a)': 'for ei', '4a': 'for ei', 'hp': 'ha pe',
         'hp-nya': 'ha pe nya', 'grip-nya': 'grip nya', 'zoom-nya': 'zum nya', 'android-nya': 'en droid nya'}


def spoken(w):
    """spoken form of one written word (lower case, may be several words)"""
    t = w.lower().strip('.,:;?!"()')
    t2 = w.lower().strip('.,:;?!"')
    if t2 in WORDS: return WORDS[t2]
    if t in WORDS: return WORDS[t]
    m = re.match(r'^rp([\d.]+)$', t)
    if m: return terbilang(int(m.group(1).replace('.', ''))) + ' rupiah'
    m = re.match(r'^(\d[\d.]*)(?:,(\d+))?([a-z]*)(-nya)?$', t)
    if m:
        ip, dec, unit, nya = m.groups()
        s = terbilang(int(ip.replace('.', '')))
        if dec: s += ' koma ' + ' '.join(SAT[int(d)] for d in dec)
        if unit: s += ' ' + UNITS.get(unit, ' '.join(unit))
        if nya: s += ' nya'
        return s
    m = re.match(r'^ke-(\d+)$', t)
    if m: return 'ke ' + terbilang(int(m.group(1)))
    return t.replace('-', ' ')


def syl(sp):
    n = 0
    for w in sp.split():
        w = re.sub(r'[^a-z]', '', w)
        w = re.sub(r'(ai|au|oi|ei)', 'A', w)
        n += max(1, len(re.findall(r'[aeiouA]', w)))
    return n


def read_script(path):
    """[(section, sentence_index, phrase_text, [(word, spoken)])] - phrases split after , . : ? ! ;"""
    out, sec, sent = [], '', 0
    for line in open(path, encoding='utf-8').read().splitlines():
        line = line.strip()
        if not line: continue
        m = re.match(r'^\[(\w+)\]$', line)
        if m: sec = m.group(1); continue
        cur = []
        for w in line.split():
            cur.append(w)
            if re.search(r'[,.:?!;]$', w):
                out.append((sec, sent, ' '.join(cur), [(x, spoken(x)) for x in cur]))
                if re.search(r'[.?!]$', w): sent += 1
                cur = []
        if cur:
            out.append((sec, sent, ' '.join(cur), [(x, spoken(x)) for x in cur])); sent += 1
    return out


def energy(mp3):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768
    n = len(x) // 160
    return 20 * np.log10(np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1) + 1e-12)), len(x) / 16000.0


def runs_of(db, thr=-42, min_pause=8):
    v = db >= thr; runs, st, gap = [], None, 0
    for k, on in enumerate(v):
        if on:
            if st is None: st = k
            elif gap >= min_pause: runs.append([st, k - gap]); st = k
            gap = 0
        elif st is not None: gap += 1
    if st is not None: runs.append([st, len(v) - gap])
    return [(s / 100.0, e / 100.0) for s, e in runs if e > s]


def align(phr, runs, pins=None):
    """phrase boundaries -> pause indices. Boundary b (between phrase b and b+1) sits in gap g (between run g and g+1)."""
    pins = pins or {}
    M, R = len(phr), len(runs)
    sy = [sum(syl(sp) for _, sp in p[3]) for p in phr]
    voiced = np.array([e - s for s, e in runs]); cv = np.concatenate([[0], np.cumsum(voiced)])
    rate = cv[-1] / float(sum(sy))
    gaps = [runs[g + 1][0] - runs[g][1] for g in range(R - 1)]
    cg = np.concatenate([[0], np.cumsum(gaps)]) if gaps else np.zeros(1)
    strong = [bool(re.search(r'[.?!:]$', p[2])) for p in phr]
    INF = 1e18
    # D[i][g]: phrases 0..i placed, phrase i ends at run g (inclusive)
    D = np.full((M, R), INF); BK = np.zeros((M, R), int)
    def pcost(i, r0, r1):
        d = cv[r1 + 1] - cv[r0]; e = sy[i] * rate
        c = 3.0 * math.log(max(d, 0.05) / e) ** 2
        inner = cg[r1] - cg[r0] if r1 > r0 else 0.0
        return c + 0.8 * inner
    def bcost(i, g):          # boundary after phrase i in gap g
        L = gaps[g]; return -(1.6 if strong[i] else 0.8) * math.log(max(L, 0.08) / 0.08)
    def pin_ok(i, r0):
        return i not in pins or abs(runs[r0][0] - pins[i]) < 0.12
    for r1 in range(R):
        if pin_ok(0, 0): D[0][r1] = pcost(0, 0, r1)
    for i in range(1, M):
        for r1 in range(i, R):
            best, arg = INF, -1
            for r0 in range(i, r1 + 1):
                prev = D[i - 1][r0 - 1]
                if prev >= INF or not pin_ok(i, r0): continue
                v = prev + bcost(i - 1, r0 - 1) + pcost(i, r0, r1)
                if v < best: best, arg = v, r0
            D[i][r1], BK[i][r1] = best, arg
    # last phrase must end at the last run
    ends = [R - 1]; i = M - 1; r1 = R - 1; bounds = []
    while i > 0:
        r0 = BK[i][r1]; bounds.append((r0, r1)); r1 = r0 - 1; i -= 1
    bounds.append((0, r1)); bounds.reverse()
    return bounds, rate, sy


def spread(tokens, runs):
    tot_v = sum(e - s for s, e in runs); sy = [syl(sp) for _, sp in tokens]; tot_s = float(sum(sy))
    def at(frac):
        x = frac * tot_v
        for s, e in runs:
            if x <= (e - s) + 1e-9: return s + x
            x -= (e - s)
        return runs[-1][1]
    out, c = [], 0
    for (disp, _), n in zip(tokens, sy):
        t0 = at(c / tot_s); c += n; t1 = at(c / tot_s); out.append((t0, t1, disp))
    return out


def run(script, mp3, out, pins=None, show=True):
    phr = read_script(script)
    db, dur = energy(mp3)
    runs = runs_of(db)
    bounds, rate, sy = align(phr, runs, pins)
    segs, words = [], []
    for i, ((r0, r1), p) in enumerate(zip(bounds, phr)):
        rr = runs[r0:r1 + 1]
        a, b = rr[0][0], rr[-1][1]
        segs.append([round(a, 3), round(b, 3), p[2], p[0], p[1]])
        for t0, t1, w in spread(p[3], rr):
            words.append({'seg': i, 't0': round(t0, 3), 't1': round(t1, 3), 'w': w})
        if show:
            d = sum(e - s for s, e in rr)
            print('%2d %-7s s%-2d %6.2f-%6.2f  rate %.2f  gap_after %s  %s' % (i, p[0], p[1], a, b, d / (sy[i] * rate),
                  ('%.2f' % (runs[r1 + 1][0] - b)) if r1 + 1 < len(runs) else '-', p[2]))
    json.dump({'duration': dur, 'segments': segs, 'words': words}, open(out, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    return segs, words


if __name__ == '__main__':
    pins = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
    run(sys.argv[1], sys.argv[2], sys.argv[3], {int(k): v for k, v in pins.items()})
