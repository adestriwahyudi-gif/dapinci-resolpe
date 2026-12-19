# words_id.py - word timings for adez's ElevenLabs Indonesian narration (no ASR model available here):
# per silence-detected speech segment, the known script phrase is spread over the VOICED time (pauses >=120 ms
# below -40 dB removed, breath blips at the segment start skipped) in proportion to syllables; commas/colons are
# snapped to the nearest real pause. Writes words_id.json = [{seg, t0, t1, w}] in seconds of the audio file.
import re, json, subprocess, sys
import numpy as np

MP3 = '/mnt/user-data/uploads/hearth/85999474-c0ab-4385-9c65-a4cb159f1693/85999474-c0ab-4385-9c65-a4cb159f1693.mp3'
OUT = '/mnt/project-files/resolve-anim/gen/words_id.json'
PH = ["Kedai kecil ini memasang kopi seharga seratus lima puluh ribu.",
      "Padahal menu lainnya cuma dua puluhan ribu.",
      "Menu mustahil itu sengaja ditulis paling besar, di papan paling atas.",
      "Bang Jago, pemilik kafe di seberang, langsung tertawa.",
      "\"Siapa yang mau bayar seratus lima puluh ribu buat segelas kopi?\"",
      "Demi menarik pembeli, kafenya pasang promo kopi sepuluh ribu.",
      "Sebulan berlalu.",
      "Kopi seratus lima puluh ribu itu cuma laku tiga gelas.",
      "Bang Jago datang sambil menyeringai:",
      "\"Menu konyolmu gagal total!\"",
      "Bu Rina diam saja,",
      "lalu memutar layar kasirnya.",
      "Omzet kedai kecil itu justru dua kali lipat dari kafe sebelah.",
      "Rahasianya ada di kopi dua puluh lima ribu di sebelahnya.",
      "Kopi itu terjual lebih dari seribu gelas.",
      "Dalam psikologi bisnis, ini disebut efek jangkar.",
      "Otak kita memakai angka pertama yang kita lihat sebagai patokan.",
      "Tanpa pembanding, kopi dua puluh lima ribu terasa mahal.",
      "Setelah melihat seratus lima puluh ribu, harganya terasa murah.",
      "Menu termahal tidak dibuat untuk dijual,",
      "tapi untuk membuat menu lain terlihat murah.",
      "Dan Bang Jago baru sadar,",
      None,  # breath
      "jebakan itu sudah bekerja sejak hari pertama."]


def syl(w):
    w = re.sub(r'[^a-z]', '', w.lower())
    w = re.sub(r'(ai|au|oi|ei)', 'A', w)
    return max(1, len(re.findall(r'[aeiouA]', w)))


def energy_db():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP3, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    x = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768
    n = len(x) // 160
    e = np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(e), len(x) / 16000.0  # 10 ms frames


def segments(dur, noise=-38, d=0.25):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', MP3, '-af', 'silencedetect=noise=%ddB:d=%s' % (noise, d), '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
    segs, t = [], 0.0
    for a, b in zip(st, en):
        if a > t:
            segs.append((t, a))
        t = b
    if t < dur - 0.05:
        segs.append((t, dur))
    return segs


def voiced_runs(db, a, b, thr=-40, min_pause=12):
    """voiced islands [(t0,t1)] inside [a,b] separated by pauses >= min_pause frames"""
    i0, i1 = int(round(a * 100)), int(round(b * 100))
    v = db[i0:i1] >= thr
    runs, st, gap = [], None, 0
    for k, on in enumerate(v):
        if on:
            if st is None:
                st = k
            elif gap >= min_pause:
                runs.append([st, k - gap]); st = k
            gap = 0
        elif st is not None:
            gap += 1
    if st is not None:
        runs.append([st, len(v) - gap])
    return [((i0 + s) / 100.0, (i0 + e) / 100.0) for s, e in runs if e > s]


def speech_start(db, a, b):
    """skip mouth clicks before a quote: 40-70 ms voiced blips (15.2 / 15.4 s, 30.9 / 31.1 s) split at 50 ms gaps;
    a real first syllable lasts longer ("ta" of "tapi" at 65.07 s is 140 ms)"""
    fine = voiced_runs(db, a, b, min_pause=5)
    while len(fine) > 1 and fine[0][1] - fine[0][0] < 0.09:
        fine.pop(0)
    return fine[0][0] if fine else a


def spread(words, runs):
    """map cumulative syllables of words onto voiced time runs -> [(t0,t1,w)]"""
    tot_v = sum(e - s for s, e in runs)
    sy = [syl(w) for w in words]
    tot_s = float(sum(sy))

    def at(frac):
        x = frac * tot_v
        for s, e in runs:
            if x <= (e - s) + 1e-9:
                return s + x
            x -= (e - s)
        return runs[-1][1]
    out, c = [], 0
    for w, n in zip(words, sy):
        t0 = at(c / tot_s)
        c += n
        t1 = at(c / tot_s)
        # a word never starts inside a pause: at(frac) already lands on voiced time
        out.append((t0, t1, w))
    return out


def align(phrase, runs):
    words = phrase.split()
    # split into comma/colon parts and snap each boundary to the pause closest to its syllable-proportional spot
    parts, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[,:;]["]?$', w):
            parts.append(cur); cur = []
    if cur:
        parts.append(cur)
    if len(parts) == 1 or len(runs) == 1:
        return spread(words, runs)
    sy_tot = float(sum(syl(w) for w in words))
    tot_v = sum(e - s for s, e in runs)
    res, ri, acc = [], 0, 0
    for pi, p in enumerate(parts):
        if pi == len(parts) - 1:
            res += spread(p, runs[ri:]); break
        acc += sum(syl(w) for w in p)
        # voiced time position expected for this boundary
        want = acc / sy_tot * tot_v
        best, bestd, cum = None, 1e9, 0.0
        for k in range(ri, len(runs) - 1):
            cum_k = sum(e - s for s, e in runs[:k + 1])
            d = abs(cum_k - want)
            if d < bestd:
                best, bestd = k, d
        if best is None or bestd > 0.6:
            # no pause near: fall back to plain proportional spread of the whole remainder
            rest = [w for q in parts[pi:] for w in q]
            res += spread(rest, runs[ri:]); return res
        res += spread(p, runs[ri:best + 1])
        ri = best + 1
    return res


def main():
    db, dur = energy_db()
    segs = segments(dur)
    assert len(segs) == len(PH), (len(segs), len(PH))
    out = []
    for i, ((a, b), ph) in enumerate(zip(segs, PH)):
        if ph is None:
            continue
        # only the quoted lines start with breath + mouth clicks; elsewhere short first islands are real syllables
        # separated by stop closures ("O-ta-k ki-ta" at 51.68 s)
        runs = voiced_runs(db, speech_start(db, a, b) if ph.startswith('"') else a, b)
        for t0, t1, w in align(ph, runs):
            out.append({'seg': i, 'seg_t0': round(a, 3), 'seg_t1': round(b, 3), 't0': round(t0, 3), 't1': round(t1, 3), 'w': w})
    json.dump({'duration': dur, 'segments': segs, 'words': out}, open(OUT, 'w'), indent=0, ensure_ascii=False)
    return out


if __name__ == '__main__':
    ws = main()
    seg = -1
    for x in ws:
        if x['seg'] != seg:
            seg = x['seg']; print()
            print('[%d] %.2f-%.2f' % (seg, x['seg_t0'], x['seg_t1']), end=' ')
        print('%s@%.2f(f%d)' % (x['w'], x['t0'], round(x['t0'] * 30)), end=' ')
    print()
