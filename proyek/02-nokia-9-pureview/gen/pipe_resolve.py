# exec'd inside Resolve run_script_unsafe: defines render3d(n,N,ver) and assemble(n,video)
import os, time, json
B = 'D:/Video Kerja/Nokia 9 Pure View/'
project = resolve.GetProjectManager().GetCurrentProject()
mp = project.GetMediaPool(); root = mp.GetRootFolder()
def findtl(name):
    for i in range(1, project.GetTimelineCount() + 1):
        t = project.GetTimelineByIndex(i)
        if t and t.GetName() == name: return t
def newtl(name):
    t = findtl(name)
    if t: mp.DeleteTimelines([t])
    return mp.CreateEmptyTimeline(name)
def tc(f):
    return '%02d:%02d:%02d:%02d' % (f // 108000, f // 1800 % 60, f // 30 % 60, f % 30)
def render(tl, target, name, mark=None, audio=False):
    project.SetCurrentTimeline(tl)
    project.DeleteAllRenderJobs(); project.SetCurrentRenderFormatAndCodec('mp4', 'H264_NVIDIA')
    s = {'TargetDir': target, 'CustomName': name, 'ExportVideo': True, 'ExportAudio': audio}
    if mark: s.update({'SelectAllFrames': False, 'MarkIn': mark[0], 'MarkOut': mark[1]})
    else: s['SelectAllFrames'] = True
    if audio: s.update({'AudioCodec': 'aac', 'AudioBitDepth': 16, 'AudioSampleRate': 48000})
    project.SetRenderSettings(s); j = project.AddRenderJob(); project.StartRendering(j); t0 = time.time()
    while project.IsRenderingInProgress() and time.time() - t0 < 56: time.sleep(0.5)
    return project.GetRenderJobStatus(j)
def render3d(n, N, ver):
    mp.SetCurrentFolder(root)
    tl = newtl('tes_adegan%d' % n); project.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    parts = [''] + ['_b', '_c'][:max(0, (N - 1) // 150)]
    for k, suf in enumerate(parts):
        if k: tl.SetCurrentTimecode(tc(S + 150 * k))
        it = tl.InsertFusionCompositionIntoTimeline()
        it.ImportFusionComp(B + 'tes/tes_adegan%d%s.comp' % (n, suf))
        nm = it.GetFusionCompNameList(); it.LoadFusionCompByName(nm[-1])
    items = [(i.GetStart() - S, i.GetDuration()) for i in tl.GetItemListInTrack('video', 1)]
    return items, render(tl, B + 'tes', 'tes_adegan%d_3d_v%d' % (n, ver), (S, S + N - 1))
def assemble(n, video):
    spec = json.load(open(B + 'audio/adegan_%02d/items.json' % n)); N = spec['N']; items = spec['items']
    fname = 'Adegan %02d' % n
    s = [x for x in root.GetSubFolderList() if x.GetName() == fname]
    f = s[0] if s else mp.AddSubFolder(root, fname); mp.SetCurrentFolder(f)
    paths = [B + 'tes/' + video] + [B + 'audio/adegan_%02d/' % n + i[0] for i in items]
    have = {c.GetName() for c in f.GetClipList()}
    need = list(dict.fromkeys(p for p in paths if os.path.basename(p) not in have))
    if need: mp.ImportMedia(need)
    clips = {c.GetName(): c for c in f.GetClipList()}
    tl = newtl('adegan_%02d' % n); project.SetCurrentTimeline(tl)
    ntr = max(i[2] for i in items)
    while tl.GetTrackCount('audio') < ntr: tl.AddTrack('audio', 'stereo')
    tl.SetTrackName('audio', 1, 'VO'); tl.SetTrackName('audio', 2, 'BGM')
    S = tl.GetStartFrame()
    info = [{'mediaPoolItem': clips[video], 'startFrame': 0, 'endFrame': N, 'recordFrame': S, 'trackIndex': 1, 'mediaType': 1}]
    for fn, at, tr, fr in items:
        info.append({'mediaPoolItem': clips[fn], 'startFrame': 0, 'endFrame': min(fr, N - at), 'recordFrame': S + at, 'trackIndex': tr, 'mediaType': 2})
    r = mp.AppendToTimeline(info)
    placed = sum(len(tl.GetItemListInTrack('audio', t)) for t in range(1, tl.GetTrackCount('audio') + 1))
    st = render(tl, B + 'preview_adegan', 'adegan%02d' % n, None, True)
    resolve.GetProjectManager().SaveProject()
    return {'appended': len(r or []), 'want': len(info), 'audio_placed': placed, 'status': st}
