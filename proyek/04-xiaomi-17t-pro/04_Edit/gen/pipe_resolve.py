# exec'd inside Resolve run_script_unsafe: defines render3d(n,N,ver) and assemble(n,video)
import os, time, json
B = 'D:/Video Kerja/Xiaomi 17T Pro/04_Edit/'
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
        it.ImportFusionComp(B + 'comp/adegan_%02d%s.comp' % (n, suf))
        nm = it.GetFusionCompNameList(); it.LoadFusionCompByName(nm[-1])
    items = [(i.GetStart() - S, i.GetDuration()) for i in tl.GetItemListInTrack('video', 1)]
    return items, render(tl, B + 'tes', 'tes_adegan%d_3d_v%d' % (n, ver), (S, S + N - 1))
def live(n, N):
    """review timeline adegan_NN without rendering (adez 2026-12-04): live Fusion comps on V1 + VO/BGM/SFX, red marker at the scene end"""
    spec = json.load(open(B + 'audio/adegan_%02d/items.json' % n)); items = spec['items']
    fname = 'Adegan %02d' % n
    s = [x for x in root.GetSubFolderList() if x.GetName() == fname]
    f = s[0] if s else mp.AddSubFolder(root, fname); mp.SetCurrentFolder(f)
    paths = [B + 'audio/adegan_%02d/' % n + i[0] for i in items]
    have = {c.GetName() for c in f.GetClipList()}
    need = [p for p in paths if os.path.basename(p) not in have]
    if need: mp.ImportMedia(need)
    clips = {c.GetName(): c for c in f.GetClipList()}
    tl = newtl('adegan_%02d' % n); project.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    for k, suf in enumerate([''] + ['_b', '_c'][:max(0, (N - 1) // 150)]):
        tl.SetCurrentTimecode(tc(S + 150 * k))
        it = tl.InsertFusionCompositionIntoTimeline()
        it.ImportFusionComp(B + 'comp/adegan_%02d%s.comp' % (n, suf))
        nm = it.GetFusionCompNameList(); it.LoadFusionCompByName(nm[-1])
    ntr = max(i[2] for i in items)
    while tl.GetTrackCount('audio') < ntr: tl.AddTrack('audio', 'stereo')
    tl.SetTrackName('audio', 1, 'VO'); tl.SetTrackName('audio', 2, 'BGM')
    info = [{'mediaPoolItem': clips[fn], 'startFrame': 0, 'endFrame': min(fr, N - at), 'recordFrame': S + at, 'trackIndex': tr, 'mediaType': 2}
            for fn, at, tr, fr in items]
    r = mp.AppendToTimeline(info)
    tl.AddMarker(N, 'Red', 'akhir adegan %d' % n, 'sesudah ini layar hitam (sisa klip Fusion)', 1)
    tl.SetCurrentTimecode(tc(S))
    resolve.GetProjectManager().SaveProject()
    return {'video': [(i.GetStart() - S, i.GetDuration()) for i in tl.GetItemListInTrack('video', 1)],
            'audio': sum(len(tl.GetItemListInTrack('audio', t)) for t in range(1, tl.GetTrackCount('audio') + 1)), 'want_audio': len(info), 'appended': len(r or [])}
def sequence(name, scenes):
    """one review timeline with scenes back to back, no render. scenes = [(n, N, start_frame)]; live comps + audio + markers"""
    tl = newtl(name); project.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    for n, N, st in scenes:
        for k, suf in enumerate([''] + ['_b', '_c'][:max(0, (N - 1) // 150)]):
            tl.SetCurrentTimecode(tc(S + st + 150 * k))
            it = tl.InsertFusionCompositionIntoTimeline()
            it.ImportFusionComp(B + 'comp/adegan_%02d%s.comp' % (n, suf))
            nm = it.GetFusionCompNameList(); it.LoadFusionCompByName(nm[-1])
    end = scenes[-1][2] + scenes[-1][1]
    tails = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S >= end]
    if tails: tl.DeleteClips(tails, False)
    info = []; ntr = 2
    for n, N, st in scenes:
        f = afolder(n)
        clips = {c.GetName(): c for c in f.GetClipList()}
        for fn, at, tr, fr in json.load(open(B + AUD + 'adegan_%02d/items.json' % n))['items']:
            info.append({'mediaPoolItem': clips[fn], 'startFrame': 0, 'endFrame': min(fr, N - at), 'recordFrame': S + st + at, 'trackIndex': tr, 'mediaType': 2})
            ntr = max(ntr, tr)
        tl.AddMarker(st, 'Blue', 'adegan %d' % n, '', 1)
    while tl.GetTrackCount('audio') < ntr: tl.AddTrack('audio', 'stereo')
    tl.SetTrackName('audio', 1, 'VO'); tl.SetTrackName('audio', 2, 'BGM')
    r = mp.AppendToTimeline(info)
    tl.AddMarker(end, 'Red', 'akhir adegan %d' % scenes[-1][0], '', 1)
    tl.SetCurrentTimecode(tc(S))
    resolve.GetProjectManager().SaveProject()
    return {'video': [(i.GetStart() - S, i.GetDuration(), i.GetName()) for i in tl.GetItemListInTrack('video', 1)],
            'audio_appended': len(r or []), 'audio_want': len(info), 'tails_deleted': len(tails)}
def assemble(n, video):
    spec = json.load(open(B + 'audio/adegan_%02d/items.json' % n)); N = spec['N']; items = spec['items']
    fname = 'Adegan %02d' % n
    s = [x for x in root.GetSubFolderList() if x.GetName() == fname]
    f = s[0] if s else mp.AddSubFolder(root, fname); mp.SetCurrentFolder(f)
    paths = [B + 'comp/' + video] + [B + 'audio/adegan_%02d/' % n + i[0] for i in items]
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
COLORS = ['Orange', 'Teal']
def name_clips(tl, scenes):
    """adez 2026-12-04: V1 clips named by scene order ("Adegan 04", "Adegan 04 (lanjutan)"), colours alternate per scene"""
    S = tl.GetStartFrame(); out = []
    for it in tl.GetItemListInTrack('video', 1):
        st = it.GetStart() - S
        for i, (n, N, s0) in enumerate(scenes):
            if s0 <= st < s0 + N:
                nm = 'Adegan %02d' % n + ('' if st == s0 else ' (lanjutan)')
                it.SetName(nm); it.SetClipColor(COLORS[i % 2]); out.append((st, nm)); break
    return out
def comp_into(tl, n, N, st):
    S = tl.GetStartFrame()
    for k, suf in enumerate([''] + ['_b', '_c'][:max(0, (N - 1) // 150)]):
        tl.SetCurrentTimecode(tc(S + st + 150 * k))
        it = tl.InsertFusionCompositionIntoTimeline()
        it.ImportFusionComp(B + 'comp/adegan_%02d%s.comp' % (n, suf))
        nm = it.GetFusionCompNameList(); it.LoadFusionCompByName(nm[-1])
def stills(n, N, frames, tag, tlname='cek'):
    """cheap self-check: scene comp alone on its own timeline, one 1-frame mp4 job per frame into tes/cek/, started
    without waiting (poll with jobs_left())"""
    mp.SetCurrentFolder(root)
    tl = newtl(tlname); project.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    comp_into(tl, n, N, 0)
    os.makedirs(B + 'cek', exist_ok=True)
    project.DeleteAllRenderJobs(); project.SetCurrentRenderFormatAndCodec('mp4', 'H264_NVIDIA'); jobs = []
    for f in frames:
        project.SetRenderSettings({'TargetDir': B + 'cek', 'CustomName': '%s_f%03d' % (tag, f), 'ExportVideo': True, 'ExportAudio': False,
                                   'SelectAllFrames': False, 'MarkIn': S + f, 'MarkOut': S + f})
        jobs.append(project.AddRenderJob())
    project.StartRendering(jobs)
    return jobs
def jobs_left():
    return project.IsRenderingInProgress(), [(j['JobId'][:6], project.GetRenderJobStatus(j['JobId']).get('JobStatus')) for j in project.GetRenderJobList()]
def video_track(tl, scenes):
    """scenes [(n, N, start)] back to back on V1 (ripple inserts), tails removed, clips named"""
    S = tl.GetStartFrame()
    for n, N, st in scenes: comp_into(tl, n, N, st)
    end = scenes[-1][2] + scenes[-1][1]
    tails = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S >= end]
    if tails: tl.DeleteClips(tails, False)
    return name_clips(tl, scenes)
def cek_multi(scenes, frames, tag='cek'):
    """frames: [(n, local_frame)] -> 1-frame mp4 jobs tes/cek/<tag>_<n>_<f>.mp4 from timeline 'cek' (no waiting)"""
    mp.SetCurrentFolder(root)
    tl = newtl('cek'); project.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    names = video_track(tl, scenes); start = {n: st for n, N, st in scenes}
    os.makedirs(B + 'cek', exist_ok=True)
    project.DeleteAllRenderJobs(); project.SetCurrentRenderFormatAndCodec('mp4', 'H264_NVIDIA'); jobs = []
    for n, f in frames:
        g = S + start[n] + f
        project.SetRenderSettings({'TargetDir': B + 'cek', 'CustomName': '%s_%02d_f%03d' % (tag, n, f), 'ExportVideo': True, 'ExportAudio': False,
                                   'SelectAllFrames': False, 'MarkIn': g, 'MarkOut': g})
        jobs.append(project.AddRenderJob())
    project.StartRendering(jobs)
    return names, len(jobs)
AUD = 'audio/'          # pause revision: AUD = 'audio/jeda/', APOOL = 'Audio (jeda)'
APOOL = 'Audio'
def afolder(n, make=False):
    """Xiaomi 17T Pro: media pool Audio/Adegan NN (keeps the pool root tidy)"""
    au = [x for x in root.GetSubFolderList() if x.GetName() == APOOL]
    au = au[0] if au else (mp.AddSubFolder(root, APOOL) if make else None)
    if au is None: return None
    fname = 'Adegan %02d' % n
    s = [x for x in au.GetSubFolderList() if x.GetName() == fname]
    return s[0] if s else (mp.AddSubFolder(au, fname) if make else None)
def import_audio(ns):
    """media pool folder Audio/Adegan NN with that scene's audio items (skips files already there)"""
    out = {}
    for n in ns:
        items = json.load(open(B + AUD + 'adegan_%02d/items.json' % n))['items']
        f = afolder(n, True); mp.SetCurrentFolder(f)
        have = {c.GetName() for c in f.GetClipList()}
        need = [B + AUD + 'adegan_%02d/' % n + i[0] for i in items if i[0] not in have]
        if need: mp.ImportMedia(need)
        out[n] = len(f.GetClipList())
    mp.SetCurrentFolder(root)
    return out
def review_video(name, scenes):
    mp.SetCurrentFolder(root)
    tl = newtl(name); project.SetCurrentTimeline(tl)
    names = video_track(tl, scenes)
    resolve.GetProjectManager().SaveProject()
    return names
def review_audio(name, scenes):
    tl = findtl(name); project.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    info = []; ntr = 2
    for n, N, st in scenes:
        f = afolder(n)
        clips = {c.GetName(): c for c in f.GetClipList()}
        for fn, at, tr, fr in json.load(open(B + AUD + 'adegan_%02d/items.json' % n))['items']:
            info.append({'mediaPoolItem': clips[fn], 'startFrame': 0, 'endFrame': min(fr, N - at), 'recordFrame': S + st + at, 'trackIndex': tr, 'mediaType': 2})
            ntr = max(ntr, tr)
        tl.AddMarker(st, 'Blue', 'adegan %d' % n, '', 1)
    while tl.GetTrackCount('audio') < ntr: tl.AddTrack('audio', 'stereo')
    tl.SetTrackName('audio', 1, 'VO'); tl.SetTrackName('audio', 2, 'BGM')
    for t in range(3, ntr + 1): tl.SetTrackName('audio', t, 'SFX %d' % (t - 2))
    r = mp.AppendToTimeline(info)
    end = scenes[-1][2] + scenes[-1][1]
    tl.AddMarker(end, 'Red', 'akhir video', '', 1)
    tl.SetCurrentTimecode(tc(S))
    resolve.GetProjectManager().SaveProject()
    return {'audio_appended': len(r or []), 'audio_want': len(info), 'tracks': ntr}
def dump_mediain(item, tool='L_kota', part=0):
    """write the MediaIn that Resolve made from a top-level Loader to tes/mediain_<name>_<part>.setting (Lua via
    comp.Execute, which runs deferred: wait ~1 s before reading). common.Scene.save then puts that MediaIn inside its group."""
    comp = item.GetFusionCompByIndex(1)
    comp.Execute('local t = comp:FindTool("%s"); local s = comp:CopySettings(t); local f = io.open("%scomp/mediain_%s_%d.setting", "w"); f:write(bmd.writestring(s)); f:close()'
                 % (tool, B, tool[2:] if tool.startswith('L_') else tool, part))
