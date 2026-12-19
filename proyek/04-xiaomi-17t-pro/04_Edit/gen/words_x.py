# words_x.py - word timings for the Xiaomi 17T Pro voiceover (no ASR model on this PC; same method as the Huawei words_hw.py).
# The VO (91.92 s) is split at its real pauses (>= 80 ms, -42 dB, 10 ms frames); each pause-bounded segment gets its script
# phrase, and words are spread over the voiced time in proportion to the syllables of their SPOKEN form.
# Segment bounds were read from the energy profile on 2026-12-04 (see 02_Storyboard/storyboard.md for the scene plan).
# Output: words_x.json = {duration, segments:[[t0,t1,text]], words:[{seg,t0,t1,w}]} in seconds of voiceover.mp3.
import json, re, subprocess
import numpy as np

HERE = 'D:/Video Kerja/Xiaomi 17T Pro'
MP3 = HERE + '/01_Naskah_VO/voiceover.mp3'
OUT = HERE + '/04_Edit/gen/words_x.json'

SEGS = [  # (start, end, "display|spoken ...", {word_index: pinned_start_s})
    (0.11, 3.18, "Chipnya sama kayak HP|hape seharga hampir Rp15|lima_belas juta,", {}),
    (3.62, 6.01, "tapi HP|hape ini Rp3|tiga juta lebih murah.", {1: 3.92}),
    (6.62, 9.11, "Ada HP|hape yang chipnya Dimensity|dimensiti 9500,|sembilan_lima_ratus", {}),
    (9.44, 12.51, "sama kayak HP|hape lain yang harganya hampir Rp15|lima_belas juta.", {}),
    (12.98, 15.96, "Baterainya 7.000|tujuh_ribu mAh|em_a_ha jenis silikon-karbon,|silikon_karbon", {}),
    (16.28, 19.14, "tapi tebal HP-nya|hapenya cuma 8,25|delapan_koma_dua_lima milimeter.", {1: 16.54}),
    (19.50, 21.63, "Dipakai normal bisa tahan sampai 2|dua hari,", {}),
    (21.83, 23.01, "baru perlu dicas lagi.", {}),
    (23.37, 24.12, "Cas 100|seratus watt,|wat", {}),
    (24.42, 26.42, "15|lima_belas menit dapat 35|tiga_puluh_lima persen,", {}),
    (26.64, 28.35, "45|empat_puluh_lima menit langsung penuh.", {}),
    (28.78, 31.56, "Kamera zoom-nya|zumnya 50|lima_puluh MP|em_pe pakai lensa periskop,", {}),
    (31.90, 32.72, "zoom|zum 5|lima kali", {}),
    (32.88, 33.58, "tanpa pecah.", {}),
    (33.93, 35.81, "Zoom|zum 10|sepuluh kali hasilnya masih bagus,", {1: 34.26}),
    (36.08, 39.23, "dan bisa ditarik sampai 120|seratus_dua_puluh kali pakai AI.|ei_ai", {}),
    (39.56, 42.39, "Kamera utamanya 50|lima_puluh MP|em_pe dengan sensor besar,", {}),
    (42.63, 44.57, "bisa rekam video sampai 8K.|delapan_ka", {}),
    (45.10, 45.34, "Tapi", {}),
    (45.78, 48.78, "kamera sudut lebarnya cuma 12|dua_belas MP,|em_pe", {}),
    (49.06, 50.97, "paling lemah dibanding dua kamera lainnya.", {}),
    (51.37, 53.51, "Colokannya masih USB|yu_es_bi 2.0,|dua_koma_nol", {}),
    (53.76, 56.32, "jadi mindahin video besar ke laptop lebih lama.", {5: 55.38}),
    (56.73, 58.83, "Speakernya|spikernya cuma enak di volume sedang,", {}),
    (59.13, 60.50, "dan bobotnya lumayan berat,", {}),
    (60.77, 62.16, "219|dua_ratus_sembilan_belas gram.", {}),
    (62.56, 63.28, "Harganya", {}),
    (63.65, 68.72, "Rp11.999.000|sebelas_juta_sembilan_ratus_sembilan_puluh_sembilan_ribu untuk 256|dua_ratus_lima_puluh_enam GB,|ge_be", {}),
    (69.07, 69.56, "dan", {}),
    (69.83, 74.95, "Rp12.999.000|dua_belas_juta_sembilan_ratus_sembilan_puluh_sembilan_ribu untuk 512|lima_ratus_dua_belas GB.|ge_be", {}),
    (75.37, 75.83, "Kenalin,", {}),
    (76.21, 77.53, "Xiaomi|syaomi 17T|tujuh_belas_ti Pro,|pro", {}),
    (77.80, 79.98, "versi paling tinggi dari seri 17T.|tujuh_belas_ti", {}),
    (80.24, 82.94, "Diluncurkan di Jakarta 2|dua Juni 2026,|dua_ribu_dua_puluh_enam", {}),
    (83.16, 84.90, "lensanya dikerjakan bareng Leica,|laika", {}),
    (85.13, 87.05, "merek kamera legendaris dari Jerman.", {}),
    (87.30, 89.25, "Pantes banyak yang buru-buru|buru_buru pengin beli,", {}),
    (89.57, 91.67, "soalnya...", {}),
]


def syl(w):
    w = re.sub(r'[^a-z]', '', w.lower())
    w = re.sub(r'(ai|au|oi|ei)', 'A', w)
    return max(1, len(re.findall(r'[aeiouA]', w)))


def energy_db():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP3, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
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
            if st is None: st = k
            elif gap >= min_pause: runs.append([st, k - gap]); st = k
            gap = 0
        elif st is not None: gap += 1
    if st is not None: runs.append([st, len(v) - gap])
    r = [((i0 + s) / 100.0, (i0 + e) / 100.0) for s, e in runs if e > s]
    return r or [(a, b)]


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


def clip_runs(runs, a, b):
    out = [(max(s, a), min(e, b)) for s, e in runs if e > a and s < b]
    return [(s, e) for s, e in out if e - s > 0.005] or [(a, b)]


def main():
    db, dur = energy_db(); words, segs = [], []
    for si, (a, b, text, pins) in enumerate(SEGS):
        toks = []
        for t in text.split():
            disp, sp = (t.split('|', 1) + [None])[:2]
            toks.append((disp, (sp or disp).replace('_', ' ')))
        runs = voiced_runs(db, a, b); cuts = sorted(pins.items())
        bounds = [(0, a)] + cuts + [(len(toks), b)]; res = []
        for (k0, t0), (k1, t1) in zip(bounds[:-1], bounds[1:]):
            if k1 > k0: res += spread(toks[k0:k1], clip_runs(runs, t0, t1))
        if res: res[0] = (a, res[0][1], res[0][2])
        for t0, t1, w in res: words.append({'seg': si, 't0': round(t0, 3), 't1': round(t1, 3), 'w': w})
        segs.append([a, b, ' '.join(d for d, _ in toks)])
    json.dump({'duration': dur, 'segments': segs, 'words': words}, open(OUT, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    return words


if __name__ == '__main__':
    ws = main(); seg = -1
    for x in ws:
        if x['seg'] != seg:
            seg = x['seg']; print(); print('[%d]' % seg, end=' ')
        print('%s@%.2f' % (x['w'], x['t0']), end=' ')
    print()
