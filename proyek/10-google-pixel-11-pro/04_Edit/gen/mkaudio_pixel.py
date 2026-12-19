# mkaudio_pixel.py - the whole soundtrack of the Google Pixel 11 Pro cinematic Short as ready clips + a placement list.
#   python mkaudio_pixel.py [--gen DIR] [--vo FILE] [--out DIR] [--lib DIR] [--tag v1]
# Default paths come from this file's place (<video>/04_Edit/gen). Output (04_Edit/audio/pixel/):
#   vo_pixel.wav        adez's VO as-is (timing untouched), levelled to -16 LUFS (HPF 80 Hz, 3:1, limiter)
#   musik_1.wav         Digital Clouds (from 6.16 s): enters at scene 02, stops at the cut into scene 08 (0.3 s of
#                       silence before "Tapi")
#   musik_2.wav         Sci-Fi Score (from 14.08 s): enters with the impact on "Tapi" (08), stops just before the reveal
#   musik_3.wav         Better Times are Coming (from 35.97 s, on the beat): reveal (13) to the end, fades out
#   sfx_NN_kk_key.wav   every sound effect the scene scripts asked for (gen/sfx/adegan_NN.json), trimmed + levelled
#   items_pixel.json    [{file, frame, frames, track, name}] record frames from 0, tracks A1 VO, A2 music, A3+ SFX
#   mix_ref.wav         reference mix of everything (checks only)
# Scene 01 has no music (drone + vibration + riser), the hook. Levels stay ~2 dB under delivery so the Resolve mix
# never clips; mkfinal.py brings the master to -14 LUFS. SFX loudness = VO - 7 dB + rel (rel from the scene scripts,
# loudest 400 ms RMS), peak at most -4 dBFS.
import argparse, json, math, os, re, subprocess
import numpy as np

SR, FPS = 48000, 30
SPF = SR // FPS
G0 = os.path.dirname(os.path.abspath(__file__)); P0 = os.path.dirname(os.path.dirname(G0))

# key -> (library path, seconds skipped so the hit lands on the frame, default max seconds or None)
X = {'vibrate': ('SFX/telepon/telepon_13_phone_vibration_fs515295.mp3', 0.10, None),
     'drone': ('SFX/riser_swell/riser_swell_10_mysterious_long_swell_mixkit2671.mp3', 0.30, None),
     'riser': ('SFX/riser_swell/nokia_riser_1_short.mp3', 0.72, None),                 # peak at 2.74 s
     'glow': ('SFX/magic_sparkle/magic_sparkle_12_item_sparkle_fs545238.mp3', 0.0, None),
     'pop': ('SFX/pop/pop_04_bubble_pop_up_alert_notificati_mixkit2357.mp3', 0.0, None),
     'ding': ('SFX/ding_chime/ding_chime_11_correct_mp3_fs335908.mp3', 0.08, None),
     'whoosh': ('SFX/whoosh/whoosh_02_cinematic_whoosh_fast_transiti_mixkit1492.mp3', 0.85, None),   # peak 0.23 s after
     'thud': ('SFX/stamp/stamp_05_thump_mp3_fs683031.mp3', 0.16, None),
     'click': ('SFX/ui_click/ui_click_10_on_or_off_light_switch_tap_mixkit2585.mp3', 0.0, -0.45),
     'blip': ('SFX/beep_scan_hightech/beep_scan_hightech_14_3rd_blip_aiff_fs545272.mp3', 0.22, None),
     'scan': ('SFX/beep_scan_hightech/beep_scan_hightech_11_scanner_beep_wav_fs202530.mp3', 0.09, None),
     'stamp': ('SFX/stamp/stamp_02_stamp_fs362624.mp3', 0.05, -0.30),                  # first of its two hits
     'error': ('SFX/error_salah/error_salah_13_wrong_buzzer_fs331912.mp3', 0.0, None),
     'cash': ('SFX/uang_koin/uang_koin_13_cha_ching_wav_fs351304.mp3', 0.45, 1.6),
     'impact': ('SFX/impact_hit/impact_hit_02_big_cinematic_impact_mixkit788.mp3', 2.08, 3.0),
     'reveal': ('SFX/magic_sparkle/nokia_reveal_1_shine_chime.mp3', 0.0, None),
     'tick': ('SFX/jam_tik_countdown/jam_tik_countdown_05_fast_wall_clock_ticking_mixkit1063.mp3', 0.08, None),
     'plane': ('SFX/whoosh/whoosh_04_fast_rocket_whoosh_mixkit1714.mp3', 0.60, 2.0),
     'sparkle': ('SFX/magic_sparkle/magic_sparkle_07_sweeping_sparkle_presentation_mixkit2633.mp3', 0.36, 1.5)}
M1 = ('BGM/06_teknologi_futuristik/teknologi_futuristik_04_digital_clouds_alejandro_maga_a_a_m_mixkit175.mp3', 6.16)
M2 = ('BGM/02_tegang_thriller/tegang_thriller_09_sci_fi_score_arulo_mixkit464.mp3', 14.08)
M3 = ('BGM/06_teknologi_futuristik/teknologi_futuristik_12_better_times_are_coming_alejandro_maga_a_a_m_mixkit173.mp3', 35.97)
MONO_L = {'blip', 'vibrate', 'thud'}     # these files are phase-inverted L/R (vanish on a mono phone speaker): left only
VO_REF = -15.3                           # VO RMS (dB) after levelling; SFX loudest 400 ms = VO_REF + rel + 7, peak <= -4
MUSIC_MEAN = -30.0


def db(v): return 10 ** (v / 20.0)


def dec(path, ss=0.0, t=None, filt=None, ch=2):
    a = ['ffmpeg', '-v', 'error', '-ss', '%.4f' % ss] + (['-t', '%.4f' % t] if t else []) + ['-i', path]
    if filt: a += ['-af', filt]
    a += ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()


def write(path, x):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'pcm_s24le',
                    path], input=np.ascontiguousarray(x, '<f4').tobytes(), check=True)


def lufs(x):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', 'ebur128=peak=true',
                        '-f', 'null', '-'], input=np.ascontiguousarray(x, '<f4').tobytes(), capture_output=True)
    i = re.findall(rb'I:\s+(-?[\d.]+) LUFS', r.stderr); tp = re.findall(rb'Peak:\s+(-?[\d.]+) dBFS', r.stderr)
    return float(i[-1]), (float(tp[-1]) if tp else None)


def ffilt(x, chain):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', chain, '-f', 'f32le',
                        '-ar', str(SR), '-ac', str(x.shape[1]), '-'], input=np.ascontiguousarray(x, '<f4').tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, x.shape[1]).copy()


def peak_db(x): return 20 * math.log10(max(float(np.max(np.abs(x))), 1e-9))


def mean_db(x): return 20 * math.log10(max(float(np.sqrt(np.mean(x ** 2))), 1e-9))


def loud400(x):
    """RMS (dB) of the loudest 400 ms of a clip (both channels)"""
    w = int(0.4 * SR)
    if len(x) <= w: return mean_db(x)
    return max(mean_db(x[k:k + w]) for k in range(0, len(x) - w + 1, w // 8))


def fade(x, fin=0, fout=0):
    x = x.copy()
    if fin > 0: n = min(len(x), int(fin * SR)); x[:n] *= np.linspace(0, 1, n)[:, None]
    if fout > 0: n = min(len(x), int(fout * SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x


def cut(x, sec, f=0.010):
    n = min(len(x), int(round(sec * SR))); return fade(x[:n], 0, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gen', default=G0); ap.add_argument('--vo', default=os.path.join(P0, '01_Naskah_VO', 'voiceover.mp3'))
    ap.add_argument('--out', default=os.path.join(P0, '04_Edit', 'audio', 'pixel'))
    ap.add_argument('--lib', default=os.path.join(os.path.dirname(P0), 'Pustaka Audio'))
    ap.add_argument('--tag', default='')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    src = lambda s: os.path.join(a.lib, s)
    SC = json.load(open(os.path.join(a.gen, 'scenes.json')))
    st = {n: s for n, N, s in SC}; NN = {n: N for n, N, s in SC}; END = SC[-1][2] + SC[-1][1]
    ev = {n: json.load(open(os.path.join(a.gen, 'sfx', 'adegan_%02d.json' % n)))['sfx'] for n, N, s in SC}

    def first(n, key):
        for e in ev[n]:
            if e[0] == key: return st[n] + e[1]
        raise KeyError((n, key))

    items = []; tag = a.tag

    def put(name, x, frame, track, label):
        fn = '%s%s.wav' % (name, tag); write(os.path.join(a.out, fn), x)
        items.append({'file': fn, 'frame': int(frame), 'frames': int(math.ceil(len(x) / SPF)), 'track': track, 'name': label})

    # ---------------- VO (as recorded by adez, only levelled)
    vo = dec(a.vo, ch=1); vo = np.repeat(vo, 2, 1)
    vo *= db(-16.0 - lufs(vo)[0])
    vo = ffilt(vo, 'highpass=f=80,acompressor=threshold=0.0794:ratio=3:attack=5:release=100:makeup=1:knee=4')[: len(vo)]
    vo *= db(-16.0 - lufs(vo)[0])
    vo = ffilt(vo, 'alimiter=limit=0.84:level=false:attack=3:release=60')[: len(vo)]
    print('VO %.2f s (timeline %.2f s), %.1f LUFS' % (len(vo) / SR, END / FPS, lufs(vo)[0]))
    put('vo_pixel', vo, 0, 1, 'VO')

    # ---------------- music: three moods
    def music(path, off, f0, f1, fin, fout, name, label):
        L = (f1 - f0) * SPF
        x = dec(src(path), off, L / SR + 0.5)[:L]
        g = MUSIC_MEAN - mean_db(x); x = fade(x * db(g), fin, fout)
        put(name, x, f0, 2, label); print('%s frames %d-%d (%.1f s) gain %.1f dB' % (label, f0, f1, (f1 - f0) / FPS, g))
    tapi = first(8, 'impact')                                   # impact on "Tapi"
    reveal = first(13, 'impact')                                # flash + impact of the reveal (scene 13 frame 0)
    music(M1[0], M1[1], st[2], st[8], 0.15, 0.08, 'musik_1', 'Musik 1 Digital Clouds')
    music(M2[0], M2[1], tapi, reveal - 5, 0.0, 0.12, 'musik_2', 'Musik 2 Sci-Fi Score')
    music(M3[0], M3[1], reveal, END, 0.0, 0.6, 'musik_3', 'Musik 3 Better Times')

    # ---------------- SFX
    busy = {}
    for n, N, s0 in SC:
        for k, e in enumerate(ev[n]):
            key = e[0]; path, off, md0 = X[key]
            md = e[3] if len(e) > 3 and e[3] else md0
            off = e[4] if len(e) > 4 and e[4] else off
            if key == 'riser' and md: off = max(0.72, 2.74 - abs(md))          # the riser peaks where it ends
            fr = s0 + e[1]
            room = (END - fr) / FPS                                            # never past the last frame
            if md is not None and abs(md) > room: md = -room
            elif md is None and room < 30: md = -room
            x = dec(src(path), off, (abs(md) + 0.05) if md else None, filt='pan=stereo|c0=c0|c1=c0' if key in MONO_L else None)
            if md and md < 0: x = cut(x, -md)
            elif md: x = fade(x[: int(md * SR)], 0, md * 0.4)
            x = fade(x, 0.002, 0)
            g = min(VO_REF + e[2] + 7 - loud400(x), -4.0 - peak_db(x)); x *= db(g)
            ln = int(math.ceil(len(x) / SPF)); tr = 3
            while any(not (fr + ln <= b0 or fr >= b1) for b0, b1 in busy.get(tr, [])): tr += 1
            busy.setdefault(tr, []).append((fr, fr + ln))
            put('sfx_%02d_%02d_%s' % (n, k, key), x, fr, tr, 'SFX %02d %s' % (n, key))

    # ---------------- reference mix + checks
    mix = np.zeros(((END + 2 * FPS) * SPF, 2), np.float32)
    for it in items:
        x = dec(os.path.join(a.out, it['file'])); s0 = it['frame'] * SPF; mix[s0:s0 + len(x)] += x[: len(mix) - s0]
    over = [it['file'] for it in items if it['frame'] + it['frames'] > END]
    mix = mix[: END * SPF]
    I, TP = lufs(mix); write(os.path.join(a.out, 'mix_ref%s.wav' % tag), mix)
    json.dump({'fps': FPS, 'frames': END, 'items': items}, open(os.path.join(a.out, 'items_pixel%s.json' % tag), 'w'), indent=1)
    print('items %d, tracks %s, mix %.2f s  %.1f LUFS  true peak %.1f dBFS, past the end: %s' % (
        len(items), sorted({i['track'] for i in items}), len(mix) / SR, I, TP, over or 'none'))
    for n, N, s0 in SC:
        seg = mix[s0 * SPF:(s0 + N) * SPF]
        print('  adegan %02d  %5.1f dB mean  %5.1f dB peak' % (n, mean_db(seg), peak_db(seg)))


if __name__ == '__main__':
    main()
