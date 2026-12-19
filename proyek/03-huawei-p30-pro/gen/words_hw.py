# words_hw.py - word timings for the Huawei P30 Pro voiceover (no ASR model on this PC).
# Method (same idea as the Nokia/kedai words_id.py): the VO is split at real pauses (>=80 ms), each pause-bounded
# segment gets its known script phrase, and words are spread over the VOICED time in proportion to the syllables of
# their SPOKEN form ("2019" = "dua ribu sembilan belas"). On top of that, fricative anchors (/s/, /tS/, /dZ/, /f/
# found in the 4-10 kHz band) pin the start of selected words, so long segments do not drift.
# Note: the script's "Serius!" (end of HOOK) is NOT spoken in voiceover.mp3; its place is the 5.48-5.95 s pause.
# Output: words_hw.json = {duration, segments:[[t0,t1,text]], words:[{seg,t0,t1,w}]} in seconds of voiceover.mp3.
import json, re, subprocess
import numpy as np

HERE = 'D:/Video Kerja/Huawai P30 Pro'
MP3 = HERE + '/voiceover.mp3'
OUT = HERE + '/gen/words_hw.json'

# (start, end, "display|spoken ...", {word_index: pinned_start_s})
SEGS = [
    (0.05, 3.58, "HP|hape keluaran 2019|dua_ribu_sembilan_belas ini bisa motret dari jauh banget,", {3: 1.52, 4: 1.88, 7: 2.82}),
    (3.77, 5.48, "dan bikin malam kelihatan kayak sore.", {5: 5.04}),
    (5.95, 7.08, "Tahun 2019,|dua_ribu_sembilan_belas", {1: 6.15}),
    (7.13, 10.56, "ada HP|hape yang kameranya bisa ngintip sampai 50|lima_puluh kali lebih dekat.", {4: 8.33, 6: 8.96}),
    (10.93, 12.47, "Rahasianya kamera periskop,", {2: 11.95}),
    (12.72, 14.91, "lensanya tidur menyamping di dalam badan HP.|hape", {}),
    (15.18, 15.97, "Zoom|zum 5|lima kali", {}),
    (16.07, 16.83, "tanpa pecah,", {1: 16.44}),
    (16.97, 19.26, "waktu HP|hape mahal lain rata-rata cuma 2|dua kali.", {5: 18.50}),
    (19.58, 21.60, "Kamera utamanya 40|empat_puluh MP,|megapiksel", {3: 21.00}),
    (21.75, 22.88, "sensornya beda sendiri,", {2: 22.45}),
    (23.05, 24.58, "nangkep cahaya lebih banyak.", {1: 23.36}),
    (24.88, 25.45, "Hasilnya?", {}),
    (25.63, 28.43, "Foto di tempat gelap bisa kelihatan terang kayak sore hari.", {4: 26.59, 8: 27.87}),
    (28.72, 31.01, "Baterainya 4.200|empat_ribu_dua_ratus mAh,|em_a_ha", {2: 30.25}),
    (31.19, 32.04, "cas 40|empat_puluh watt,|wat", {}),
    (32.26, 34.68, "30|tiga_puluh menit langsung terisi 70|tujuh_puluh persen.", {2: 33.25, 3: 33.60, 5: 34.25}),
    (34.87, 38.14, "Bahkan bisa ngecas HP|hape lain cuma dengan ditempel di punggungnya.", {1: 35.44, 2: 35.66, 5: 36.61}),
    (38.55, 39.09, "Tapi", {}),
    (39.16, 41.92, "layarnya masih Full|ful HD|eicdi dan 60|enam_puluh Hz,|herts", {1: 40.12, 2: 40.38, 6: 41.62}),
    (42.03, 43.87, "belum yang mulus kayak HP|hape sekarang.", {3: 42.86, 5: 43.32}),
    (44.13, 45.27, "Lubang headset|hedset nggak ada,", {1: 44.42}),
    (45.42, 48.18, "dan memori tambahannya pakai kartu khusus.", {5: 47.68}),
    (48.42, 50.81, "Update|apdet sistemnya juga cuma sampai Android|endroid 10.|sepuluh", {1: 48.68, 3: 49.46, 4: 49.66, 6: 50.22}),
    (50.99, 52.49, "Ketinggalan jauh sekarang.", {2: 52.00}),
    (52.77, 54.04, "Dulu harganya", {}),
    (54.17, 57.34, "Rp12.999.000.|dua_belas_juta_sembilan_ratus_sembilan_puluh_sembilan_ribu_rupiah", {}),
    (57.59, 60.03, "Sekarang bekasnya sekitar Rp3|tiga jutaan.", {1: 58.25, 2: 58.59}),
    (60.41, 60.95, "Kenalin,", {}),
    (61.00, 61.50, "Huawei|hwawei", {}),
    (61.61, 62.49, "P30|pi_thirti Pro.|pro", {1: 62.24}),
    (62.75, 66.99, "Masuk Indonesia April 2019,|dua_ribu_sembilan_belas kameranya hasil kerja bareng Leica.|laika",
     {1: 63.00, 3: 63.95, 4: 64.90, 5: 65.72}),
    (67.21, 69.29, "Sempat jadi raja foto malam dan zoom,|zum", {}),
    (69.38, 72.57, "sebelum nasib Huawei|hwawei berubah karena larangan dagang Amerika.", {1: 69.85}),
    (72.85, 76.50, "Kalau nemu unit mulus di harga segitu, kalian berani ambil buat ponsel kedua?",
     {4: 73.80, 6: 74.14, 11: 75.85}),
    (76.76, 77.59, "Tulis di komentar!", {1: 77.00}),
]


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
    return 20 * np.log10(e), len(x) / 16000.0


def voiced_runs(db, a, b, thr=-42, min_pause=6):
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
    r = [((i0 + s) / 100.0, (i0 + e) / 100.0) for s, e in runs if e > s]
    return r or [(a, b)]


def spread(tokens, runs):
    tot_v = sum(e - s for s, e in runs)
    sy = [syl(sp) for _, sp in tokens]
    tot_s = float(sum(sy))

    def at(frac):
        x = frac * tot_v
        for s, e in runs:
            if x <= (e - s) + 1e-9:
                return s + x
            x -= (e - s)
        return runs[-1][1]
    out, c = [], 0
    for (disp, _), n in zip(tokens, sy):
        t0 = at(c / tot_s); c += n; t1 = at(c / tot_s)
        out.append((t0, t1, disp))
    return out


def clip_runs(runs, a, b):
    out = [(max(s, a), min(e, b)) for s, e in runs if e > a and s < b]
    return [(s, e) for s, e in out if e - s > 0.005] or [(a, b)]


def main():
    db, dur = energy_db()
    words, segs = [], []
    for si, (a, b, text, pins) in enumerate(SEGS):
        toks = []
        for t in text.split():
            disp, sp = (t.split('|', 1) + [None])[:2]
            toks.append((disp, (sp or disp).replace('_', ' ')))
        runs = voiced_runs(db, a, b)
        cuts = sorted(pins.items())
        bounds = [(0, a)] + cuts + [(len(toks), b)]
        res = []
        for (k0, t0), (k1, t1) in zip(bounds[:-1], bounds[1:]):
            if k1 > k0:
                res += spread(toks[k0:k1], clip_runs(runs, t0, t1))
        if res:
            res[0] = (a, res[0][1], res[0][2])  # the segment onset (pause end) is the first word's start
        for t0, t1, w in res:
            words.append({'seg': si, 't0': round(t0, 3), 't1': round(t1, 3), 'w': w})
        segs.append([a, b, ' '.join(d for d, _ in toks)])
    json.dump({'duration': dur, 'segments': segs, 'words': words}, open(OUT, 'w', encoding='utf-8'),
              indent=0, ensure_ascii=False)
    return words


if __name__ == '__main__':
    ws = main()
    seg = -1
    for x in ws:
        if x['seg'] != seg:
            seg = x['seg']; print()
            print('[%d]' % seg, end=' ')
        print('%s@%.2f' % (x['w'], x['t0']), end=' ')
    print()
