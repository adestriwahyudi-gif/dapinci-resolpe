# Bikin file audio Lore Miya: VO master, 3 BGM (crossfade), SFX per aksi. Jalankan: python3 mk_audio.py <LoreMiyaDir> <SfxDir> <PustakaDir>
import sys, os, json, subprocess, numpy as np, wave
LM, SFX, PUS = sys.argv[1:4]
OUT = os.path.join(LM, '02_Audio'); os.makedirs(os.path.join(OUT, 'sfx'), exist_ok=True)
SR = 48000; END = 108.5
def dec(p, ss=0.0, t=None, tail=None):
    if tail:
        d = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
        ss = max(0.0, d - tail); t = tail
    cmd = ['ffmpeg','-v','error','-ss',str(ss),'-i',p] + (['-t',str(t)] if t else []) + ['-f','f32le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.check_output(cmd), np.float32).reshape(-1,2).copy()
def wr(p, a):
    a = np.clip(a, -1, 1); i = (a*32767).astype('<i2')
    with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(i.tobytes())
def lufs(a):
    tmp = '/tmp/_m.wav'; wr(tmp, a)
    o = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',tmp,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    j = json.loads(o[o.rindex('{'):o.rindex('}')+1]); return float(j['input_i']), float(j['input_tp'])
def fade(a, fi=0.0, fo=0.0):
    n = len(a)
    if fi > 0: k = min(n, int(fi*SR)); a[:k] *= np.linspace(0,1,k)[:,None]
    if fo > 0: k = min(n, int(fo*SR)); a[n-k:] *= np.linspace(1,0,k)[:,None]
    return a
def gain_to(a, target, pk=-1.5):
    i, _ = lufs(a); a = a * 10**((target - i)/20)
    p = np.abs(a).max()
    if p > 10**(pk/20): a *= 10**(pk/20)/p
    return a
rep = {}
# VO: highpass + kompresor ringan, lalu ke -14.5 LUFS, TP -1.5
vo = os.path.join(LM,'voiceover.mp3'); vtmp = '/tmp/_vo.wav'
subprocess.check_call(['ffmpeg','-v','error','-y','-i',vo,'-af','highpass=f=70,acompressor=threshold=-26dB:ratio=3:attack=5:release=90:makeup=6,alimiter=limit=0.7:level=false','-ac','2','-ar',str(SR),vtmp])
v = dec(vtmp); i,_ = lufs(v); v *= 10**((-14.5-i)/20)
# limiter sederhana: soft clip di atas -1.5 dBFS
lim = 10**(-1.5/20); over = np.abs(v) > lim*0.8
v = np.where(over, np.sign(v)*(lim*0.8 + (lim*0.2)*np.tanh((np.abs(v)-lim*0.8)/(lim*0.2))), v)
wr(os.path.join(OUT,'VO_master.wav'), v); rep['VO'] = lufs(v)
# BGM: (nama, file, mulai di timeline, offset file, durasi, fade in, fade out, track)
B = os.path.join(PUS,'BGM')
bgm = [('BGM_1_misteri', '01_misteri/misteri_06_spirit_in_the_woods_alejandro_maga_a_a_m_mixkit139.mp3', 0.0, 0.0, 51.6, 0.8, 1.0, 2),
       ('BGM_2_tegang', '02_tegang_thriller/tegang_thriller_01_epical_drums_01_grigoriy_nuzhny_mixkit676.mp3', 50.9, 0.0, 29.5, 0.3, 1.0, 3),
       ('BGM_3_epik', '05_epik_cinematic/epik_cinematic_10_a_new_life_eugenio_mininni_mixkit543.mp3', 79.4, 0.0, END-79.4, 1.5, 1.2, 2)]
mix = np.zeros((int(END*SR)+SR, 2), np.float32); mix[:len(v)] += v
place = []
for nm, f, t0, off, d, fi, fo, tr in bgm:
    a = dec(os.path.join(B,f), off, d)
    if len(a) < int(d*SR) - SR//10:  # loop kalau kependekan
        reps = int(np.ceil(d*SR/len(a))); a = np.tile(a,(reps,1))[:int(d*SR)]
    a = gain_to(a, -29.0, -8)
    if nm == 'BGM_3_epik':  # outro naik pelan setelah VO selesai (106.0 s)
        s = int((106.0-t0)*SR); r = int(0.8*SR); g = np.ones(len(a)); g[s:s+r] = np.linspace(1,10**(7/20),r)[:len(g[s:s+r])]; g[s+r:] = 10**(7/20); a *= g[:,None]
    a = fade(a, fi, fo); wr(os.path.join(OUT, nm+'.wav'), a); rep[nm] = lufs(a)
    s = int(t0*SR); mix[s:s+len(a)] += a[:len(mix)-s]; place.append({'file': nm+'.wav', 't': t0, 'track': tr, 'dur': len(a)/SR})
# SFX: (waktu, file, durasi, target LUFS, tail?)
S = [(0.00,'01 Transisi dan Whoosh/Transition whoosh.mp3',1.2,-21,0),
     (10.10,'02 Impact dan Pukulan/Cinematic Boom.mp3',2.5,-19,0),
     (11.03,'01 Transisi dan Whoosh/Fast whoosh.mp3',0.9,-23,0),
     (16.06,'10 Horor Suspense dan Dramatis/Ghostly sound.mp3',3.0,-25,0),
     (20.25,'02 Impact dan Pukulan/Sudden Suspense Boom.mp3',2.5,-20,0),
     (23.49,'18 Magic dan Power Up/Holy Sound.mp3',2.5,-23,0),
     (28.07,'18 Magic dan Power Up/fairy sparkle.mp3',1.5,-25,0),
     (37.29,'17 Ambience dan Foley/clock tick.mp3',1.6,-24,0),
     (41.19,'01 Transisi dan Whoosh/Fast Swish.mp3',0.8,-21,0),
     (50.86,'04 Fail Sedih dan Canggung/Awkward cricket.mp3',1.0,-27,0),
     (51.30,'01 Transisi dan Whoosh/riser suspense.mp3',1.39,-24,1),
     (52.75,'02 Impact dan Pukulan/Dramatic Impact 2.mp3',2.5,-19,0),
     (55.55,'01 Transisi dan Whoosh/record scratch CLEAN.mp3',0.8,-22,0),
     (62.03,'02 Impact dan Pukulan/Glass Break SFX.mp3',1.6,-20,0),
     (63.42,'01 Transisi dan Whoosh/Fire Whoosh.mp3',1.5,-22,0),
     (67.88,'01 Transisi dan Whoosh/Swoosh simple.mp3',0.8,-23,0),
     (72.98,'02 Impact dan Pukulan/Dramatic Impact 3.mp3',2.0,-20,0),
     (76.35,'17 Ambience dan Foley/wind cold.mp3',2.5,-27,0),
     (82.13,'18 Magic dan Power Up/Magic Reveal Audio.mp3',2.1,-22,0),
     (84.27,'01 Transisi dan Whoosh/Fast whoosh.mp3',0.9,-22,0),
     (85.90,'02 Impact dan Pukulan/Cinematic Boom.mp3',2.0,-21,0),
     (87.68,'18 Magic dan Power Up/heavenly musiic.mp3',3.5,-26,0),
     (104.44,'10 Horor Suspense dan Dramatis/dun dun dunnnnnnnn.mp3',2.5,-23,0)]
busy = {4: 0.0, 5: 0.0}
for n,(t,f,d,tg,tail) in enumerate(S,1):
    a = dec(os.path.join(SFX,f), 0, None if tail else d, tail=d if tail else None)
    a = fade(a, 0.005, min(0.35, len(a)/SR/3)); a = gain_to(a, tg, -3)
    base = os.path.splitext(os.path.basename(f))[0].replace(' ','_')
    nm = f'SFX_{n:02d}_{base}.wav'; wr(os.path.join(OUT,'sfx',nm), a)
    tr = 4 if busy[4] <= t else 5; busy[tr] = t + len(a)/SR
    s = int(t*SR); mix[s:s+len(a)] += a[:len(mix)-s]
    place.append({'file': 'sfx/'+nm, 't': t, 'track': tr, 'dur': len(a)/SR})
mix = mix[:int(END*SR)]
rep['MIX'] = lufs(mix); rep['mix_peak_db'] = float(20*np.log10(np.abs(mix).max()))
json.dump({'place': place, 'report': rep}, open(os.path.join(OUT,'placement.json'),'w'), indent=1)
print(json.dumps(rep))
