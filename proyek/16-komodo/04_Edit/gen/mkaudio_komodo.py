# mkaudio_komodo.py - soundtrack of the Komodo Short (no voice-over: music + SFX carry the text cards).
#   python3 mkaudio_komodo.py --lib <Pustaka Audio copy> [--gen DIR] [--out DIR]
# Output (04_Edit/audio/komodo/): musik_1.wav (mystery bed, cards 1-8), musik_2.wav (curious bed from "ITU MITOS."),
# sfx_NN_kk_key.wav, items_komodo.json (frame, track, name per clip), mix_ref.wav.
# "TAPI..." (card 9) is a real silence: music cut + rewind glitch, the bed comes back on the MITOS stamp.
# Levels: music mean -24 dB RMS, SFX loudest 400 ms = REF + rel + 7 (REF -16), peaks <= -4 dBFS; the master goes to
# -14 LUFS / TP < -1 later (mkfinal after the Resolve render).
import argparse, json, math, os, re, subprocess
import numpy as np

SR, FPS = 48000, 30
SPF = SR // FPS
G0 = os.path.dirname(os.path.abspath(__file__)); P0 = os.path.dirname(os.path.dirname(G0))

# key -> (library path, max seconds or None)
X = {'teks': ('SFX/pop/pop_05_dry_pop_up_notification_alert_mixkit2356.mp3', 0.5),
     'tanya': ('SFX/ding_chime/ding_chime_08_explainer_video_game_reveal_mixkit235.mp3', 1.6),
     'langkah': ('SFX/langkah_kaki/langkah_kaki_04_footsteps_in_the_forest_ground_mixkit1230.mp3', 0.4),
     'kaget': ('SFX/lucu_kartun/lucu_kartun_02_boing_hit_sound_mixkit2894.mp3', 1.2),
     'boing': ('SFX/lucu_kartun/lucu_kartun_02_boing_hit_sound_mixkit2894.mp3', 1.2),
     'tetes': ('SFX/pop/pop_06_soap_bubble_sound_mixkit2925.mp3', 0.6),
     'bloop': ('SFX/pop/pop_06_soap_bubble_sound_mixkit2925.mp3', 0.6),
     'whoosh': ('SFX/whoosh/whoosh_05_fast_whoosh_transition_mixkit1490.mp3', 1.0),
     'gigit': ('SFX/impact_hit/impact_hit_07_strong_punches_to_the_body_mixkit2198.mp3', 0.6),
     'naik': ('SFX/riser_swell/riser_swell_07_short_sci_fi_swell_mixkit2669.mp3', 0.9),
     'naik_pendek': ('SFX/riser_swell/riser_swell_07_short_sci_fi_swell_mixkit2669.mp3', 0.5),
     'ding': ('SFX/ding_chime/ding_chime_12_ding_idea_mp3_fs407258.mp3', 1.2),
     'tetot': ('SFX/lucu_kartun/lucu_kartun_04_trombone_disappoint_mixkit744.mp3', 2.0),
     'rewind': ('SFX/glitch/glitch_07_glitch_sci_fi_rewind_transitio_mixkit1093.mp3', 1.1),
     'stempel': ('SFX/stamp/stamp_02_stamp_fs362624.mp3', -0.30),
     'puff': ('SFX/whoosh/whoosh_01_air_woosh_mixkit1489.mp3', 0.8),
     'magic': ('SFX/magic_sparkle/magic_sparkle_04_fairy_sparkle_whoosh_mixkit869.mp3', 1.2),
     'sparkle': ('SFX/magic_sparkle/magic_sparkle_12_item_sparkle_fs545238.mp3', 1.2),
     'turun': ('SFX/lucu_kartun/lucu_kartun_10_cartoon_falling_whistle_mixkit395.mp3', 1.5),
     'pop': ('SFX/pop/pop_04_bubble_pop_up_alert_notificati_mixkit2357.mp3', 0.6),
     'besi': ('SFX/whoosh/whoosh_09_metal_hit_woosh_mixkit1485.mp3', 1.2),
     'kling': ('SFX/ding_chime/ding_chime_05_cowbell_sharp_hit_mixkit1743.mp3', 1.0),
     'tarik': ('SFX/whoosh/whoosh_03_arrow_whoosh_mixkit1491.mp3', 0.6),
     'robek': ('SFX/lucu_kartun/lucu_kartun_06_funny_cartoon_fast_splat_mixkit2889.mp3', 0.8),
     'lari': ('SFX/langkah_kaki/langkah_kaki_03_running_through_the_forest_mixkit1232.mp3', 1.0),
     'pusing': ('SFX/lucu_kartun/lucu_kartun_09_cartoon_dazzle_hit_and_birds_mixkit746.mp3', 1.6),
     'tiktok': ('SFX/jam_tik_countdown/jam_tik_countdown_05_fast_wall_clock_ticking_mixkit1063.mp3', 1.6),
     'endus': ('SFX/whoosh/whoosh_01_air_woosh_mixkit1489.mp3', 0.5),
     'gedebuk': ('SFX/lucu_kartun/lucu_kartun_11_body_fall_wav_fs417994.mp3', 1.0),
     'ciprat': ('SFX/lucu_kartun/lucu_kartun_06_funny_cartoon_fast_splat_mixkit2889.mp3', 0.8),
     'denyut': ('SFX/heartbeat/heartbeat_01_human_single_heart_beat_mixkit490.mp3', 0.9),
     'salah': ('SFX/error_salah/error_salah_03_game_show_wrong_answer_buzz_mixkit950.mp3', 1.0),
     'kembung': ('SFX/lucu_kartun/lucu_kartun_01_cartoon_toy_whistle_mixkit616.mp3', 1.0),
     'pin': ('SFX/pop/pop_03_hard_pop_click_mixkit2364.mp3', 0.5),
     'kedip': ('SFX/ketik_keyboard/ketik_keyboard_12_cartoon_wink_magic_sparkle_wav_fs511485.mp3', 1.2)}
M1 = 'BGM/01_misteri/misteri_08_forest_treasure_alejandro_maga_a_a_m_mixkit138.mp3'
M2 = 'BGM/09_inspiratif_corporate/inspiratif_corporate_02_curiosity_diego_nava_mixkit480.mp3'
REF = -14.0
MUSIC_MEAN = -22.0


def db(v): return 10 ** (v / 20.0)


def dec(path, ss=0.0, t=None, ch=2):
    a = ['ffmpeg', '-v', 'error', '-ss', '%.4f' % ss] + (['-t', '%.4f' % t] if t else []) + ['-i', path]
    a += ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()


def write(path, x):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'pcm_s24le',
                    path], input=np.ascontiguousarray(x, '<f4').tobytes(), check=True)


def lufs(x):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af',
                        'ebur128=peak=true', '-f', 'null', '-'], input=np.ascontiguousarray(x, '<f4').tobytes(), capture_output=True)
    i = re.findall(rb'I:\s+(-?[\d.]+) LUFS', r.stderr); tp = re.findall(rb'Peak:\s+(-?[\d.]+) dBFS', r.stderr)
    return float(i[-1]), (float(tp[-1]) if tp else None)


def peak_db(x): return 20 * math.log10(max(float(np.max(np.abs(x))), 1e-9))


def mean_db(x): return 20 * math.log10(max(float(np.sqrt(np.mean(x ** 2))), 1e-9))


def loud400(x):
    w = int(0.4 * SR)
    if len(x) <= w: return mean_db(x)
    return max(mean_db(x[k:k + w]) for k in range(0, len(x) - w + 1, w // 8))


def fade(x, fin=0, fout=0):
    x = x.copy()
    if fin > 0: n = min(len(x), int(fin * SR)); x[:n] *= np.linspace(0, 1, n)[:, None]
    if fout > 0: n = min(len(x), int(fout * SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x


def onset(x, rel=-24.0):
    """seconds until the clip first gets within `rel` dB of its peak (so the hit lands on the frame)"""
    env = np.max(np.abs(x), 1); th = env.max() * db(rel)
    i = int(np.argmax(env > th)); return max(0.0, i / SR - 0.008)


def busy_curve(x, win=0.5):
    """RMS (dB) per `win` seconds"""
    w = int(win * SR); return [mean_db(x[k:k + w]) for k in range(0, len(x) - w, w)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gen', default=G0); ap.add_argument('--out', default=os.path.join(P0, '04_Edit', 'audio', 'komodo'))
    ap.add_argument('--lib', default=os.path.join(os.path.dirname(P0), 'Pustaka Audio'))
    ap.add_argument('--m1', type=float, default=None); ap.add_argument('--m2', type=float, default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    src = lambda s: os.path.join(a.lib, s)
    SC = json.load(open(os.path.join(a.gen, 'scenes.json')))
    K = {c['i']: c for c in json.load(open(os.path.join(a.gen, 'kartu.json'), encoding='utf-8'))}
    END = SC[-1][2] + SC[-1][1]
    ev = {n: json.load(open(os.path.join(a.gen, 'sfx', 'adegan_%02d.json' % n)))['sfx'] for n, N, s in SC}
    items = []

    def put(name, x, frame, track, label):
        fn = '%s.wav' % name; write(os.path.join(a.out, fn), x)
        items.append({'file': fn, 'frame': int(frame), 'frames': int(math.ceil(len(x) / SPF)), 'track': track, 'name': label})

    # ---------------- music: mystery bed until "TAPI...", silence, curious bed from the MITOS stamp
    tapi = K[9]['f0']; mitos = K[10]['f0'] + 1

    def music(path, off, f0, f1, fin, fout, name, label):
        L = (f1 - f0) * SPF
        x = dec(src(path), off, L / SR + 0.5)[:L]
        g = MUSIC_MEAN - mean_db(x[int(fin * SR):]); x = fade(x * db(g), fin, fout)
        put(name, x, f0, 1, label); print('%s frames %d-%d (%.1f s) from %.2f s, gain %.1f dB' % (label, f0, f1, (f1 - f0) / FPS, off, g))

    def first_full(path, need):
        """offset (s) where the track is already playing fully (skip a quiet intro)"""
        x = dec(src(path), 0, 40); c = busy_curve(x); top = max(c)
        for i, v in enumerate(c):
            if v > top - 9: return i * 0.5
        return 0.0
    o1 = a.m1 if a.m1 is not None else first_full(M1, tapi / FPS)
    o2 = a.m2 if a.m2 is not None else first_full(M2, (END - mitos) / FPS)
    music(M1, o1, 0, tapi + 3, 0.25, 0.10, 'musik_1', 'Musik Misteri')
    music(M2, o2, mitos, END, 0.05, 0.35, 'musik_2', 'Musik Penasaran')

    # ---------------- SFX
    busy = {}
    for n, N, s0 in SC:
        for k, e in enumerate(ev[n]):
            key = e[0]; path, md0 = X[key]
            md = e[3] / float(FPS) if len(e) > 3 and e[3] else md0   # scene files give the max length in frames
            raw = dec(src(path), 0, 8)
            off = onset(raw)
            fr = s0 + e[1]
            room = (END - fr) / FPS
            if md is not None and abs(md) > room: md = -room
            x = raw[int(off * SR):]
            if md and md < 0: x = fade(x[: int(-md * SR)], 0, 0.01)
            elif md: x = fade(x[: int(md * SR)], 0, md * 0.4)
            x = fade(x, 0.002, 0)
            g = min(REF + e[2] + 7 - loud400(x), -4.0 - peak_db(x)); x *= db(g)
            ln = int(math.ceil(len(x) / SPF)); tr = 2
            while any(not (fr + ln <= b0 or fr >= b1) for b0, b1 in busy.get(tr, [])): tr += 1
            busy.setdefault(tr, []).append((fr, fr + ln))
            put('sfx_%02d_%02d_%s' % (n, k, key), x, fr, tr, 'SFX %02d %s' % (n, key))

    mix = np.zeros(((END + 2 * FPS) * SPF, 2), np.float32)
    for it in items:
        x = dec(os.path.join(a.out, it['file'])); s0 = it['frame'] * SPF; mix[s0:s0 + len(x)] += x[: len(mix) - s0]
    mix = mix[: END * SPF]
    I, TP = lufs(mix); write(os.path.join(a.out, 'mix_ref.wav'), mix)
    json.dump({'fps': FPS, 'frames': END, 'items': items}, open(os.path.join(a.out, 'items_komodo.json'), 'w'), indent=1)
    print('items %d, tracks %s, mix %.2f s  %.1f LUFS  true peak %.1f dBFS' % (len(items), sorted({i['track'] for i in items}),
                                                                             len(mix) / SR, I, TP))
    for n, N, s0 in SC:
        seg = mix[s0 * SPF:(s0 + N) * SPF]
        print('  adegan %02d  %5.1f dB mean  %5.1f dB peak' % (n, mean_db(seg), peak_db(seg)))


if __name__ == '__main__':
    main()
