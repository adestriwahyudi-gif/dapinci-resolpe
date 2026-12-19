# mkaudio_poco.py - the whole soundtrack of the funny POCO M3 Short as ready clips + a placement list for Resolve.
#   python mkaudio_poco.py [--gen DIR] [--vo FILE] [--out DIR] [--lib DIR] [--aset DIR] [--song FILE] [--tag v1]
# Default paths come from this file's place (<video>/04_Edit/gen). Output (04_Edit/audio/poco/):
#   vo_poco.wav            whole VO, -14 LUFS, scene 04 "ketutup jempol" muffled (the speaker-covered gag)
#   musik_1/2.wav          theme (Be Happy 2): enters with the boom at 06, stops with the record scratch at 10;
#                          back at 13, tape-stop at the rewind in 15. Drum-roll drop in 07, thumb muffle in 08
#   lagu_andra.wav         Andra's sung line (+ a little reverb), lagu_iringan.wav = The Long Road intro pitched +1
#                          semitone (D minor -> D# minor, the key of the held "penuuuh"), chopin.wav = funeral march x1.5
#   sfx_NN_key.wav         every sound effect the scene scripts asked for (gen/sfx/adegan_NN.json), trimmed + levelled
#   items_poco.json        [{file, frame, frames, track, name}] record frames from 0, tracks A1 VO, A2 music,
#                          A3 song, A4 bed/march, A5+ SFX (no overlaps on a track)
#   mix_ref.wav            reference mix of everything (checks only)
# Levels (2 dB under the delivery level so the Resolve mix never clips; mkfinal.py brings the master to -14 LUFS):
# VO -16 LUFS (HPF 80 Hz, 3:1 compression, limiter -1.5 dBFS); music mean -30 dBFS; song -17 LUFS; bed -27 LUFS;
# march -19 LUFS; SFX peak -11 dBFS + rel.
import argparse, json, math, os, re, subprocess
import numpy as np
from scipy.signal import butter, sosfiltfilt, fftconvolve

SR, FPS = 48000, 30
SPF = SR // FPS
G0 = os.path.dirname(os.path.abspath(__file__)); P0 = os.path.dirname(os.path.dirname(G0))

# key -> (source, default seconds skipped so the hit lands on the frame). 'ASET:' = 03_Aset/audio of this video
X = {'paper': ('SFX/kertas_halaman/kertas_halaman_03_papers_being_moved_or_wrinklin_mixkit2379.mp3', 0.70),
     'pop5': ('SFX/pop/pop_05_dry_pop_up_notification_alert_mixkit2356.mp3', 0.0),
     'boing': ('SFX/lucu_kartun/lucu_kartun_02_boing_hit_sound_mixkit2894.mp3', 0.0),
     'ding11': ('SFX/ding_chime/ding_chime_11_correct_mp3_fs335908.mp3', 0.0),
     'thump': ('SFX/stamp/stamp_05_thump_mp3_fs683031.mp3', 0.08),
     'tick': ('SFX/jam_tik_countdown/jam_tik_countdown_05_fast_wall_clock_ticking_mixkit1063.mp3', 0.08),
     'jump': ('SFX/lucu_kartun/lucu_kartun_12_public_domain_jump_sound_fs331381.mp3', 0.0),
     'plop': ('SFX/pop/pop_15_plop_fs447910.mp3', 0.0),
     'dhit': ('SFX/drum_roll/drum_roll_05_drum_deep_impact_mixkit563.mp3', 0.08),
     'boom': ('SFX/impact_hit/impact_hit_02_big_cinematic_impact_mixkit788.mp3', 2.08),
     'spark7': ('SFX/magic_sparkle/magic_sparkle_07_sweeping_sparkle_presentation_mixkit2633.mp3', 0.40),
     'drumroll': ('SFX/drum_roll/drum_roll_11_drumroll_wav_fs191718.mp3', 2.30),
     'cheer': ('SFX/tepuk_tangan_sorak/tepuk_tangan_sorak_11_cheer_2_wav_fs333404.mp3', 0.15),
     'beep8': ('SFX/beep_scan_hightech/beep_scan_hightech_08_high_tech_bleep_confirmation_mixkit2520.mp3', 0.08),
     'wh1': ('SFX/whoosh/whoosh_01_air_woosh_mixkit1489.mp3', 0.55),
     'page': ('SFX/kertas_halaman/kertas_halaman_02_page_turn_single_mixkit1104.mp3', 0.05),
     'stamp2': ('SFX/stamp/stamp_02_stamp_fs362624.mp3', 0.0),
     'chaching': ('SFX/uang_koin/uang_koin_13_cha_ching_wav_fs351304.mp3', 0.45),
     'coin2': ('SFX/uang_koin/uang_koin_02_gold_coin_prize_mixkit1999.mp3', 0.0),
     'rewind': ('SFX/glitch/glitch_07_glitch_sci_fi_rewind_transitio_mixkit1093.mp3', 0.0),
     'glitch3': ('SFX/glitch/glitch_03_glitch_static_mixkit1457.mp3', 0.0),
     'acbip': ('ASET:sfx_ac_bip_raygrote_fs189983.mp3', 0.12),
     'acnyala': ('ASET:sfx_ac_nyala_bip_jackthemurray_fs429396.mp3', 0.25),
     'batt': ('ASET:sfx_baterai_habis_buatan.wav', 0.0),
     'snore': ('ASET:sfx_dengkur_kartun_stevielematt_fs760036.mp3', 0.15),
     'cricket': ('ASET:sfx_jangkrik_heckfricker_fs753271.mp3', 0.0),
     'scratch': ('ASET:sfx_record_scratch_simkiott_fs43404.mp3', 0.08)}
THEME = 'BGM/08_lucu_playful/lucu_playful_06_be_happy_2_michael_ramir_c_mixkit823.mp3'
BED = 'BGM/07_sedih_emosional/sedih_emosional_07_the_long_road_ahjay_stelino_mixkit52.mp3'
CHOPIN = 'ASET:chopin_marche_funebre_cc0.ogg'
SONG = '01_Naskah_VO/ElevenLabs_2026-12-05T07_40_45_Andra - Indonesian Gaming Narrator_pvc_s50_sim75_v4.mp3'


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
    """run an ffmpeg audio filter chain over an array"""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', chain, '-f', 'f32le',
                        '-ar', str(SR), '-ac', str(x.shape[1]), '-'], input=np.ascontiguousarray(x, '<f4').tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, x.shape[1]).copy()


TRIM = -2.0


def peak_db(x): return 20 * math.log10(max(float(np.max(np.abs(x))), 1e-9))


def mean_db(x): return 20 * math.log10(max(float(np.sqrt(np.mean(x ** 2))), 1e-9))


def fade(x, fin=0, fout=0):
    x = x.copy()
    if fin > 0: n = min(len(x), int(fin * SR)); x[:n] *= np.linspace(0, 1, n)[:, None]
    if fout > 0: n = min(len(x), int(fout * SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x


def cut(x, sec, f=0.010):
    n = min(len(x), int(round(sec * SR))); return fade(x[:n], 0, f)


def ramp_mask(n, regions, ramp):
    """0..1 mask, 1 inside the regions [(s0, s1)] (samples), linear ramps of `ramp` samples"""
    m = np.zeros(n, np.float32)
    for s0, s1 in regions:
        s0, s1 = max(0, s0), min(n, s1)
        if s1 <= s0: continue
        m[s0:s1] = 1
        a = max(0, s0 - ramp); m[a:s0] = np.maximum(m[a:s0], np.linspace(0, 1, s0 - a, endpoint=False))
        b = min(n, s1 + ramp); m[s1:b] = np.maximum(m[s1:b], np.linspace(1, 0, b - s1, endpoint=False))
    return m[:, None]


def lowpass(x, fc):
    return sosfiltfilt(butter(4, fc, 'low', fs=SR, output='sos'), x, axis=0).astype(np.float32)


def reverb(x, rt60=1.6, wet=-12.0, seed=3):
    """small synthetic hall (decaying noise, a little darker in the tail), different L/R = wide"""
    rng = np.random.default_rng(seed); n = int(rt60 * SR); t = np.arange(n) / SR
    env = np.exp(-6.91 * t / rt60)
    out = []
    for c in range(2):
        ir = rng.standard_normal(n) * env
        ir = lowpass(ir[:, None], 6000)[:, 0]; ir[: int(0.012 * SR)] = 0           # 12 ms pre-delay
        ir /= np.sqrt(np.sum(ir ** 2))
        out.append(fftconvolve(x[:, min(c, x.shape[1] - 1)], ir)[: len(x) + n])
    w = np.stack(out, 1).astype(np.float32)
    dry = np.zeros_like(w); dry[: len(x)] = x if x.shape[1] == 2 else np.repeat(x, 2, 1)
    return dry + w * db(wet)


def tapestop(x, at, dur):
    """from sample `at` the playback speed falls linearly 1 -> 0 over dur seconds (pitch drops), then silence"""
    n = int(dur * SR); t = np.arange(n) / SR
    pos = at + (t - t * t / (2 * dur)) * SR
    tail = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], 1).astype(np.float32)
    tail = fade(tail, 0, 0.03)
    return np.concatenate([x[:at], tail])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gen', default=G0); ap.add_argument('--vo', default=os.path.join(P0, '01_Naskah_VO', 'vo_final_poco.wav'))
    ap.add_argument('--out', default=os.path.join(P0, '04_Edit', 'audio', 'poco'))
    ap.add_argument('--lib', default=os.path.join(os.path.dirname(P0), 'Pustaka Audio'))
    ap.add_argument('--aset', default=os.path.join(P0, '03_Aset', 'audio')); ap.add_argument('--song', default=os.path.join(P0, SONG))
    ap.add_argument('--tag', default='')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    src = lambda s: os.path.join(a.aset, s[5:]) if s.startswith('ASET:') else os.path.join(a.lib, s)
    SC = json.load(open(os.path.join(a.gen, 'scenes.json'))); W = json.load(open(os.path.join(a.gen, 'words.json'), encoding='utf-8'))
    st = {n: s for n, N, s in SC}; NN = {n: N for n, N, s in SC}; END = SC[-1][2] + SC[-1][1]
    ev = {n: json.load(open(os.path.join(a.gen, 'sfx', 'adegan_%02d.json' % n)))['sfx'] for n, N, s in SC}

    def word(n, txt, occ=1, end=False):
        k = 0
        for q in W['words']:
            f0 = int(round(q['t0'] * FPS)) - st[n]; f1 = int(round(q['t1'] * FPS)) - st[n]
            if -2 <= f0 < NN[n] and re.sub(r'[^0-9a-z]', '', q['w'].lower()).startswith(txt):
                k += 1
                if k == occ: return st[n] + max(0, f1 if end else f0)
        raise KeyError((n, txt))

    def first(n, key):
        for e in ev[n]:
            if e[0] == key: return st[n] + e[1]
        raise KeyError((n, key))

    items = []; tag = a.tag
    def put(name, x, frame, track, label):
        fn = '%s%s.wav' % (name, tag); write(os.path.join(a.out, fn), x)
        items.append({'file': fn, 'frame': int(frame), 'frames': int(math.ceil(len(x) / SPF)), 'track': track, 'name': label})

    # ---------------- VO
    vo = dec(a.vo, ch=1); vo = np.repeat(vo, 2, 1)
    vo *= db(-16.0 - lufs(vo)[0])
    vo = ffilt(vo, 'highpass=f=80,acompressor=threshold=0.0794:ratio=3:attack=5:release=100:makeup=1:knee=4')[: len(vo)]
    vo *= db(-16.0 - lufs(vo)[0])
    vo = ffilt(vo, 'alimiter=limit=0.84:level=false:attack=3:release=60')[: len(vo)]
    m0, m1 = word(4, 'ketutup') + 3, word(4, 'game', end=True) + 2           # "ketutup jempol pas main game" muffled
    mk = ramp_mask(len(vo), [(m0 * SPF, m1 * SPF)], 2 * SPF)
    vo = vo * (1 - mk) + lowpass(vo, 650) * db(-3) * mk
    print('VO %.2f s, %.1f LUFS, muffle %d-%d' % (len(vo) / SR, lufs(vo)[0], m0, m1))
    put('vo_poco', vo, 0, 1, 'VO Andra')

    # ---------------- theme (two entries)
    def theme(f0, f1, autos, stop=None, target=-30.0, name='musik_1', label='Musik 1'):
        L = (f1 - f0) * SPF
        x = dec(src(THEME), 0.29, L / SR + 1.5)
        body = x[:L]; g = target - mean_db(body); x = x * db(g)
        for k0, k1, kind, v in autos:                                          # absolute frames
            mk = ramp_mask(len(x), [((k0 - f0) * SPF, (k1 - f0) * SPF)], 3 * SPF)
            if kind == 'duck': x = x * (1 - mk + mk * db(v))
            elif kind == 'muffle': x = x * (1 - mk) + lowpass(x, v[0]) * db(v[1]) * mk
        x = tapestop(x, L, stop) if stop else fade(x[:L], 0, 0.010)
        put(name, x, f0, 2, label); print(label, 'frames %d-%d gain %.1f dB' % (f0, f1, g))
    tiga = word(7, 'tiga')
    theme(st[6], st[10], [(tiga - 20, tiga + 17, 'duck', -40.0),                # drum roll + cheer: the music drops out
                          (word(8, 'ketutup') + 5, word(8, 'masih'), 'muffle', (900, -3.0))])   # thumb on one speaker
    rew = first(15, 'rewind')
    theme(st[13], rew + 2, [], stop=0.7, name='musik_2', label='Musik 2')

    # ---------------- song: Andra sings over The Long Road intro (+1 semitone)
    so = next(e for e in ev[11] if e[0] == 'song'); bd = next(e for e in ev[11] if e[0] == 'bed')
    s = dec(a.song, 0.08, ch=1)
    nz = np.where(np.abs(s[:, 0]) > db(-50))[0]; s = fade(s[: nz[-1] + int(0.05 * SR)], 0, 0.04)
    sf = st[11] + so[1]; stop12 = (st[12] + 3 - sf) * SPF                    # song + reverb tail end with scene 11
    s = reverb(s, 1.6, -12.0)[:stop12]; s = fade(s, 0, 0.12); s *= db(-17.0 - lufs(s)[0])
    put('lagu_andra', s, sf, 3, 'Lagu Andra')
    bf = st[11] + bd[1]; blen = (st[12] + 3 - bf) / FPS
    b = dec(src(BED), 0.05, blen + 0.5, filt='rubberband=pitch=1.0594631')[: int(blen * SR)]
    b = fade(b, 0.12, 0.45); b *= db(-27.0 - lufs(b)[0]); put('lagu_iringan', b, bf, 4, 'Iringan Lagu')
    print('song %.2f s at %d (scene 11 ends %d), bed %d-%d' % (len(s) / SR, sf, st[12], bf, bf + len(b) // SPF))

    # ---------------- funeral march (Chopin, public domain recording): dum, dum, da-dum at x1.5, hard cut
    ce = next(e for e in ev[12] if e[0] == 'chopin')
    c = dec(src(CHOPIN), 1.25, 4.5, filt='atempo=1.5'); c = cut(c, abs(ce[3]) if len(ce) > 3 and ce[3] else 2.05, 0.03)
    c *= db(-19.0 - lufs(c)[0]); put('chopin', c, st[12] + ce[1], 4, 'Mars Pemakaman')

    # ---------------- SFX
    busy = {}
    for n, N, s0 in SC:
        for k, e in enumerate(ev[n]):
            key = e[0]
            if key in ('song', 'bed', 'chopin'): continue
            path, off = X[key]; md = e[3] if len(e) > 3 else None; off = e[4] if len(e) > 4 and e[4] else off
            x = dec(src(path), off, (abs(md) + 0.05) if md else None)
            if md and md < 0: x = cut(x, -md)
            elif md: x = fade(x[: int(md * SR)], 0, md * 0.4)
            x = fade(x, 0.002, 0)
            g = -9.0 + TRIM - peak_db(x) + e[2]; x *= db(g)
            fr = s0 + e[1]; ln = int(math.ceil(len(x) / SPF)); tr = 5
            while any(not (fr + ln <= b0 or fr >= b1) for b0, b1 in busy.get(tr, [])): tr += 1
            busy.setdefault(tr, []).append((fr, fr + ln))
            put('sfx_%02d_%02d_%s' % (n, k, key), x, fr, tr, 'SFX %02d %s' % (n, key))

    # ---------------- reference mix + checks
    mix = np.zeros(((END + 2 * FPS) * SPF, 2), np.float32)
    for it in items:
        x = dec(os.path.join(a.out, it['file'])); s0 = it['frame'] * SPF; mix[s0:s0 + len(x)] += x[: len(mix) - s0]
    mix = mix[: END * SPF]
    I, TP = lufs(mix); write(os.path.join(a.out, 'mix_ref%s.wav' % tag), mix)
    json.dump({'fps': FPS, 'frames': END, 'items': items}, open(os.path.join(a.out, 'items_poco%s.json' % tag), 'w'), indent=1)
    print('items %d, tracks %s, mix %.2f s  %.1f LUFS  true peak %.1f dBFS' % (len(items), sorted({i['track'] for i in items}),
                                                                          len(mix) / SR, I, TP))
    for n, N, s0 in SC:
        seg = mix[s0 * SPF:(s0 + N) * SPF]
        print('  adegan %02d  %5.1f dB mean  %5.1f dB peak' % (n, mean_db(seg), peak_db(seg)))


if __name__ == '__main__':
    main()
