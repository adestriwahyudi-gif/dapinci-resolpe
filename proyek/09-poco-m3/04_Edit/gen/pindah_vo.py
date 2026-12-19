
# pindah_vo.py - waits for ElevenLabs files adez saves to Downloads and moves them into the Poco M3 folder.
# VO (speech) -> 01_Naskah_VO, music -> 03_Aset/audio. Stops after 3 hours or when the stop file exists.
import os, time, shutil, glob
DL = os.path.join(os.path.expanduser('~'), 'Downloads')
ROOT = r'D:\Video Kerja\Poco M3'
VO = os.path.join(ROOT, '01_Naskah_VO'); MU = os.path.join(ROOT, '03_Aset', 'audio')
LOG = os.path.join(VO, '_pindah_log.txt'); STOP = os.path.join(VO, '_pindah_stop.txt')
t0 = time.time() - 600
seen = set()
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(time.strftime('%Y-%m-%d %H:%M:%S ') + s + '\n')
log('watcher start')
while time.time() - t0 < 3 * 3600 + 600 and not os.path.exists(STOP):
    for p in glob.glob(os.path.join(DL, '*')):
        n = os.path.basename(p); low = n.lower()
        if p in seen or not low.endswith(('.wav', '.mp3')) or os.path.getmtime(p) < t0: continue
        if not (low.startswith('elevenlabs') or 'eleven' in low or 'music' in low): continue
        s1 = os.path.getsize(p); time.sleep(2)
        if os.path.getsize(p) != s1 or s1 == 0: continue
        dst_dir = MU if ('music' in low or 'song' in low or 'lagu' in low) else VO
        os.makedirs(dst_dir, exist_ok=True)
        dst = os.path.join(dst_dir, n)
        try:
            shutil.move(p, dst); seen.add(p); log('moved %s -> %s (%d bytes)' % (n, dst_dir, s1))
        except Exception as e:
            log('error %s: %s' % (n, e))
    time.sleep(3)
log('watcher end')
