# exec di Resolve run_script_unsafe: susun proyek + timeline iPhone Air
import json, os
B = 'D:/Video Kerja/Iphone Air/'
PNAME = 'Iphone Air'
pm = resolve.GetProjectManager()
names = pm.GetProjectListInCurrentFolder() or []
cur = pm.GetCurrentProject()
proj = cur if (cur and cur.GetName() == PNAME) else (pm.LoadProject(PNAME) if PNAME in names else pm.CreateProject(PNAME))
assert proj and proj.GetName() == PNAME, 'gagal buka proyek'
proj.SetSettings({'timelinePlaybackFrameRate': '30'})
edl = json.load(open(B + 'gen/edl.json', encoding='utf-8'))
gfx = [g for g in json.load(open(B + 'gen/gfx_spec.json', encoding='utf-8')) if g['type'] != 'credit']
aud = json.load(open(B + 'audio/items.json', encoding='utf-8'))
mp = proj.GetMediaPool(); root = mp.GetRootFolder()
def sub(name):
    for f in root.GetSubFolderList():
        if f.GetName() == name: return f
    return mp.AddSubFolder(root, name)
def imp(folder, paths):
    mp.SetCurrentFolder(folder)
    have = {c.GetClipProperty('File Path').replace('\\', '/').lower(): c for c in folder.GetClipList()}
    need = [p for p in dict.fromkeys(paths) if p.lower() not in have]
    if need: mp.ImportMedia([p.replace('/', '\\') for p in need])
    return {c.GetClipProperty('File Path').replace('\\', '/').lower(): c for c in folder.GetClipList()}
# timeline baru (tidak menghapus yang lama)
base = 'Iphone Air - Edit'; n = 1
existing = {proj.GetTimelineByIndex(i).GetName() for i in range(1, proj.GetTimelineCount() + 1)}
while '%s %02d' % (base, n) in existing: n += 1
mp.SetCurrentFolder(root)
tl = mp.CreateEmptyTimeline('%s %02d' % (base, n)); proj.SetCurrentTimeline(tl)
fpaths = [B + s['file'] for s in edl['shots']]
gpaths = [B + 'aset/grafis/' + g['name'] + '.mov' for g in gfx] + [B + s['credit'] for s in edl['shots']]
apaths = [B + 'audio/' + a['file'] for a in aud]
FT = imp(sub('Footage'), fpaths); GR = imp(sub('Grafis'), gpaths); AU = imp(sub('Audio'), apaths)
for c in GR.values():
    try: c.SetClipProperty('Alpha mode', 'Straight')
    except Exception: pass
S = tl.GetStartFrame(); FPS = 30
while tl.GetTrackCount('video') < 3: tl.AddTrack('video')
ntr = max(a['track'] for a in aud)
while tl.GetTrackCount('audio') < ntr: tl.AddTrack('audio', 'stereo')
tl.SetTrackName('video', 1, 'Footage'); tl.SetTrackName('video', 2, 'Grafis'); tl.SetTrackName('video', 3, 'Kredit')
tl.SetTrackName('audio', 1, 'VO'); tl.SetTrackName('audio', 2, 'BGM')
for t in range(3, ntr + 1): tl.SetTrackName('audio', t, 'SFX %d' % (t - 2))
fr = lambda s: int(round(s * FPS))
infos = []; meta = []
import math
cur_r = fr(edl['shots'][0]['t0'])
for s in edl['shots']:
    c = FT[(B + s['file']).lower()]; sfps = float(c.GetClipProperty('FPS') or 30)
    r0 = cur_r; D = fr(s['t1']) - r0
    sf = int(round(s['in'] * sfps)); n = math.ceil(D * sfps / FPS - 1e-9)
    L = int(math.floor(n * FPS / sfps + 1e-6))
    if s is edl['shots'][-1] and L < D: n += 1; L = int(math.floor(n * FPS / sfps + 1e-6))
    infos.append({'mediaPoolItem': c, 'startFrame': sf, 'endFrame': sf + n, 'recordFrame': S + r0, 'trackIndex': 1, 'mediaType': 1}); meta.append(('v1', s['n']))
    cr = GR[(B + s['credit']).lower()]
    infos.append({'mediaPoolItem': cr, 'startFrame': 0, 'endFrame': L, 'recordFrame': S + r0, 'trackIndex': 3, 'mediaType': 1}); meta.append(('v3', s['n']))
    cur_r = r0 + L
for g in gfx:
    c = GR[(B + 'aset/grafis/' + g['name'] + '.mov').lower()]; D = fr(g['dur'])
    infos.append({'mediaPoolItem': c, 'startFrame': 0, 'endFrame': D, 'recordFrame': S + fr(g['at']), 'trackIndex': 2, 'mediaType': 1}); meta.append(('v2', g['name']))
for a in aud:
    c = AU[(B + 'audio/' + a['file']).lower()]
    dur_s = c.GetClipProperty('Duration')
    infos.append({'mediaPoolItem': c, 'recordFrame': S + fr(a['at']), 'trackIndex': a['track'], 'mediaType': 2}); meta.append(('a', a['file']))
items = mp.AppendToTimeline(infos) or []
# nama klip
v1 = sorted(tl.GetItemListInTrack('video', 1), key=lambda i: i.GetStart())
for k, it in enumerate(v1, 1): it.SetName('Adegan %02d' % k)
for m in edl['markers']:
    tl.AddMarker(fr(m['t']), 'Blue', m['name'], m['name'], 1)
pm.SaveProject()
res = {'project': proj.GetName(), 'timeline': tl.GetName(), 'appended': len(items), 'want': len(infos),
       'v1': len(v1), 'v2': len(tl.GetItemListInTrack('video', 2)), 'v3': len(tl.GetItemListInTrack('video', 3)),
       'audio': [len(tl.GetItemListInTrack('audio', t)) for t in range(1, tl.GetTrackCount('audio') + 1)],
       'end_s': (tl.GetEndFrame() - S) / FPS,
       'res': [proj.GetSetting('timelineResolutionWidth'), proj.GetSetting('timelineResolutionHeight'), proj.GetSetting('timelineFrameRate')]}
