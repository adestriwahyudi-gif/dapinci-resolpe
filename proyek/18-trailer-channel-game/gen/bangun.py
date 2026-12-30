# bangun.py: menyusun timeline trailer dari gen\comp\rencana.json. Pakai lewat run_script_unsafe: exec(open(...).read()) lalu panggil mulai(), pasang(a, b), transisi(), warna(), suara(), periksa()
import json, os
assert project.GetName() == "Trailer Channel"
V3 = 'D:\\Video Kerja\\'; R_ = V3 + 'Trailer Channel\\'; NAMA_TL = 'Trailer Channel 01'
P_ = json.load(open(R_ + 'gen\\comp\\rencana.json')); K, INFO = P_['klip'], P_['info']
mp = project.GetMediaPool(); root = mp.GetRootFolder(); pm = resolve.GetProjectManager()
def folder(n):
    for f in root.GetSubFolderList():
        if f.GetName() == n: return f
    return mp.AddSubFolder(root, n)
FF, FB, FS, FT = folder('Footage'), folder('Bahan buatan'), folder('Suara'), folder('Timeline')
def impor(f, p):
    n = os.path.basename(p)
    for c in f.GetClipList():
        if c.GetName() == n: return c
    mp.SetCurrentFolder(f); r = mp.ImportMedia([p]); assert r, p; return r[0]
media_ = lambda s: impor(FF, V3 + INFO[s]['path'].replace('/', '\\')) if s in INFO else impor(FB, R_ + '1 Bahan\\' + s)
def tl_():
    for i in range(project.GetTimelineCount()):
        t = project.GetTimelineByIndex(i + 1)
        if t.GetName() == NAMA_TL: return t
TREK = ['Footage', 'Judul belakang + langit', 'Tambahan', 'Potongan tokoh', 'Judul', 'Overlay', 'Nama teknik (matikan kalau tidak perlu)']
def mulai():
    if tl_(): assert mp.DeleteTimelines([tl_()])
    mp.SetCurrentFolder(FT); t = mp.CreateEmptyTimeline(NAMA_TL); project.SetCurrentTimeline(t); t.SetStartTimecode('00:00:00:00')
    media_('st_mata').SetClipProperty('FPS', '30')                            # klip mata 25 fps diputar 30 fps: zoom ke mata jadi mulus
    # subtitle WAJIB paling dulu, selagi timeline kosong (kalau belakangan jatuhnya di ujung timeline, dan menghapusnya membuat Resolve crash)
    t.AddTrack('subtitle'); x = mp.AppendToTimeline([impor(FT, R_ + '1 Bahan\\subtitle_trailer.srt')])
    n = next((j for j in range(1, t.GetTrackCount('subtitle') + 1) if t.GetItemListInTrack('subtitle', j)), 1); t.SetTrackName('subtitle', n, 'Subtitle (nyalakan kalau perlu)'); t.SetTrackEnable('subtitle', n, False)
    sub = [t.GetTrackCount('subtitle'), n, len(t.GetItemListInTrack('subtitle', n) or []), (t.GetItemListInTrack('subtitle', n) or [None])[0] and t.GetItemListInTrack('subtitle', n)[0].GetStart()]
    while t.GetTrackCount('video') < 7: t.AddTrack('video')
    while t.GetTrackCount('audio') < 5: t.AddTrack('audio', 'stereo')
    for i, n in enumerate(TREK): t.SetTrackName('video', i + 1, n)
    for i, n in enumerate(['VO', 'Musik', 'SFX 1', 'SFX 2', 'SFX 3']): t.SetTrackName('audio', i + 1, n)
    return t.GetStartFrame(), [t.GetTrackCount(x) for x in ('video', 'audio')], t.GetTrackSubType('audio', 1), sub
klipv = lambda t, n: [i for i in t.GetItemListInTrack('video', n) if i.GetType() == 'video']
def cari(t, trek, rec): return next((i for i in klipv(t, trek) if i.GetStart() == t.GetStartFrame() + rec), None)
def atur(i, k, n, H):
    """nama, comp, zoom, dan mode satu klip"""
    if k.get('alir'): i.SetProperty('RetimeProcess', resolve.RETIME_OPTICAL_FLOW); i.SetProperty('MotionEstimation', resolve.MOTION_EST_ENHANCED_BETTER)
    i.SetName((k.get('nama') or k['adegan']).replace(':', ' -'))
    if k.get('comp'):
        c = i.ImportFusionComp(R_ + 'gen\\comp\\' + k['comp'])
        if not c: H.append((n, k['comp'], 'COMP GAGAL'))
    z = k.get('zoom')
    if z: i.SetProperty('ZoomX', z); i.SetProperty('ZoomY', z)
    if k.get('pan'): i.SetProperty('Pan', k['pan'])
    if k.get('tilt'): i.SetProperty('Tilt', k['tilt'])
    if k.get('mode'): i.SetProperty('CompositeMode', {'Screen': resolve.COMPOSITE_SCREEN, 'Overlay': resolve.COMPOSITE_OVERLAY}[k['mode']])
    if k.get('op'): i.SetProperty('Opacity', float(k['op']))
    if k.get('dz'): i.SetProperty('DynamicZoomEnabled', True); i.SetProperty('DynamicZoomEase', resolve.DYNAMIC_ZOOM_EASE_IN_AND_OUT)
def ganti(*nomor):
    """pasang ulang klip nomor n TANPA menggeser klip lain (dipakai untuk perbaikan kecil). Transisi di tepi klip itu harus dipasang lagi lewat transisi_satu"""
    t = tl_(); project.SetCurrentTimeline(t); S0 = t.GetStartFrame(); H = []
    for n in nomor:
        k = K[n]; m = media_(k['sumber']); i = cari(t, k['trek'], k['rec'])
        if i: assert t.DeleteClips([i], False)
        fps = float(m.GetClipProperty('FPS') or 30); fps = {23.976: 23.976, 29.97: 30, 59.94: 60}.get(round(fps, 3), fps); L = int(round(k['lama'] * fps / 30)); lapis = (k['b'] - k['a']) / L * 100
        if k.get('pelan'): L = k['b'] - k['a']; lapis = k['pelan']
        mp.AppendToTimeline([{'mediaPoolItem': m, 'startFrame': k['a'], 'endFrame': k['a'] + L, 'trackIndex': k['trek'], 'recordFrame': S0 + k['rec'], 'mediaType': 1}]); i = cari(t, k['trek'], k['rec'])
        if not i: H.append((n, 'TIDAK MASUK')); continue
        if abs(lapis - 100) > .2: H.append((n, 'kecepatan', round(lapis, 2), i.SetSpeed({'Percentage': lapis}))); i = cari(t, k['trek'], k['rec'])
        atur(i, k, n, H); warnai(i, k, H)
        if i.GetDuration() != k['lama']: H.append((n, k['adegan'], 'jadi', i.GetDuration(), 'harus', k['lama']))
    pm.SaveProject(); return H
def warnai(i, k, H):
    s = k.get('grup')
    if not s: return
    G = {g.GetName(): g for g in (project.GetColorGroupsList() or [])}
    if k.get('bw'): H.append(('bw', i.GetNodeGraph().SetLUT(1, 'Channel\\SE_Hitam_Putih.cube'))); return
    H.append(('grup', i.AssignToColorGroup(G[GRUP[s][0]]))); cdl(i, k)
    if k.get('ubah'): i.GetNodeGraph().SetLUT(1, 'Channel\\SE_Bunga_Biru.cube')
def cdl(i, k):
    g = k.get('terang')
    if g: i.SetCDL({'NodeIndex': '1', 'Slope': f'{g} {g} {g}', 'Offset': '0.0 0.0 0.0', 'Power': '0.94 0.94 0.94', 'Saturation': '1.0'})
    if k.get('malam'): i.SetCDL({'NodeIndex': '1', 'Slope': '0.86 1.00 1.26', 'Offset': '-0.006 0.0 0.012', 'Power': '0.98 0.96 0.92', 'Saturation': '0.74'})
def comp_baru(*nomor):
    """ganti isi comp saja (klip, kecepatan, warna, dan transisi tetap)"""
    t = tl_(); project.SetCurrentTimeline(t); H = []
    for n in nomor:
        k = K[n]; i = cari(t, k['trek'], k['rec']); c = i.ImportFusionComp(R_ + 'gen\\comp\\' + k['comp']); N = i.GetFusionCompNameList(); H.append((n, k['adegan'], bool(c), len(N)))
        while len(i.GetFusionCompNameList()) > 1:
            if not i.DeleteFusionCompByName(i.GetFusionCompNameList()[0]): break
        H[-1] += (len(i.GetFusionCompNameList()),)
    pm.SaveProject(); return H
def nomor(teks, trek=None): return [(n, k['adegan'], k['trek'], k['rec'], k.get('nama') or k['sumber']) for n, k in enumerate(K) if (teks in k['adegan'] or teks in (k.get('comp') or '')) and (trek is None or k['trek'] == trek)]
def pasang(a, b):
    t = tl_(); project.SetCurrentTimeline(t); S0 = t.GetStartFrame(); H = []
    for n in range(a, min(b, len(K))):
        k = K[n]; m = media_(k['sumber']); mp.AppendToTimeline([{'mediaPoolItem': m, 'startFrame': k['a'], 'endFrame': k['b'], 'trackIndex': k['trek'], 'recordFrame': S0 + k['rec'], 'mediaType': 1}])
        i = cari(t, k['trek'], k['rec'])
        if not i: H.append((n, k['adegan'], 'TIDAK MASUK')); continue
        d = i.GetDuration()
        if k.get('beku'): ok = i.SetSpeed({'Percentage': 0.0})
        elif k.get('laju'): ok = i.SetSpeed({'Percentage': float(k['laju']), 'RippleTimeline': True})
        elif k.get('pelan'): ok = i.SetSpeed({'Percentage': k['pelan']})
        elif d != k['lama']: ok = i.SetSpeed({'Percentage': d / k['lama'] * 100., 'RippleTimeline': True})
        else: ok = True
        i = cari(t, k['trek'], k['rec']); e = i.GetDuration()
        atur(i, k, n, H)
        if e != k['lama'] or not ok: H.append((n, k['adegan'], k['sumber'][:20], 'awal', d, 'jadi', e, 'harus', k['lama'], ok))
    pm.SaveProject(); return H, min(b, len(K)), len(K)
def transisi():
    t = tl_(); H = []
    for k in K:
        if k.get('tr'):
            i = cari(t, k['trek'], k['rec']); x = i.AddTransition({'type': k['tr'][0], 'category': 'fusion', 'position': 'start', 'alignment': k['tr'][2] if len(k['tr']) > 2 else 'center', 'duration': k['tr'][1]}); H.append((k['adegan'], k['tr'][0], x and x.GetDuration()))
            if x and k['tr'][0] == 'Zoom In and Out':
                c = x.GetFusionCompByIndex(1)
                try:
                    g = next(v for v in c.GetToolList(False).values() if v.GetAttrs('TOOLS_RegID') == 'GroupOperator')
                    if k.get('pusat'): g.SetInput('Input1', {1: k['pusat'][0], 2: k['pusat'][1]})
                except Exception as e: H.append(repr(e))
    pm.SaveProject(); return H
GRUP = {'ER': ('Elden Ring', 'SE_Emas'), 'GOW': ('God of War', 'SE_Es'), 'RE': ('Resident Evil', 'SE_Hijau'), 'STOK': ('Stok', 'SE_Stok')}
def warna():
    t = tl_(); G = {g.GetName(): g for g in (project.GetColorGroupsList() or [])}; H = []
    for s, (n, l) in GRUP.items():
        if n not in G: G[n] = project.AddColorGroup(n)
    for k in K:
        s = k.get('grup')
        if not s: continue
        i = cari(t, k['trek'], k['rec'])
        if k.get('bw'): H.append(('bw', k['adegan'], i.GetNodeGraph().SetLUT(1, 'Channel/SE_Hitam_Putih.cube') or i.GetNodeGraph().SetLUT(1, 'Channel\\SE_Hitam_Putih.cube'))); continue
        ok = i.AssignToColorGroup(G[GRUP[s][0]])
        if not ok: H.append(('grup', k['adegan'], ok))
        if k.get('ubah'): H.append(('ubah', i.GetNodeGraph().SetLUT(1, 'Channel\\SE_Bunga_Biru.cube')))
        cdl(i, k)
    pertama = {}
    for k in K:
        s = k.get('grup')
        if s and s not in pertama and not k.get('bw'):
            i = cari(t, k['trek'], k['rec']); g = i.GetColorGroup()
            if g: pertama[s] = 1; q = g.GetPostClipNodeGraph(); H.append((s, q.GetNumNodes(), q.SetLUT(1, 'Channel\\' + GRUP[s][1] + '.cube'), q.GetLUT(1)))
    pm.SaveProject(); return H
def suara(a, b):
    t = tl_(); project.SetCurrentTimeline(t); S0 = t.GetStartFrame(); L = json.load(open(R_ + '1 Bahan\\audio\\rencana_audio.json')); H = []
    for r in L[a:b]:
        m = impor(FS, R_ + '1 Bahan\\audio\\' + r['file']); x = mp.AppendToTimeline([{'mediaPoolItem': m, 'trackIndex': r['trek'], 'recordFrame': S0 + r['rec'], 'mediaType': 2}])
        if not x: H.append((r['nama'], 'GAGAL'))
    pm.SaveProject(); return H, min(b, len(L)), len(L)
def stabil():
    t = tl_(); return [(k['adegan'], cari(t, k['trek'], k['rec']).Stabilize()) for k in K if k.get('stabil')]
def periksa():
    t = tl_(); S0 = t.GetStartFrame(); H = []
    for k in K:
        i = cari(t, k['trek'], k['rec'])
        if not i: H.append((k['adegan'], k['trek'], k['rec'], 'HILANG'))
        elif i.GetDuration() != k['lama']: H.append((k['adegan'], k['trek'], i.GetDuration(), k['lama']))
        elif bool(k.get('comp')) != bool(i.GetFusionCompCount()): H.append((k['adegan'], 'comp', i.GetFusionCompCount()))
    return H, [len(klipv(t, n)) for n in range(1, 8)], [len(t.GetItemListInTrack('audio', n) or []) for n in range(1, 6)], t.GetEndFrame() - S0
