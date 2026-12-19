# pipe_pixel.py - builds the Google Pixel 11 Pro cinematic Short in DaVinci Resolve (exec'd inside Resolve with run_script_unsafe):
#   exec(open('D:/Video Kerja/Google Pixel 11 Pro/04_Edit/gen/pipe_pixel.py').read())
#   then: r = setup()                      -> project "Google Pixel 11 Pro" (1080x1920, 30 fps), bins, timeline "Pixel_11_Pro"
#         r = video(1, 4) / video(5, 8) / video(9, 12) / video(13, 15)  -> Fusion comps per scene (150-frame parts), < 60 s per call
#         r = finish_video()               -> tails cut, clips named "Adegan NN" (colours alternate), markers
#         r = audio()                      -> 04_Edit/audio/pixel/items_pixel.json clips on A1..A7 (VO, Musik, SFX 1-5)
#         r = grade()                      -> colour groups "Pixel Utama" / "Pixel Tapi" with the LUTs (Color page, adez's rule)
#         r = save()
#   after adez approved the timeline: render_final() -> render_status() once later -> mkfinal.py -> clear_jobs()
#   revision (2026-12-06, living backgrounds, front turns, all colours): backup() -> recomp(1, 4) / (5, 8) / (9, 12) /
#   (13, 15) (new comps into the same clips: names, colours and grade stay) -> verify() -> sfx_replace('pixel_v2') -> save()
# Every function checks the open project first (changes nothing in another project).
import os, json, time, shutil
ROOT = 'D:/Video Kerja/Google Pixel 11 Pro/'
B = ROOT + '04_Edit/'
PNAME = 'Google Pixel 11 Pro'; TLNAME = 'Pixel_11_Pro'; BIN = 'Pixel 11 Pro'
LUTDIR = 'C:/ProgramData/Blackmagic Design/DaVinci Resolve/Support/LUT/Pixel 11 Pro/'
pm = resolve.GetProjectManager()


def proj():
    p = pm.GetCurrentProject()
    if not p or p.GetName() != PNAME: raise RuntimeError('open project is %r, not %r' % (p.GetName() if p else None, PNAME))
    return p


def sub(mp, parent, name):
    s = [x for x in parent.GetSubFolderList() if x.GetName() == name]
    return s[0] if s else mp.AddSubFolder(parent, name)


def findtl(p, name):
    for i in range(1, p.GetTimelineCount() + 1):
        t = p.GetTimelineByIndex(i)
        if t and t.GetName() == name: return t


def tc(f):
    return '%02d:%02d:%02d:%02d' % (f // 108000, f // 1800 % 60, f // 30 % 60, f % 30)


def scenes():
    return json.load(open(B + 'gen/scenes.json'))


def setup():
    """create (or open) the project, set 1080x1920 30 fps before any timeline exists, make the bins and the timeline"""
    cur = pm.GetCurrentProject()
    if cur and cur.GetName() != PNAME:
        if cur.GetName().startswith('Untitled Project') and (cur.GetTimelineCount() or cur.GetMediaPool().GetRootFolder().GetClipList()):
            raise RuntimeError('Untitled Project has unsaved work: ask adez before switching projects')
        if not cur.GetName().startswith('Untitled Project'): pm.SaveProject()
    if not cur or cur.GetName() != PNAME:
        p = pm.LoadProject(PNAME) or pm.CreateProject(PNAME)
    else:
        p = cur
    if not p: raise RuntimeError('could not create/open project')
    out = {'project': p.GetName()}
    if p.GetTimelineCount() == 0:
        for k, v in (('timelineResolutionWidth', '1080'), ('timelineResolutionHeight', '1920'), ('timelineFrameRate', '30'),
                     ('timelinePlaybackFrameRate', '30'), ('timelineOutputResolutionWidth', '1080'), ('timelineOutputResolutionHeight', '1920')):
            out[k] = p.SetSetting(k, v)
    mp = p.GetMediaPool(); root = mp.GetRootFolder()
    vb = sub(mp, root, BIN); sub(mp, vb, 'Audio')
    tl = findtl(p, TLNAME)
    if not tl:
        mp.SetCurrentFolder(vb); tl = mp.CreateEmptyTimeline(TLNAME)
    p.SetCurrentTimeline(tl)
    out.update({'timeline': tl.GetName(), 'start': tl.GetStartFrame(), 'res': (p.GetSetting('timelineResolutionWidth'),
                p.GetSetting('timelineResolutionHeight')), 'fps': p.GetSetting('timelineFrameRate')})
    return out


def video(a, z, tries=4):
    """Fusion compositions of scenes a..z at their frames (ripple insert at the playhead; a stale playhead is retried)"""
    p = proj(); tl = findtl(p, TLNAME); p.SetCurrentTimeline(tl); S = tl.GetStartFrame(); log = []
    for n, N, st in scenes():
        if not a <= n <= z: continue
        for k, suf in enumerate([''] + ['_b', '_c', '_d'][:max(0, (N - 1) // 150)]):
            target = st + 150 * k; it = None
            for t in range(tries):
                tl.SetCurrentTimecode(tc(S + target)); time.sleep(0.25)
                it = tl.InsertFusionCompositionIntoTimeline()
                if it and it.GetStart() - S == target: break
                if it: tl.DeleteClips([it], True)
                it = None; time.sleep(0.5)
            if it is None: log.append((n, k, 'GAGAL')); continue
            it.ImportFusionComp(B + 'comp/adegan_%02d%s.comp' % (n, suf))
            nm = it.GetFusionCompNameList(); it.LoadFusionCompByName(nm[-1])
            if len(nm) > 1: it.DeleteFusionCompByName(nm[0])
            log.append((n, k, t))
    return log


def backup(name='Pixel_11_Pro_v1'):
    """copy of the timeline before a revision (adez's rule: duplicate before risky edits); the original stays current"""
    p = proj(); tl = findtl(p, TLNAME)
    if findtl(p, name): return {'backup': name, 'exists': True, 'timelines': p.GetTimelineCount()}
    p.SetCurrentTimeline(tl)
    d = tl.DuplicateTimeline(name)
    p.SetCurrentTimeline(findtl(p, TLNAME))
    return {'backup': d.GetName() if d else None, 'current': p.GetCurrentTimeline().GetName(), 'timelines': p.GetTimelineCount()}


def recomp(a, z, comp_dir='comp/'):
    """swap the Fusion comps of scenes a..z for the files in 04_Edit/<comp_dir> inside the same clips (names, colours,
    colour groups and cuts stay). Resolve 21.1 ImportFusionComp replaces the active comp's content in place (name kept);
    if a version adds it as an extra comp instead, that one is made active and the old ones are deleted."""
    p = proj(); tl = findtl(p, TLNAME); p.SetCurrentTimeline(tl); S = tl.GetStartFrame(); log = []
    items = {i.GetStart() - S: i for i in tl.GetItemListInTrack('video', 1)}
    for n, N, st in scenes():
        if not a <= n <= z: continue
        for k, suf in enumerate([''] + ['_b', '_c', '_d'][:max(0, (N - 1) // 150)]):
            it = items.get(st + 150 * k)
            if it is None: log.append((n, k, 'no clip')); continue
            before = list(it.GetFusionCompNameList() or [])
            t0 = time.time(); c = it.ImportFusionComp(B + comp_dir + 'adegan_%02d%s.comp' % (n, suf))
            nm = list(it.GetFusionCompNameList() or [])
            new = [x for x in nm if x not in before]
            gone = 0
            if new:
                it.LoadFusionCompByName(new[-1]); gone = sum(1 for x in before if it.DeleteFusionCompByName(x))
            log.append((n, k, bool(c), round(time.time() - t0, 1), len(nm), gone))
    return log


def verify(a=1, z=15, mark='L_Latar_Footage'):
    """read-only: per clip the comp names, tool count and whether the active comp is the revised one (has <mark>)"""
    p = proj(); tl = findtl(p, TLNAME); S = tl.GetStartFrame(); sc = scenes(); out = []
    for it in tl.GetItemListInTrack('video', 1):
        s0 = it.GetStart() - S
        n = [x for x, N, st in sc if st <= s0 < st + N][0]
        if not a <= n <= z: continue
        nc = it.GetFusionCompCount(); comp = it.GetFusionCompByIndex(nc) if nc else None
        tools = comp.GetToolList(False) if comp else {}
        out.append((n, s0, it.GetFusionCompNameList(), len(tools), bool(comp and comp.FindTool(mark))))
    return out


def check_seq(n=1, part=0, tool='L_Latar_Footage'):
    """read-only: does a background sequence Loader in scene n know its frames? (clip attrs of the active comp)"""
    p = proj(); tl = findtl(p, TLNAME); S = tl.GetStartFrame()
    st = {a: c for a, b, c in scenes()}[n] + 150 * part
    it = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S == st][0]
    comp = it.GetFusionCompByIndex(it.GetFusionCompCount()) if it.GetFusionCompCount() else None
    t = comp.FindTool(tool) if comp else None
    if not t: return {'comp': bool(comp), 'tool': None}
    a = t.GetAttrs() or {}
    keep = {k: v for k, v in a.items() if 'Clip' in k or k in ('TOOLS_Name', 'TOOLB_PassThrough')}
    return {'names': it.GetFusionCompNameList(), 'attrs': keep}


def sfx_replace(sub_='pixel_v2', first=3):
    """revision: every SFX clip (A3 and up) swapped for the clips of 04_Edit/audio/<sub_> (bin "Audio v2"); VO and
    music clips stay untouched"""
    p = proj(); tl = findtl(p, TLNAME); p.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    mp = p.GetMediaPool(); f = sub(mp, sub(mp, mp.GetRootFolder(), BIN), 'Audio v2'); mp.SetCurrentFolder(f)
    spec = [i for i in json.load(open(B + 'audio/%s/items_pixel.json' % sub_))['items'] if i['track'] >= first]
    have = {c.GetName(): c for c in f.GetClipList()}
    need = sorted({B + 'audio/%s/' % sub_ + i['file'] for i in spec if i['file'] not in have})
    if need: mp.ImportMedia(need)
    clips = {c.GetName(): c for c in f.GetClipList()}
    ntr = max(i['track'] for i in spec)
    old = [c for t in range(first, tl.GetTrackCount('audio') + 1) for c in (tl.GetItemListInTrack('audio', t) or [])]
    deleted = tl.DeleteClips(old, False) if old else True
    while tl.GetTrackCount('audio') < ntr: tl.AddTrack('audio', 'stereo')
    for t in range(first, ntr + 1): tl.SetTrackName('audio', t, 'SFX %d' % (t - 2))
    info = [{'mediaPoolItem': clips[i['file']], 'startFrame': 0, 'endFrame': i['frames'], 'recordFrame': S + i['frame'],
             'trackIndex': i['track'], 'mediaType': 2} for i in spec if i['file'] in clips]
    r = mp.AppendToTimeline(info) if info else []
    names = {i['file']: i['name'] for i in spec}
    for it in r or []:
        if it.GetName() in names: it.SetName(names[it.GetName()])
    mp.SetCurrentFolder(sub(mp, mp.GetRootFolder(), BIN))
    nt = tl.GetTrackCount('audio')
    return {'removed': len(old), 'deleted': deleted, 'imported': len(need), 'missing': len(spec) - len(info),
            'appended': len(r or []), 'tracks': nt, 'types': [tl.GetTrackSubType('audio', t) for t in range(1, nt + 1)],
            'per_track': [len(tl.GetItemListInTrack('audio', t) or []) for t in range(1, nt + 1)]}


COLORS = ['Orange', 'Teal']


def finish_video():
    """cut everything after the last frame, name clips by scene, alternate colours, scene markers"""
    p = proj(); tl = findtl(p, TLNAME); S = tl.GetStartFrame(); sc = scenes(); end = sc[-1][2] + sc[-1][1]
    tails = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S >= end]
    if tails: tl.DeleteClips(tails, False)
    last = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S < end < i.GetEnd() - S]
    if last:                                   # split the last clip at the end (one more empty comp) and drop the rest
        tl.SetCurrentTimecode(tc(S + end)); tl.InsertFusionCompositionIntoTimeline()
        tails = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S >= end]
        if tails: tl.DeleteClips(tails, False)
    names = []
    for it in tl.GetItemListInTrack('video', 1):
        s0 = it.GetStart() - S
        for i, (n, N, st) in enumerate(sc):
            if st <= s0 < st + N:
                nm = 'Adegan %02d' % n + ('' if s0 == st else ' (lanjutan)')
                it.SetName(nm); it.SetClipColor(COLORS[i % 2]); names.append((s0, nm)); break
    have = sorted((i.GetStart() - S, i.GetEnd() - S) for i in tl.GetItemListInTrack('video', 1))
    starts = {x for x, y in have}
    miss = [(n, k) for n, N, st in sc for k in range(1 + max(0, (N - 1) // 150)) if st + 150 * k not in starts]
    gaps = [(b, c) for (a, b), (c, d) in zip(have, have[1:]) if c != b]
    for n, N, st in sc:
        tl.AddMarker(st, 'Blue', 'Adegan %02d' % n, '', 1)
    tl.AddMarker(end - 1, 'Red', 'Akhir video', 'loop ke Adegan 01', 1)
    return {'clips': len(have), 'missing': miss, 'gaps': gaps, 'end': have[-1][1] if have else 0, 'want_end': end}


TRACKS = {1: 'VO', 2: 'Musik'}


def audio():
    """import 04_Edit/audio/pixel clips and place them at their record frames on their tracks (whole clips, no cutting)"""
    p = proj(); tl = findtl(p, TLNAME); p.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    mp = p.GetMediaPool(); f = sub(mp, sub(mp, mp.GetRootFolder(), BIN), 'Audio'); mp.SetCurrentFolder(f)
    spec = json.load(open(B + 'audio/pixel/items_pixel.json'))['items']
    have = {c.GetName(): c for c in f.GetClipList()}
    need = [B + 'audio/pixel/' + i['file'] for i in spec if i['file'] not in have]
    if need: mp.ImportMedia(need)
    clips = {c.GetName(): c for c in f.GetClipList()}
    ntr = max(i['track'] for i in spec)
    while tl.GetTrackCount('audio') < ntr: tl.AddTrack('audio', 'stereo')
    fixed = 0                                  # all clips are stereo: replace an empty mono/adaptive track by a stereo one
    for t in range(ntr, 0, -1):
        if tl.GetTrackSubType('audio', t) != 'stereo' and not tl.GetItemListInTrack('audio', t):
            if tl.DeleteTrack('audio', t) and tl.AddTrack('audio', 'stereo'): fixed += 1
    for t in range(1, ntr + 1): tl.SetTrackName('audio', t, TRACKS.get(t, 'SFX %d' % (t - 2)))
    already = {(c.GetName(), c.GetStart() - S) for t in range(1, ntr + 1) for c in tl.GetItemListInTrack('audio', t)}
    info = [{'mediaPoolItem': clips[i['file']], 'startFrame': 0, 'endFrame': i['frames'], 'recordFrame': S + i['frame'],
             'trackIndex': i['track'], 'mediaType': 2} for i in spec if (i['file'], i['frame']) not in already]
    r = mp.AppendToTimeline(info) if info else []
    for it in r or []:
        nm = [i['name'] for i in spec if i['file'] == it.GetName()]
        if nm: it.SetName(nm[0])
    mp.SetCurrentFolder(sub(mp, mp.GetRootFolder(), BIN))
    return {'imported': len(need), 'appended': len(r or []), 'wanted': len(info), 'tracks': ntr, 'fixed_tracks': fixed,
            'types': [tl.GetTrackSubType('audio', t) for t in range(1, ntr + 1)]}


GROUPS = (('Pixel Utama', 'PIXEL_Utama_Finish.cube', set(range(1, 8)) | set(range(12, 16))),
          ('Pixel Tapi', 'PIXEL_Tapi_Finish.cube', set(range(8, 12))))


def grade():
    """Color page (adez's rule, no grading in Fusion): two colour groups, pre-clip balance LUT + post-clip finish LUT"""
    p = proj(); tl = findtl(p, TLNAME); S = tl.GetStartFrame(); sc = scenes()
    os.makedirs(LUTDIR, exist_ok=True)
    for fn in ('PIXEL_Balance.cube', 'PIXEL_Utama_Finish.cube', 'PIXEL_Tapi_Finish.cube'):
        shutil.copy(B + 'lut/' + fn, LUTDIR + fn)
    p.RefreshLUTList()
    have = {x.GetName(): x for x in (p.GetColorGroupsList() or [])}
    items = tl.GetItemListInTrack('video', 1); bal = LUTDIR + 'PIXEL_Balance.cube'; out = {'of': len(items)}

    def scene_of(it):
        s0 = it.GetStart() - S
        for n, N, st in sc:
            if st <= s0 < st + N: return n
    for name, fin, nums in GROUPS:
        g = have.get(name) or p.AddColorGroup(name)
        mine = [it for it in items if scene_of(it) in nums]
        n = sum(1 for it in mine if it.AssignToColorGroup(g))
        a = g.GetPreClipNodeGraph(); b = g.GetPostClipNodeGraph()
        na, nb = a.GetNumNodes() if a else 0, b.GetNumNodes() if b else 0
        r = {'clips': n, 'of': len(mine), 'nodes': (na, nb)}
        if na and nb:                          # normal case: group pre-clip = balance, group post-clip = finish
            r['luts'] = (a.SetLUT(1, bal), b.SetLUT(1, LUTDIR + fin)); r['where'] = 'group'
        else:                                  # fallback: both LUTs on each clip's own graph (node 1 only exists by default)
            r['luts'] = sum(1 for it in mine if it.GetNodeGraph() and it.GetNodeGraph().SetLUT(1, LUTDIR + fin))
            r['where'] = 'clip'
        out[name] = r
    return out


def render_final():
    """whole timeline -> 04_Edit/render/Google Pixel 11 Pro_av.mov (H.264 NVIDIA + 24-bit PCM), started in the background.
    Only after adez approved the timeline. Then mkfinal.py (-14 LUFS, TP < -1) and copy to Pre Post/Belum Upload."""
    p = proj(); tl = findtl(p, TLNAME); p.SetCurrentTimeline(tl)
    os.makedirs(B + 'render', exist_ok=True)
    p.DeleteAllRenderJobs()                    # Render All trap: never leave old jobs in the queue
    codecs = p.GetRenderCodecs('mov') or {}
    nv = [c for d, c in codecs.items() if 'NVIDIA' in d.upper() and ('264' in d or '264' in c)]
    fmt = p.SetCurrentRenderFormatAndCodec('mov', nv[0] if nv else 'H264')
    s = {'SelectAllFrames': True, 'TargetDir': B + 'render', 'CustomName': 'Google Pixel 11 Pro_av', 'ExportVideo': True,
         'ExportAudio': True, 'FormatWidth': 1080, 'FormatHeight': 1920, 'FrameRate': 30.0,
         'AudioCodec': 'lpcm', 'AudioBitDepth': 24, 'AudioSampleRate': 48000}
    ok = p.SetRenderSettings(s)
    j = p.AddRenderJob(); st = p.StartRendering(j) if j else False
    return {'codec': nv[0] if nv else 'H264', 'format': fmt, 'settings': ok, 'job': j, 'started': st}


def render_status():
    p = proj(); return {'busy': p.IsRenderingInProgress(),
                        'jobs': [(j['JobId'][:6], p.GetRenderJobStatus(j['JobId'])) for j in (p.GetRenderJobList() or [])]}


def clear_jobs():
    """after the render is delivered: empty the queue so a later Render All cannot overwrite the file"""
    p = proj(); return p.DeleteAllRenderJobs()


def save():
    p = proj(); return pm.SaveProject()
