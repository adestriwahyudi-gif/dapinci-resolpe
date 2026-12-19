# mklisensi.py - writes 03_Aset/lisensi_aset.txt for one video of the 4-video job (same file in every gen folder).
# Inputs in gen/: footage_used.json (paths relative to Pustaka Footage, optional), audio_plan.json, audio_used.json (SFX,
# relative to Pustaka Audio/SFX), lisensi_catatan.json (optional extra lines: foto, buatan, font, referensi).
# Poco M3: + lisensi_catatan.json 'audio_proyek' (music/SFX downloaded for this video into 03_Aset/audio) and
# 'atribusi' (extra lines for the attribution block: photos, logos, icons).
# python mklisensi.py
import csv, json, os
G = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(os.path.dirname(G))
LIB = os.environ.get('LIB_ROOT', 'D:/Video Kerja/')


def rows(path, key):
    return {r[key].replace('\\', '/'): r for r in csv.DictReader(open(path, encoding='utf-8-sig'))}


def jl(name, default):
    p = os.path.join(G, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def main():
    fo = rows(LIB + 'Pustaka Footage/lisensi_pustaka_footage.csv', 'file')
    au = rows(LIB + 'Pustaka Audio/lisensi_pustaka_audio.csv', 'file')
    name = os.environ.get('PNAME', os.path.basename(P))
    L = ['DAFTAR ASET & LISENSI - %s' % name, '=' * 60, ''] + jl('lisensi_catatan.json', {}).get('pembuka', [
         'Semua aset pihak ketiga di video ini berlisensi bebas pakai komersial (termasuk YouTube).',
         'Aset dengan lisensi yang MEWAJIBKAN atribusi ditandai [ATRIBUSI] - cantumkan di deskripsi video.']) + ['']
    need = []
    foot = jl('footage_used.json', [])
    if foot:
        L += ['FOOTAGE (%s)' % jl('lisensi_catatan.json', {}).get('footage_ket', 'dipakai sebagai cuplikan/frame di layar HP, sudah diolah: hitam-putih, dither, piksel'), '-' * 60]
        for f in foot:
            r = fo.get(f, {})
            L += ['- %s' % os.path.basename(f), '  sumber : %s  %s' % (r.get('sumber', '?'), r.get('halaman', '')),
                  '  lisensi: %s' % r.get('lisensi', '?')]
        L.append('')

    def aud(f, sub=''):
        r = dict(au.get(sub + f, {}))
        u = r.get('url_unduh', '')
        if not r.get('halaman') and 'freesound.org/previews/' in u:   # older rows only kept the preview URL
            r['halaman'] = 'https://freesound.org/s/%s/' % u.rsplit('/', 1)[1].split('_')[0]
            r['kreator'] = r.get('kreator') or 'pengguna Freesound (lihat halaman)'
        lic = r.get('lisensi', '?'); att = 'atribusi' in lic.lower() and 'tanpa atribusi' not in lic.lower()
        if att: need.append('"%s" oleh %s (%s) - %s' % (r.get('judul', f), r.get('kreator', '?'), r.get('sumber', '?'), r.get('halaman', '')))
        return ['- %s%s' % ('[ATRIBUSI] ' if att else '', os.path.basename(f)),
                '  judul  : %s - %s' % (r.get('judul', '?'), r.get('kreator', '?')),
                '  sumber : %s  %s' % (r.get('sumber', '?'), r.get('halaman', '')), '  lisensi: %s' % lic]
    suara = jl('lisensi_catatan.json', {}).get('suara', [])
    if suara:
        L += ['SUARA AI (VO DAN NYANYIAN)', '-' * 60] + suara + ['']
    foto = jl('lisensi_catatan.json', {}).get('foto', [])
    if foto:
        L += ['FOTO (tampil di video)', '-' * 60] + foto + ['']
    cat = jl('lisensi_catatan.json', {})
    if cat.get('audio_proyek'):
        L += ['MUSIK & SFX KHUSUS VIDEO INI (03_Aset/audio)', '-' * 60] + cat['audio_proyek'] + ['']
    need += cat.get('atribusi', [])
    L += ['MUSIK LATAR (BGM, dari Pustaka Audio)', '-' * 60]
    if not jl('audio_plan.json', {}).get('bgm'): L.append('(menyusul setelah VO dan audio final)')
    for b in jl('audio_plan.json', {}).get('bgm', []):
        L += aud(b['src']) + ['  dipakai: ' + b['ket'] if b.get('ket') else '  dipakai: adegan %d-%d' % tuple(b['scenes'])]
    L += ['', 'EFEK SUARA (SFX, dari Pustaka Audio)', '-' * 60]
    if not jl('audio_used.json', []): L.append('(menyusul setelah VO dan audio final)')
    for f in jl('audio_used.json', []):
        L += aud(f, 'SFX/')
    L += ['', 'DIBUAT SENDIRI (tanpa lisensi pihak ketiga)', '-' * 60]
    L += jl('lisensi_catatan.json', {}).get('buatan', [
        'Model HP 3D/2D, ikon, grafik, tekstur kertas/latar, caption: digambar dengan skrip (04_Edit/gen) - milik proyek ini.'])
    fonts = jl('lisensi_catatan.json', {}).get('font', [])
    if fonts: L += ['', 'FONT', '-' * 60] + fonts
    ref = jl('lisensi_catatan.json', {}).get('referensi', [])
    if ref: L += ['', 'REFERENSI GAYA (hanya acuan, TIDAK ada gambarnya di video)', '-' * 60] + ref
    L += ['', 'ATRIBUSI WAJIB (salin ke deskripsi video)', '-' * 60] + (need or ['(tidak ada - semua aset tanpa kewajiban atribusi)'])
    os.makedirs(os.path.join(P, '03_Aset'), exist_ok=True)
    open(os.path.join(P, '03_Aset', 'lisensi_aset.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(len(L), 'lines,', len(need), 'need attribution')


if __name__ == '__main__':
    main()
