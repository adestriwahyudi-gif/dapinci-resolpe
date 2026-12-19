# unduh_sisa.py: download only the picks whose file is still missing, slowly (Mixkit returns 429 when hammered).
# One request at a time, 4 s apart, long back-off on 429. Writes _tools/status.json + log_unduh.txt.
import urllib.request, urllib.error, re, json, os, time, html, shutil
ROOT = r"D:\Video Kerja\Pustaka Footage"
TOOLS = os.path.join(ROOT, '_tools'); HOOK = os.path.join(ROOT, 'Hook')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36'}
LOG = open(os.path.join(TOOLS, 'log_unduh.txt'), 'a', encoding='utf8')
def log(*a): LOG.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n'); LOG.flush()
PICKS = json.load(open(os.path.join(TOOLS, 'picks.json'), encoding='utf8'))
def short(s, n=34): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:n].strip('_')
def fname(cat, nn, vid, slug, ori): return '%s_%02d_%s_%s_mixkit%s.mp4' % (cat[3:], nn, short(re.sub(r'-\d+$', '', slug)), ori, vid)
def req(u, method='GET', tries=6):
    for t in range(tries):
        time.sleep(4)
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA, method=method), timeout=60)
        except urllib.error.HTTPError as e:
            if e.code == 429: log('429, tunggu', 60 * (t + 1), 'dtk'); time.sleep(60 * (t + 1)); continue
            if e.code == 404: raise
            time.sleep(5)
        except Exception:
            time.sleep(5)
    raise Exception('gagal setelah %d percobaan' % tries)
todo = [(cat, i + 1, it) for cat, items in PICKS.items() for i, it in enumerate(items)
        if not (os.path.exists(os.path.join(HOOK, cat, fname(cat, i + 1, it[0], it[1], it[2]))) and
                os.path.getsize(os.path.join(HOOK, cat, fname(cat, i + 1, it[0], it[1], it[2]))) > 100000)]
ST = {'state': 'running', 'sisa_awal': len(todo), 'done': 0, 'fail': 0, 'start': time.strftime('%H:%M:%S')}
def save(): json.dump(ST, open(os.path.join(TOOLS, 'status.json'), 'w'), indent=1)
save(); log('MULAI unduh_sisa', len(todo), 'klip; jeda 120 dtk dulu'); time.sleep(120)
for cat, nn, (vid, slug, ori, title) in todo:
    dest = os.path.join(HOOK, cat, fname(cat, nn, vid, slug, ori))
    try:
        h = req('https://mixkit.co/free-stock-video/%s/' % slug).read().decode('utf8', 'ignore')
        if '"license":"https://mixkit.co/license/#videoFree"' not in h: raise Exception('bukan lisensi videoFree')
        opts = [html.unescape(o) for o in re.findall(r'value="(/free-stock-video/download/%s/\?[^"]+)"' % vid, h)]
        pick = next((o for o in opts if 'type=1080p' in o), None) or next((o for o in opts if 'type=720p' in o), opts[0])
        modal = req('https://mixkit.co' + pick).read().decode('utf8', 'ignore')
        url = html.unescape(re.search(r'data-download--modal-url-value="([^"]+)"', modal).group(1))
        if url.endswith('-720.mp4'):
            try: req(url[:-8] + '-1080.mp4', 'HEAD', tries=1).close(); url = url[:-8] + '-1080.mp4'
            except Exception: pass
        with req(url) as r, open(dest + '.part', 'wb') as f: shutil.copyfileobj(r, f, 1 << 20)
        os.replace(dest + '.part', dest); ST['done'] += 1
        log('OK', os.path.basename(dest), round(os.path.getsize(dest) / 1048576, 1), 'MB')
    except Exception as e:
        ST['fail'] += 1; log('GAGAL', cat, vid, slug, e)
    save()
ST['state'] = 'selesai'; ST['end'] = time.strftime('%H:%M:%S'); save(); log('SELESAI unduh_sisa', ST)
