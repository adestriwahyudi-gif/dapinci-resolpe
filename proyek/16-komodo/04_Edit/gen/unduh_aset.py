# unduh_aset.py - download the picked Commons images (API thumbnail <= 2560 px wide, or the original if smaller) + licenses.
import json, os, sys, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.normpath(os.path.join(HERE, '..', '..', '03_Aset'))
UA = {'User-Agent': 'ResolveAssetFetcher/1.0 (short video editing; Python urllib)'}
PICK = json.load(open(os.path.join(HERE, 'pilih_aset.json'), encoding='utf-8'))   # {name: candidate id}
WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 3840
cand = {}
for k in ('kandidat', 'kandidat2'):
    p = os.path.join(A, k, 'kandidat.json')
    if os.path.exists(p):
        for lst in json.load(open(p, encoding='utf-8')).values():
            for r in lst: cand[r['id'] if k == 'kandidat' else 'k2_' + r['id']] = r
os.makedirs(os.path.join(A, 'web'), exist_ok=True)
log = open(os.path.join(HERE, 'unduh_aset.log'), 'a', encoding='utf-8')


def say(*a):
    log.write(' '.join(str(x) for x in a) + '\n'); log.flush()


def get(url, timeout=40):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as f:
        return f.read()


lines = ['Aset foto Short Komodo (Wikimedia Commons). Wajib cantumkan kredit untuk lisensi CC BY / CC BY-SA.', '']
for name, cid in PICK.items():
    r = cand.get(cid)
    if not r: say('MISSING', name, cid); continue
    out = os.path.join(A, 'web', name + '.jpg')
    if not os.path.exists(out):
        for i in range(3):
            try:
                q = {'action': 'query', 'format': 'json', 'titles': r['title'], 'prop': 'imageinfo', 'iiprop': 'url',
                     'iiurlwidth': str(min(WIDTH, r['w']))}
                js = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q)))
                ii = list(js['query']['pages'].values())[0]['imageinfo'][0]
                url = ii.get('thumburl') if r['w'] > WIDTH else ii['url']
                data = get(url.split('?')[0])
                open(out, 'wb').write(data); say(name, 'ok', len(data)); break
            except Exception as e:
                say('retry', name, repr(e)); time.sleep(25 + 35 * i)
        time.sleep(8.0)
    lines.append('%s.jpg | %s | %s | %s | %s' % (name, r['title'], r['artist'], r['lic'], r['page']))
open(os.path.join(A, 'lisensi_aset.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
say('SELESAI')
