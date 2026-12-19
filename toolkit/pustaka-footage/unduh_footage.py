# Pustaka Footage builder: downloads curated free-licensed hook footage (Mixkit Stock Video Free License)
# into D:\Video Kerja\Pustaka Footage\Hook\<kategori>, writes license CSV + HTML index.
# Re-runnable: skips files that already exist. Picks live in _tools\picks.json.
import urllib.request, re, json, os, time, csv, html, shutil
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

ROOT = r"D:\Video Kerja\Pustaka Footage"
TOOLS = os.path.join(ROOT, '_tools')
HOOK = os.path.join(ROOT, 'Hook')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36'}
LIC = 'Mixkit Stock Video Free License (bebas komersial termasuk YouTube, tanpa atribusi) https://mixkit.co/license/#videoFree'
lock = Lock()
LOG = open(os.path.join(TOOLS, 'log_unduh.txt'), 'a', encoding='utf8')

def log(*a):
    with lock:
        LOG.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n'); LOG.flush()

PICKS = json.load(open(os.path.join(TOOLS, 'picks.json'), encoding='utf8'))
TOTAL = sum(len(v) for v in PICKS.values())
ST = {'state': 'running', 'total': TOTAL, 'done': 0, 'skip': 0, 'fail': 0, 'mb': 0.0, 'start': time.strftime('%H:%M:%S')}

def save_status():
    with lock:
        json.dump(ST, open(os.path.join(TOOLS, 'status.json'), 'w'), indent=1)

def get(u, tries=3):
    err = None
    for t in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode('utf8', 'ignore')
        except Exception as e:
            err = e; time.sleep(2 + 3 * t)
    raise err

def fetch_file(u, dest, tries=3):
    err = None
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r, open(dest + '.part', 'wb') as f:
                shutil.copyfileobj(r, f, 1 << 20)
            os.replace(dest + '.part', dest)
            return os.path.getsize(dest)
        except Exception as e:
            err = e; time.sleep(3 + 4 * t)
    raise err

rows = []

def short(s, n=34):
    s = re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')
    return s[:n].strip('_')

def work(job):
    cat, nn, (vid, slug, ori, title) = job
    page = 'https://mixkit.co/free-stock-video/%s/' % slug
    fname = '%s_%02d_%s_%s_mixkit%s.mp4' % (cat[3:], nn, short(re.sub(r'-\d+$', '', slug)), ori, vid)
    dest = os.path.join(HOOK, cat, fname)
    row = dict(kategori=cat, file='Hook/%s/%s' % (cat, fname), judul=title, orientasi='vertikal' if ori == 'V' else 'horizontal',
               sumber='Mixkit', halaman=page, lisensi=LIC, durasi='', resolusi='', deskripsi='')
    try:
        h = get(page)
        if '"license":"https://mixkit.co/license/#videoFree"' not in h:
            raise Exception('bukan lisensi videoFree')
        m = re.search(r'"duration":"PT(\d+)M(\d+)S"', h)
        if m: row['durasi'] = '%d dtk' % (int(m.group(1)) * 60 + int(m.group(2)))
        m = re.search(r'"@type":"VideoObject"[^{}]*?"description":"([^"]*)"', h)
        if m: row['deskripsi'] = html.unescape(m.group(1))
        opts = [html.unescape(o) for o in re.findall(r'value="(/free-stock-video/download/%s/\?[^"]+)"' % vid, h)]
        if not opts: raise Exception('tidak ada opsi unduh')
        pick = next((o for o in opts if 'type=1080p' in o), None) or next((o for o in opts if 'type=720p' in o), opts[0])
        mt = re.search(r'type=([^&]+)', pick)
        row['resolusi'] = mt.group(1) if mt else '720p'
        if os.path.exists(dest) and os.path.getsize(dest) > 100000:
            ST['skip'] += 1; rows.append(row); return
        modal = get('https://mixkit.co' + pick)
        m = re.search(r'data-download--modal-url-value="([^"]+)"', modal)
        if not m: raise Exception('url file tidak ditemukan')
        url = html.unescape(m.group(1))
        if url.endswith('-720.mp4'):   # older items only offer a 'default' 720p button; try the 1080p file first
            u1080 = url[:-8] + '-1080.mp4'
            try:
                urllib.request.urlopen(urllib.request.Request(u1080, headers=UA, method='HEAD'), timeout=20).close()
                url = u1080; row['resolusi'] = '1080p'
            except Exception:
                pass
        size = fetch_file(url, dest)
        with lock:
            ST['done'] += 1; ST['mb'] = round(ST['mb'] + size / 1048576, 1)
        rows.append(row)
        log('OK', fname, round(size / 1048576, 1), 'MB')
    except Exception as e:
        with lock: ST['fail'] += 1
        log('GAGAL', cat, vid, slug, e)
    save_status()

TIPS = {
 '01_gelap_cahaya': 'Reveal dari gelap: taruh di atas produk dengan blend Screen/Add, atau jadikan latar sebelum produk menyala.',
 '02_asap_kabut': 'Overlay misteri: blend Screen di atas produk/teks, opacity 40-70%. Cocok untuk hook "rahasia..."',
 '03_partikel_bokeh': 'Lapisan suasana: Screen/Add di atas judul atau produk, beri kesan premium dan hidup.',
 '04_uang_bisnis': 'Hook bisnis/ekonomi: "Kenapa harga X mahal?", "Bisnis ini untung berapa?"',
 '05_kota_timelapse': 'Pembuka cerita bisnis/kota: ritme cepat, cocok di bawah teks pertanyaan besar.',
 '06_hp_teknologi': 'Hook produk HP dan aplikasi: tangan scroll/ketik, tempel layar HP di atasnya (Corner Pin / Surface Tracker).',
 '07_api_percikan': 'Hook energi/drama: transisi ledakan debu, percikan di belakang produk saat reveal.',
 '08_toko_belanja': 'Hook harga/belanja: kasir, mal, paket online.',
 '09_kopi_makanan': 'Hook kuliner/kedai: tuang kopi, biji kopi jatuh (cocok seri Kopi 150 Ribu).',
 '10_waktu_jam': 'Hook urgensi: "Dalam 10 detik...", "Sebelum terlambat...", jam pasir, alarm.',
 '11_alam_dramatis': 'Hook dramatis: petir dan badai untuk "krisis", "jatuhnya brand X".',
 '12_abstrak_glitch': 'Transisi dan efek kaget: glitch/static 3-6 frame di antara potongan, blend Screen.',
 '13_tangan_kerja': 'Faceless B-roll: tangan mengetik/menulis untuk narasi kerja, riset, bisnis online.',
 '14_pabrik_logistik': 'Hook "di balik layar": pabrik, robot, kirim paket, rantai pasok.',
}

def write_index():
    rows.sort(key=lambda r: r['file'])
    with open(os.path.join(ROOT, 'lisensi_pustaka_footage.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['kategori', 'file', 'judul', 'orientasi', 'resolusi', 'durasi', 'sumber', 'halaman', 'lisensi', 'deskripsi'])
        w.writeheader(); w.writerows(rows)
    by = {}
    for r in rows: by.setdefault(r['kategori'], []).append(r)
    css = ('body{font-family:Segoe UI,Arial,sans-serif;background:#111;color:#eee;margin:0;padding:16px}h1{margin:0 0 4px}'
           '.note{color:#aaa;margin:0 0 16px}h2{margin:28px 0 4px;border-bottom:1px solid #333;padding-bottom:4px}'
           '.tip{color:#f5b942;margin:0 0 10px}.grid{display:flex;flex-wrap:wrap;gap:12px}'
           '.c{background:#1c1c1c;border-radius:8px;padding:8px;width:220px}.c video{width:100%;max-height:300px;background:#000;border-radius:6px}'
           '.t{font-size:13px;margin:6px 0 2px}.m{font-size:11px;color:#999;word-break:break-all}input{padding:8px;width:280px;margin-bottom:8px}')
    out = ['<!doctype html><meta charset="utf-8"><title>Pustaka Footage Hook</title><style>%s</style>' % css,
           '<h1>Pustaka Footage Hook</h1><p class="note">%d klip dari Mixkit (Stock Video Free License, bebas komersial termasuk YouTube, tanpa atribusi). '
           'Detail lisensi per file: lisensi_pustaka_footage.csv</p>' % len(rows),
           '<input id="q" placeholder="cari judul..." oninput="for(const c of document.querySelectorAll(\'.c\'))c.style.display=c.dataset.k.includes(this.value.toLowerCase())?\'\':\'none\'">']
    for cat in sorted(by):
        out.append('<h2>%s</h2><p class="tip">%s</p><div class="grid">' % (cat, html.escape(TIPS.get(cat, ''))))
        for r in by[cat]:
            src = urllib.request.pathname2url(r['file'])
            out.append('<div class="c" data-k="%s"><video src="%s" controls muted loop preload="metadata"></video><div class="t">%s</div>'
                       '<div class="m">%s, %s, %s<br>%s<br><a href="%s" style="color:#6cf">halaman Mixkit</a></div></div>' % (
                html.escape((r['judul'] + ' ' + r['file']).lower()), src, html.escape(r['judul']), r['orientasi'], r['resolusi'], r['durasi'],
                html.escape(os.path.basename(r['file'])), r['halaman']))
        out.append('</div>')
    open(os.path.join(ROOT, 'DAFTAR_FOOTAGE.html'), 'w', encoding='utf8').write('\n'.join(out))

if __name__ == '__main__':
    for cat in PICKS: os.makedirs(os.path.join(HOOK, cat), exist_ok=True)
    jobs = [(cat, i + 1, it) for cat, items in PICKS.items() for i, it in enumerate(items)]
    log('MULAI', len(jobs), 'klip')
    save_status()
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(work, jobs))
    write_index()
    ST['state'] = 'selesai'; ST['end'] = time.strftime('%H:%M:%S'); save_status()
    log('SELESAI', ST)
