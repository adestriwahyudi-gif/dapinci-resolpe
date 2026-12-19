# Pustaka Audio builder: downloads free-licensed SFX + BGM (Mixkit free license, Freesound CC0)
# into D:\Video Kerja\Pustaka Audio, copies the Nokia 9 audio, writes license CSV + HTML index.
import urllib.request, urllib.parse, re, json, os, sys, shutil, csv, html, time, subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = r"D:\Video Kerja\Pustaka Audio"
NOKIA = r"D:\Video Kerja\Nokia 9 Pure View\audio"
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36'}
LOG = open(os.path.join(ROOT, '_tools', 'log_unduh.txt'), 'a', encoding='utf8')
def log(*a):
    LOG.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n'); LOG.flush()

def get(u, binary=False, tries=3):
    for t in range(tries):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
            return d if binary else d.decode('utf8', 'ignore')
        except Exception as e:
            err = e; time.sleep(2 + 3 * t)
    raise err

def slug(s, n=40):
    s = re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')
    return s[:n].strip('_') or 'x'

LIC_MIX_SFX = 'Mixkit Sound Effects Free License (bebas komersial, tanpa atribusi) https://mixkit.co/license/#sfxFree'
LIC_MIX_MUS = 'Mixkit Stock Music Free License (bebas komersial termasuk YouTube, tanpa atribusi) https://mixkit.co/license/#musicFree'
LIC_FS = 'Creative Commons 0 / domain publik (Freesound) https://creativecommons.org/publicdomain/zero/1.0/'
LIC_PX = 'Pixabay Content License (bebas komersial, tanpa atribusi) https://pixabay.com/service/license-summary/'

BGM = [
    ('01_misteri', ['mood/mysterious', 'tag/mystery', 'mood/eerie']),
    ('02_tegang_thriller', ['mood/tension', 'tag/thriller', 'mood/suspenseful']),
    ('03_cerah_upbeat', ['mood/upbeat', 'mood/happy', 'mood/cheerful']),
    ('04_santai_chill_lofi', ['tag/lo-fi', 'mood/relaxed', 'mood/calm']),
    ('05_epik_cinematic', ['mood/epic', 'tag/trailer', 'tag/cinematic']),
    ('06_teknologi_futuristik', ['tag/technology', 'mood/futuristic', 'tag/sci-fi']),
    ('07_sedih_emosional', ['mood/sad', 'mood/emotional', 'mood/melancholic']),
    ('08_lucu_playful', ['mood/playful', 'tag/comedy', 'mood/quirky']),
    ('09_inspiratif_corporate', ['tag/corporate', 'mood/motivating', 'mood/uplifting']),
    ('10_energik_sport', ['mood/energetic', 'tag/workout', 'tag/action']),
    ('11_horor_gelap', ['tag/horror', 'mood/dark', 'mood/ominous']),
    ('12_romantis_hangat', ['mood/romantic', 'mood/warm', 'mood/tender']),
]
BGM_N = 12

# (folder, mixkit sfx slugs, freesound CC0 queries, max seconds for freesound)
SFX = [
    ('whoosh', ['whoosh', 'swoosh', 'woosh', 'swish'], ['whoosh'], 4),
    ('pop', ['pop', 'bubbles'], ['pop'], 2),
    ('impact_hit', ['impact', 'hit', 'boom', 'thud'], ['cinematic impact'], 6),
    ('riser_swell', ['swell', 'sweep'], ['riser'], 10),
    ('ding_chime', ['ding', 'chimes', 'bell'], ['ding'], 4),
    ('benar_sukses', ['correct', 'win'], ['success'], 4),
    ('error_salah', ['error', 'wrong', 'buzzer', 'lose'], ['wrong buzzer'], 4),
    ('notifikasi', ['notification', 'alerts'], ['notification'], 3),
    ('ui_click', ['click', 'interface', 'tap'], ['ui click'], 1.5),
    ('transisi', ['transition', 'rewind', 'zoom'], ['transition'], 5),
    ('glitch', ['glitch', 'static'], ['glitch'], 4),
    ('kamera_shutter', ['camera'], ['camera shutter'], 3),
    ('stamp', [], ['stamp', 'rubber stamp'], 3),
    ('uang_koin', ['money', 'coin', 'slot-machine'], ['cash register'], 4),
    ('ketik_keyboard', ['keyboard', 'type', 'typewriter'], ['typing'], 8),
    ('jam_tik_countdown', ['clock', 'countdown'], ['clock tick'], 10),
    ('magic_sparkle', ['magic', 'sparkle', 'fairy'], ['sparkle'], 5),
    ('tepuk_tangan_sorak', ['applause', 'cheer', 'clapping', 'crowd'], ['applause'], 12),
    ('tawa_reaksi', ['laugh', 'wow', 'gasp'], ['crowd laugh'], 8),
    ('lucu_kartun', ['cartoon', 'funny', 'squeak'], ['cartoon'], 4),
    ('drum_roll', ['drum', 'cymbal'], ['drum roll'], 10),
    ('heartbeat', ['heartbeat'], ['heartbeat'], 15),
    ('beep_scan_hightech', ['high-tech', 'beep', 'sci-fi', 'laser'], ['scanner beep'], 5),
    ('ledakan', ['explosion'], ['explosion'], 8),
    ('telepon', ['phone', 'phone-ring'], ['phone vibrate'], 8),
    ('kertas_halaman', ['paper', 'page'], ['page turn'], 4),
    ('langkah_kaki', ['footsteps'], [], 0),
    ('game_arcade', ['arcade', 'video-game', 'game-over'], ['8 bit'], 4),
    ('ambience_suasana', ['city', 'restaurant', 'rain', 'nature'], [], 0),
]
SFX_N = 15

rows = []          # license rows
jobs = []          # (url, dest)
seen = set()

def add(folder, fname, url, row):
    dest = os.path.join(ROOT, folder, fname)
    row.update(file=os.path.join(folder, fname).replace('\\', '/'), url_unduh=url)
    rows.append(row); jobs.append((url, dest))

def mixkit_music():
    for folder, pages in BGM:
        items = []
        for p in pages:
            try:
                h = get('https://mixkit.co/free-stock-music/%s/' % p)
            except Exception as e:
                log('ERR page', p, e); continue
            for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
                try: data = json.loads(m.group(1))
                except Exception: continue
                for g in data.get('@graph', []):
                    for it in g.get('itemListElement', []) if g.get('@type') == 'ItemList' else []:
                        if it.get('@type') == 'MusicRecording' and it.get('url', '').endswith('.mp3'):
                            items.append((it, p))
        n = 0
        for it, p in items:
            u = it['url']
            if u in seen: continue
            seen.add(u); n += 1
            mid = re.search(r'/music/(\d+)/', u).group(1)
            dur = it.get('duration', '')
            fname = '%s_%02d_%s_%s_mixkit%s.mp3' % (folder[3:], n, slug(it['name'], 30), slug(it.get('byArtist', ''), 20), mid)
            add(os.path.join('BGM', folder), fname, u, dict(kategori='BGM/' + folder, judul=it['name'],
                kreator=it.get('byArtist', ''), sumber='Mixkit', halaman='https://mixkit.co/free-stock-music/%s/' % p,
                lisensi=LIC_MIX_MUS, durasi=dur.replace('PT', '').lower(), genre=it.get('genre', '')))
            if n >= BGM_N: break
        log('BGM', folder, n)

def mixkit_sfx(slug_):
    h = get('https://mixkit.co/free-sound-effects/%s/' % slug_)
    out = []
    for m in re.finditer(r'data-audio-player-preview-url-value="(https://assets\.mixkit\.co/active_storage/sfx/(\d+)/[^"]+\.mp3)"', h):
        t = re.search(r'item-grid-card__title">\s*(.*?)\s*</h2>', h[m.end():m.end() + 3000], re.S)
        out.append((m.group(1), m.group(2), html.unescape(t.group(1)) if t else 'sfx'))
    return out

def freesound(q, maxdur, pages=2):
    out = []
    for pg in range(1, pages + 1):
        u = 'https://freesound.org/search/?' + urllib.parse.urlencode({'q': q, 'f': 'license:"Creative Commons 0"', 's': 'Downloads (most first)', 'page': pg})
        try: h = get(u)
        except Exception as e:
            log('ERR fs', q, e); break
        for m in re.finditer(r'data-sound-id="(\d+)"\s+data-username="([^"]+)".*?data-mp3="([^"]+)".*?data-title="([^"]*)"\s+data-duration="([\d.]+)"', h, re.S):
            sid, user, mp3, title, dur = m.groups()
            if maxdur and float(dur) > maxdur: continue
            out.append((sid, user, mp3.replace('-lq.mp3', '-hq.mp3'), html.unescape(title), float(dur)))
    return out

def sfx():
    for folder, mslugs, fsq, maxd in SFX:
        n = 0; fs_quota = 5 if mslugs else SFX_N
        mix_quota = SFX_N - (5 if fsq else 0)
        for s in mslugs:
            try: items = mixkit_sfx(s)
            except Exception as e:
                log('ERR sfx page', s, e); continue
            for u, mid, title in items:
                if n >= mix_quota: break
                if u in seen: continue
                seen.add(u); n += 1
                fname = '%s_%02d_%s_mixkit%s.mp3' % (folder, n, slug(title, 30), mid)
                add(os.path.join('SFX', folder), fname, u, dict(kategori='SFX/' + folder, judul=title, kreator='Mixkit',
                    sumber='Mixkit', halaman='https://mixkit.co/free-sound-effects/%s/' % s, lisensi=LIC_MIX_SFX, durasi='', genre=''))
            if n >= mix_quota: break
        k = 0
        for q in fsq:
            for sid, user, mp3, title, dur in freesound(q, maxd):
                if k >= fs_quota or n >= SFX_N + 5: break
                if mp3 in seen: continue
                seen.add(mp3); n += 1; k += 1
                fname = '%s_%02d_%s_fs%s.mp3' % (folder, n, slug(title, 30), sid)
                add(os.path.join('SFX', folder), fname, mp3, dict(kategori='SFX/' + folder, judul=title, kreator=user,
                    sumber='Freesound', halaman='https://freesound.org/people/%s/sounds/%s/' % (user, sid), lisensi=LIC_FS,
                    durasi='%.1fs' % dur, genre=''))
        log('SFX', folder, n)

NOKIA_MAP = {'whoosh': 'whoosh', 'shutter': 'kamera_shutter', 'ding': 'ding_chime', 'error': 'error_salah',
             'riser': 'riser_swell', 'impact': 'impact_hit', 'reveal': 'magic_sparkle', 'tick': 'jam_tik_countdown',
             'cash': 'uang_koin', 'stamp': 'stamp', 'pop': 'pop', 'ui': 'ui_click', 'glitch': 'glitch', 'zoom': 'transisi'}
def nokia():
    lic = {}
    try:
        for line in open(os.path.join(NOKIA, 'lisensi_audio.txt'), encoding='utf8'):
            if '<-' in line:
                f, u = [x.strip() for x in line.split('<-')]; lic[f] = u
    except Exception as e: log('ERR nokia lic', e)
    for f, u in lic.items():
        sub, name = f.split('/')
        src = os.path.join(NOKIA, sub, name)
        if not os.path.exists(src): continue
        if sub == 'bgm':
            if name.startswith('tegang'): folder = 'BGM/02_tegang_thriller'
            elif any(k in name for k in ('technology', 'scifi', 'hexa')): folder = 'BGM/06_teknologi_futuristik'
            else: folder = 'BGM/01_misteri'
        else:
            folder = 'SFX/' + NOKIA_MAP.get(name.split('_')[0], 'lain_lain')
        dest = os.path.join(ROOT, folder, 'nokia_' + name)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if not os.path.exists(dest): shutil.copy2(src, dest)
        px = 'pixabay' in u
        rows.append(dict(file=folder + '/nokia_' + name, kategori=folder, judul=name[:-4], kreator='', sumber='Pixabay' if px else 'Freesound',
                         halaman='', url_unduh=u, lisensi=LIC_PX if px else LIC_FS, durasi='', genre='dipakai di video Nokia 9 PureView'))
    log('nokia copied', len(lic))

def dl(job):
    u, dest = job
    if os.path.exists(dest) and os.path.getsize(dest) > 1000: return True
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        d = get(u, binary=True)
        if len(d) < 1000: raise Exception('too small')
        with open(dest + '.part', 'wb') as f: f.write(d)
        os.replace(dest + '.part', dest); return True
    except Exception as e:
        log('ERR dl', u, e); return False

def probe(path):
    ff = shutil.which('ffprobe')
    if not ff: return ''
    try:
        r = subprocess.run([ff, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                           capture_output=True, text=True, timeout=20, creationflags=0x08000000)
        return '%.1fs' % float(r.stdout.strip())
    except Exception: return ''

def write_outputs():
    ok = [r for r in rows if os.path.exists(os.path.join(ROOT, r['file']))]
    for r in ok:
        if not r['durasi']:
            r['durasi'] = probe(os.path.join(ROOT, r['file'])) or r['durasi']
    ok.sort(key=lambda r: r['file'])
    cols = ['file', 'kategori', 'judul', 'kreator', 'sumber', 'lisensi', 'durasi', 'genre', 'halaman', 'url_unduh']
    with open(os.path.join(ROOT, 'lisensi_pustaka_audio.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(ok)
    # HTML index with players
    cats = {}
    for r in ok: cats.setdefault(r['kategori'], []).append(r)
    parts = ['<!doctype html><meta charset="utf-8"><title>Pustaka Audio</title><style>body{font-family:Segoe UI,Arial;background:#14161a;color:#e8e8e8;margin:24px}'
             'h1{margin:0 0 4px}h2{margin:28px 0 8px;border-bottom:1px solid #333;padding-bottom:4px}input{padding:8px 12px;width:320px;border-radius:6px;border:1px solid #444;background:#1e2127;color:#eee}'
             '.r{display:flex;gap:12px;align-items:center;padding:4px 0;border-bottom:1px solid #22252b}.r audio{height:30px;width:260px}.n{flex:1;font-size:14px}.m{color:#999;font-size:12px;width:220px}'
             'nav a{color:#7cc4ff;margin-right:10px;font-size:13px}</style><h1>Pustaka Audio</h1><p>%d file. Semua bebas dipakai komersial. Detail lisensi: lisensi_pustaka_audio.csv</p>'
             '<input id=q placeholder="cari... (contoh: whoosh, misteri, pop)" oninput="f()"><nav>' % len(ok)]
    parts += ['<a href="#%s">%s</a>' % (slug(c), c) for c in sorted(cats)]
    parts.append('</nav>')
    for c in sorted(cats):
        parts.append('<h2 id="%s">%s (%d)</h2>' % (slug(c), c, len(cats[c])))
        for r in cats[c]:
            parts.append('<div class=r data-k="%s"><audio controls preload=none src="%s"></audio><div class=n>%s</div><div class=m>%s %s | %s</div></div>' % (
                html.escape((r['file'] + ' ' + r['judul']).lower()), html.escape(urllib.parse.quote(r['file'])), html.escape(os.path.basename(r['file'])),
                html.escape(r['durasi']), html.escape(r['judul'][:30]), r['sumber']))
    parts.append('<script>function f(){var q=document.getElementById("q").value.toLowerCase();document.querySelectorAll(".r").forEach(function(e){e.style.display=e.dataset.k.indexOf(q)>=0?"":"none"})}</script>')
    open(os.path.join(ROOT, 'DAFTAR_AUDIO.html'), 'w', encoding='utf8').write(''.join(parts))
    log('DONE files', len(ok), 'of', len(rows))
    json.dump({'done': True, 'files': len(ok), 'planned': len(rows)}, open(os.path.join(ROOT, '_tools', 'status.json'), 'w'))

if __name__ == '__main__':
    log('start')
    nokia()
    mixkit_music()
    sfx()
    log('jobs', len(jobs))
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(dl, jobs))
    log('downloaded ok', sum(res), 'fail', len(res) - sum(res))
    write_outputs()
