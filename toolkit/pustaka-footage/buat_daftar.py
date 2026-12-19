# buat_daftar.py picks.json probe.txt outdir : final DAFTAR_FOOTAGE.html + lisensi_pustaka_footage.csv from real probe data
import json, re, sys, os, csv, html, urllib.request
picks = json.load(open(sys.argv[1])); probe = {}
for l in open(sys.argv[2]).read().splitlines()[1:]:
    f = l.split('|')
    if len(f) >= 7: probe[f[0]] = dict(w=f[1], h=f[2], dur=f[3], fps=f[4], codec=f[5], mb=f[6])
out = sys.argv[3]; os.makedirs(out, exist_ok=True)
LIC = 'Mixkit Stock Video Free License (bebas komersial termasuk YouTube, tanpa atribusi) https://mixkit.co/license/#videoFree'
TIPS = {
 '01_gelap_cahaya': 'Reveal dari gelap: taruh di atas produk dengan blend Screen/Add, atau jadikan latar sebelum produk menyala.',
 '02_asap_kabut': 'Overlay misteri: blend Screen di atas produk/teks, opacity 40-70%. Cocok untuk hook "rahasia...".',
 '03_partikel_bokeh': 'Lapisan suasana: Screen/Add di atas judul atau produk, kesan premium dan hidup.',
 '04_uang_bisnis': 'Hook bisnis/ekonomi: "Kenapa harga X mahal?", "Bisnis ini untung berapa?".',
 '05_kota_timelapse': 'Pembuka cerita bisnis/kota: ritme cepat, cocok di bawah teks pertanyaan besar.',
 '06_hp_teknologi': 'Hook produk HP dan aplikasi: tangan scroll/ketik, tempel layar HP di atasnya (Corner Pin / Surface Tracker).',
 '07_api_percikan': 'Hook energi/drama: ledakan debu sebagai transisi, percikan di belakang produk saat reveal.',
 '08_toko_belanja': 'Hook harga/belanja: kasir, mal, paket online.',
 '09_kopi_makanan': 'Hook kuliner/kedai: tuang kopi, biji kopi jatuh (cocok seri Kopi 150 Ribu).',
 '10_waktu_jam': 'Hook urgensi: "Dalam 10 detik...", "Sebelum terlambat...", jam pasir, alarm.',
 '11_alam_dramatis': 'Hook dramatis: awan cepat, petir, badai untuk "krisis" atau "jatuhnya brand X".',
 '12_abstrak_glitch': 'Transisi dan efek kaget: glitch/static 3-6 frame di antara potongan, blend Screen.',
 '13_tangan_kerja': 'Faceless B-roll: tangan mengetik/menulis untuk narasi kerja, riset, bisnis online.',
 '14_pabrik_logistik': 'Hook "di balik layar": pabrik, kirim paket, rantai pasok.',
}
def short(s, n=34): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:n].strip('_')
rows = []
for cat, items in picks.items():
    for i, (vid, slug, ori, title) in enumerate(items):
        fn = '%s_%02d_%s_%s_mixkit%s.mp4' % (cat[3:], i + 1, short(re.sub(r'-\d+$', '', slug)), ori, vid)
        p = probe.get(fn)
        if not p: continue
        w, h = int(p['w'] or 0), int(p['h'] or 0)
        fps = p['fps']; fr = round(eval(fps), 2) if re.fullmatch(r'\d+/\d+', fps or '') else fps
        rows.append(dict(kategori=cat, file='Hook/%s/%s' % (cat, fn), judul=title,
                         orientasi='vertikal 9:16' if h > w else 'horizontal 16:9', resolusi='%dx%d' % (w, h),
                         durasi_detik=p['dur'], fps=fr, ukuran_mb=p['mb'], sumber='Mixkit',
                         halaman='https://mixkit.co/free-stock-video/%s/' % slug, lisensi=LIC))
with open(os.path.join(out, 'lisensi_pustaka_footage.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
nv = sum(r['orientasi'].startswith('vert') for r in rows)
css = ('body{font-family:Segoe UI,Arial,sans-serif;background:#111;color:#eee;margin:0;padding:16px}h1{margin:0 0 4px}'
       '.note{color:#aaa;margin:0 0 12px;max-width:900px}h2{margin:28px 0 4px;border-bottom:1px solid #333;padding-bottom:4px}'
       '.tip{color:#f5b942;margin:0 0 10px}.grid{display:flex;flex-wrap:wrap;gap:12px}'
       '.c{background:#1c1c1c;border-radius:8px;padding:8px;width:200px}.c video{width:100%;height:300px;object-fit:contain;background:#000;border-radius:6px}'
       '.t{font-size:13px;margin:6px 0 2px}.m{font-size:11px;color:#999;word-break:break-all}.v{color:#7fd17f}.h{color:#8ab4f8}'
       'input,select{padding:8px;margin:0 8px 8px 0;background:#222;color:#eee;border:1px solid #444;border-radius:6px}')
js = ("function f(){const q=document.getElementById('q').value.toLowerCase(),o=document.getElementById('o').value;"
      "for(const c of document.querySelectorAll('.c'))c.style.display=(c.dataset.k.includes(q)&&(!o||c.dataset.o==o))?'':'none'}")
H = ['<!doctype html><meta charset="utf-8"><title>Pustaka Footage Hook</title><style>%s</style><script>%s</script>' % (css, js),
     '<h1>Pustaka Footage Hook</h1>',
     '<p class="note">%d klip (%d vertikal, %d horizontal) dari Mixkit, Stock Video Free License: bebas dipakai komersial termasuk YouTube, '
     'tanpa atribusi. Detail per file di lisensi_pustaka_footage.csv. Arahkan kursor lalu klik play untuk pratinjau.</p>' % (len(rows), nv, len(rows) - nv),
     '<input id="q" placeholder="cari judul..." oninput="f()"><select id="o" onchange="f()"><option value="">semua orientasi</option>'
     '<option value="v">vertikal saja</option><option value="h">horizontal saja</option></select>']
by = {}
for r in rows: by.setdefault(r['kategori'], []).append(r)
for cat in sorted(by):
    H.append('<h2>%s (%d)</h2><p class="tip">%s</p><div class="grid">' % (cat, len(by[cat]), html.escape(TIPS.get(cat, ''))))
    for r in by[cat]:
        o = 'v' if r['orientasi'].startswith('vert') else 'h'
        H.append('<div class="c" data-o="%s" data-k="%s"><video src="%s" controls muted loop preload="metadata"></video>'
                 '<div class="t">%s</div><div class="m"><span class="%s">%s</span> &middot; %s &middot; %s dtk &middot; %s MB<br>%s<br>'
                 '<a href="%s" style="color:#6cf">halaman Mixkit</a></div></div>' % (
                 o, html.escape((r['judul'] + ' ' + r['file']).lower()), urllib.request.pathname2url(r['file']), html.escape(r['judul']),
                 o, r['orientasi'], r['resolusi'], r['durasi_detik'], r['ukuran_mb'], html.escape(os.path.basename(r['file'])), r['halaman']))
    H.append('</div>')
open(os.path.join(out, 'DAFTAR_FOOTAGE.html'), 'w', encoding='utf8').write('\n'.join(H))
print(len(rows), 'rows,', nv, 'vertical')
