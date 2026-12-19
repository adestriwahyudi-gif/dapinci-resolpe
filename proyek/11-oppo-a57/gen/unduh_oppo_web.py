# unduh_oppo_web.py - official OPPO A57 page images (oppo.com/id) -> 03_Aset/oppo_web (run on the PC, detached)
import urllib.request, os, json, time
OUT = 'D:/Video Kerja/Oppo A57/03_Aset/oppo_web/'
URLS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'oppo_web_urls.json')))
log = []
for u in URLS:
    fn = OUT + u.split('/')[-1]
    if os.path.exists(fn) and os.path.getsize(fn) > 1000: log.append([fn, 'ada']); continue
    try:
        req = urllib.request.Request('https://www.oppo.com' + u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36', 'Referer': 'https://www.oppo.com/id/smartphones/series-a/a57/', 'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8', 'Accept-Language': 'en-US,en;q=0.9'})
        d = urllib.request.urlopen(req, timeout=30).read()
        open(fn, 'wb').write(d); log.append([fn, len(d)])
    except Exception as e:
        log.append([fn, 'GAGAL ' + str(e)])
    time.sleep(0.3)
json.dump(log, open(OUT + '_log.json', 'w'), indent=1)
