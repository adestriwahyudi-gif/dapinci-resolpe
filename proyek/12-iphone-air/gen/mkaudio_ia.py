# Siapkan audio iPhone Air: VO normal, BGM 3 mood, SFX ber-level. Output: audio/*.wav + audio/items.json
import json, os, re, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.join(R, 'audio')
NOK = os.path.join(os.path.dirname(R), 'Nokia 9 Pure View', 'audio')
FPS = 30
def run(a): subprocess.run(['ffmpeg', '-v', 'error', '-y'] + a, check=True)
def peak(p):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.search(r'max_volume: ([-0-9.]+)', o).group(1))
def lufs(p):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+([-0-9.]+) LUFS', o)[-1])
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
items = []
# VO
vo = os.path.join(A, 'vo_norm.wav')
run(['-i', os.path.join(R, 'voice over.mp3'), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000', '-ac', '1', vo])
items.append({'file': 'vo_norm.wav', 'at': 0.0, 'track': 1})
# BGM: [sumber, offset, at, panjang, fadein, fadeout, loop]
bgm = [
 ('bgm/bgm_A_sci_fi_mystery_NoodlezStudios.mp3', 0.0, 2.88, 37.9, 0.8, 0.6, 0, 'bgm1_misteri.wav'),
 ('bgm/tegang_3_action_loop_dark.mp3', 0.0, 40.27, 33.0, 0.15, 0.4, 1, 'bgm2_tegang.wav'),
 ('bgm/bgm_D_technology_Pumpupthemind.mp3', 20.0, 72.97, 10.05, 0.05, 0.25, 0, 'bgm3_reveal.wav'),
]
for src, off, at, ln, fi, fo, lp, out in bgm:
    p = os.path.join(NOK, src); tmp = '/tmp/_ia_tmp.wav'
    pre = ['-stream_loop', '-1'] if lp else []
    run(pre + ['-ss', str(off), '-i', p, '-t', str(ln), '-af', 'aresample=48000', '-ac', '2', tmp])
    g = -29 - lufs(tmp)
    run(['-i', tmp, '-af', 'volume=%.1fdB,afade=t=in:d=%s,afade=t=out:st=%.3f:d=%s' % (g, fi, ln - fo, fo), os.path.join(A, 'bgm', out)])
    os.remove(tmp); items.append({'file': 'bgm/' + out, 'at': at, 'track': 2})
# SFX: [sumber, waktu_s, rel_db, maks_dur]
sfx = [
 ('impact_1_cinematic.mp3', 2.95, -2, 2.0), ('cash_2_register.mp3', 6.15, -4, 1.5), ('stamp_1.mp3', 10.32, -3, 1.0),
 ('cash_1_cha_ching.mp3', 10.55, -5, 1.5), ('pop_1.mp3', 12.92, -4, 0.6), ('ding_2_idea.mp3', 13.62, -6, 1.2),
 ('error_3_denied.mp3', 18.05, -5, 1.2), ('ui_2_scifi.mp3', 24.12, -6, 1.2), ('whoosh_2_quick.mp3', 29.55, -6, 0.8),
 ('pop_1.mp3', 29.78, -4, 0.6), ('ding_1_correct.mp3', 36.65, -4, 1.2), ('error_1_buzzer.mp3', 40.40, -7, 0.9),
 ('shutter_1_hp.mp3', 42.70, -8, 0.8), ('error_2_incorrect.mp3', 45.40, -6, 1.0), ('pop_1.mp3', 50.08, -5, 0.6),
 ('ding_2_idea.mp3', 55.30, -5, 1.2), ('error_3_denied.mp3', 59.35, -6, 1.2), ('cash_1_cha_ching.mp3', 64.90, -3, 1.5),
 ('riser_1_short.mp3', 71.30, -6, 1.7), ('impact_2_bass_boom.mp3', 73.03, -2, 2.0), ('reveal_1_shine_chime.mp3', 73.10, -5, 2.0),
 ('whoosh_3_short.mp3', 76.45, -6, 0.8), ('whoosh_1_swoosh.mp3', 82.40, -6, 0.6),
]
busy = {}
for k, (src, at, rel, md) in enumerate(sfx):
    p = os.path.join(NOK, 'sfx', src); fn = 'sfx%02d_%s.wav' % (k + 1, os.path.splitext(src)[0])
    g = -10 - peak(p) + rel
    run(['-t', str(md), '-i', p, '-af', 'volume=%.1fdB,afade=t=out:st=%.3f:d=%.3f,aresample=48000' % (g, md * 0.6, md * 0.4), '-ac', '2', os.path.join(A, 'sfx', fn)])
    d = dur(os.path.join(A, 'sfx', fn)); tr = 3
    while any(not (at + d <= a0 or at >= a1) for a0, a1 in busy.get(tr, [])): tr += 1
    busy.setdefault(tr, []).append((at, at + d)); items.append({'file': 'sfx/' + fn, 'at': at, 'track': tr})
json.dump(items, open(os.path.join(A, 'items.json'), 'w'), indent=1)
print('VO LUFS', lufs(vo)); print(len(items), 'item audio')
