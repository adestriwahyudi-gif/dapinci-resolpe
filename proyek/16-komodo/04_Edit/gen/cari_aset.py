# cari_aset.py - search Wikimedia Commons for free-licensed Komodo Short assets, save candidate list + thumbnails.
# Run on adez's PC (Windows python, has internet):  python cari_aset.py
import json, os, re, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '03_Aset', 'kandidat'))
os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'ResolveAssetFetcher/1.0 (short video editing; Python urllib)'}
Q = [
    ('komodo', 'Varanus komodoensis filetype:bitmap', 40),
    ('komodo2', 'komodo dragon walking filetype:bitmap', 16),
    ('komodo3', 'komodo dragon tongue filetype:bitmap', 12),
    ('kerbau', 'water buffalo Bubalus bubalis filetype:bitmap', 14),
    ('kubang', 'water buffalo wallowing mud filetype:bitmap', 10),
    ('rusa', 'Rusa timorensis filetype:bitmap', 14),
    ('buaya', 'Crocodylus porosus filetype:bitmap', 14),
    ('tengkorak', 'Varanus komodoensis skull filetype:bitmap', 12),
    ('rinca', 'Rinca island landscape filetype:bitmap', 14),
    ('savana', 'Komodo National Park savanna filetype:bitmap', 14),
]
OK = re.compile(r'^(cc[ -]by|cc0|public domain|pd|cc-by)', re.I)


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except Exception as e:
            err = e; time.sleep(3 + 4 * i)
    raise err


def strip(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s or '')).strip()[:120]


allc = {}
for key, q, lim in Q:
    p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': '6', 'gsrsearch': q,
         'gsrlimit': str(min(50, lim * 2)), 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata',
         'iiurlwidth': '360', 'iiextmetadatafilter': 'LicenseShortName|Artist|ImageDescription'}
    try:
        js = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p)))
    except Exception as e:
        print('SEARCH FAIL', key, e); continue
    pages = sorted(js.get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 999))
    res = []
    for pg in pages:
        ii = (pg.get('imageinfo') or [{}])[0]
        md = ii.get('extmetadata', {})
        lic = strip(md.get('LicenseShortName', {}).get('value', ''))
        if not OK.match(lic) or ii.get('mime') not in ('image/jpeg', 'image/png') or ii.get('width', 0) < 1200:
            continue
        res.append({'title': pg['title'], 'url': ii['url'], 'thumb': ii.get('thumburl'), 'w': ii['width'],
                    'h': ii['height'], 'lic': lic, 'artist': strip(md.get('Artist', {}).get('value', '')),
                    'desc': strip(md.get('ImageDescription', {}).get('value', '')),
                    'page': ii.get('descriptionurl')})
        if len(res) >= lim: break
    for i, r in enumerate(res):
        r['id'] = '%s_%02d' % (key, i)
        try:
            open(os.path.join(OUT, r['id'] + '.jpg'), 'wb').write(get(r['thumb']))
        except Exception as e:
            r['thumb_err'] = str(e)
        time.sleep(0.4)
    allc[key] = res
    print(key, len(res)); time.sleep(1)
json.dump(allc, open(os.path.join(OUT, 'kandidat.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(OUT, 'SELESAI.txt'), 'w').write('ok %d\n' % sum(len(v) for v in allc.values()))
