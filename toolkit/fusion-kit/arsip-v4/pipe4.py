# pipe4.py - exec'd inside Resolve (run_script_unsafe) for the 4-video project "4 Video HP Desember 2026".
#   exec(open('D:/Video Kerja/<video>/04_Edit/gen/pipe4.py').read()); setv('<video>')
# Media pool: one bin per video (<video>/Audio/Adegan NN, <video>/Footage), each video's timeline lives in its bin.
# Fusion clips are 150 frames: comps are inserted back to back (ripple insert at the playhead), tails deleted.
import os, time, json
ROOT = 'D:/Video Kerja/'
project = resolve.GetProjectManager().GetCurrentProject()
mp = project.GetMediaPool(); root = mp.GetRootFolder()
V = None; B = None
TLNAME = {'Minimal Phone': '01_Minimal_Phone', 'Nothing Phone 4a Pro': '02_Nothing_Phone_4a_Pro',
          'Samsung Galaxy Z TriFold': '03_Galaxy_Z_TriFold', 'Vivo X300 Pro': '04_vivo_X300_Pro'}
BIN = {'Minimal Phone': '01 Minimal Phone', 'Nothing Phone 4a Pro': '02 Nothing Phone (4a) Pro',
       'Samsung Galaxy Z TriFold': '03 Galaxy Z TriFold', 'Vivo X300 Pro': '04 vivo X300 Pro'}


def setv(v):
    global V, B
    V = v; B = ROOT + v + '/04_Edit/'


def sub(parent, name, make=True):
    s = [x for x in parent.GetSubFolderList() if x.GetName() == name]
    return s[0] if s else (mp.AddSubFolder(parent, name) if make else None)


def vbin(make=True):
    return sub(root, BIN[V], make)


def findtl(name):
    for i in range(1, project.GetTimelineCount() + 1):
        t = project.GetTimelineByIndex(i)
        if t and t.GetName() == name: return t


def newtl(name):
    t = findtl(name)
    if t: mp.DeleteTimelines([t])
    mp.SetCurrentFolder(vbin())
    return mp.CreateEmptyTimeline(name)


def tc(f):
    return '%02d:%02d:%02d:%02d' % (f // 108000, f // 1800 % 60, f // 30 % 60, f % 30)


def scenes():
    return json.load(open(B + 'gen/scenes.json'))


def comp_into(tl, n, N, st):
    S = tl.GetStartFrame()
    for k, suf in enumerate([''] + ['_b', '_c', '_d'][:max(0, (N - 1) // 150)]):
        tl.SetCurrentTimecode(tc(S + st + 150 * k))
        it = tl.InsertFusionCompositionIntoTimeline()
        it.ImportFusionComp(B + 'comp/adegan_%02d%s.comp' % (n, suf))
        nm = it.GetFusionCompNameList(); it.LoadFusionCompByName(nm[-1])
        if len(nm) > 1: it.DeleteFusionCompByName(nm[0])


def comp_into_safe(tl, n, N, st, tries=4):
    """comp_into with a check: the inserted clip must start at the scene frame (a stale playhead once dropped a whole
    scene in Video 2), otherwise ripple-delete it and insert again"""
    S = tl.GetStartFrame(); log = []
    for k, suf in enumerate([''] + ['_b', '_c', '_d'][:max(0, (N - 1) // 150)]):
        target = st + 150 * k; it = None
        for a in range(tries):
            tl.SetCurrentTimecode(tc(S + target)); time.sleep(0.25)
            it = tl.InsertFusionCompositionIntoTimeline()
            if it and it.GetStart() - S == target: break
            if it: tl.DeleteClips([it], True)
            it = None; time.sleep(0.5)
        if it is None: log.append((n, k, 'GAGAL')); continue
        it.ImportFusionComp(B + 'comp/adegan_%02d%s.comp' % (n, suf))
        nm = it.GetFusionCompNameList(); it.LoadFusionCompByName(nm[-1])
        if len(nm) > 1: it.DeleteFusionCompByName(nm[0])
        log.append((n, k, a))
    return log


def check_track(tl, sc):
    """every scene part present at its frame, no gaps"""
    S = tl.GetStartFrame()
    have = sorted((i.GetStart() - S, i.GetEnd() - S) for i in tl.GetItemListInTrack('video', 1))
    starts = {a for a, b in have}
    miss = [(n, k) for n, N, st in sc for k in range(1 + max(0, (N - 1) // 150)) if st + 150 * k not in starts]
    gaps = [(b, c) for (a, b), (c, d) in zip(have, have[1:]) if c != b]
    return {'clips': len(have), 'missing': miss, 'gaps': gaps, 'end': have[-1][1] if have else 0}


COLORS = ['Orange', 'Teal']


def name_clips(tl, sc):
    """clips named by scene ("Adegan 04", "Adegan 04 (lanjutan)"), colours alternate per scene (adez 2026-12-04)"""
    S = tl.GetStartFrame(); out = []
    for it in tl.GetItemListInTrack('video', 1):
        st = it.GetStart() - S
        for i, (n, N, s0) in enumerate(sc):
            if s0 <= st < s0 + N:
                nm = 'Adegan %02d' % n + ('' if st == s0 else ' (lanjutan)')
                it.SetName(nm); it.SetClipColor(COLORS[i % 2]); out.append((st, nm)); break
    return out


def video_track(tl, sc):
    S = tl.GetStartFrame()
    for n, N, st in sc: comp_into(tl, n, N, st)
    end = sc[-1][2] + sc[-1][1]
    tails = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S >= end]
    if tails: tl.DeleteClips(tails, False)
    return name_clips(tl, sc)


def trim_last(tl, end):
    """cut the last Fusion clip at `end`: insert one more empty composition there (splits it) and delete >= end"""
    S = tl.GetStartFrame()
    last = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S < end <= i.GetEnd() - S - 0]
    if last and last[-1].GetEnd() - S > end:
        tl.SetCurrentTimecode(tc(S + end)); tl.InsertFusionCompositionIntoTimeline()
        tails = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S >= end]
        if tails: tl.DeleteClips(tails, False)
    return [(i.GetStart() - S, i.GetEnd() - S) for i in tl.GetItemListInTrack('video', 1)][-2:]


def afolder(n, make=False):
    au = sub(vbin(make), 'Audio', make) if vbin(make) else None
    if au is None: return None
    return sub(au, 'Adegan %02d' % n, make)


def import_audio(ns):
    out = {}
    for n in ns:
        items = json.load(open(B + 'audio/adegan_%02d/items.json' % n))['items']
        f = afolder(n, True); mp.SetCurrentFolder(f)
        have = {c.GetName() for c in f.GetClipList()}
        need = [B + 'audio/adegan_%02d/' % n + i[0] for i in items if i[0] not in have]
        if need: mp.ImportMedia(need)
        out[n] = len(f.GetClipList())
    mp.SetCurrentFolder(vbin())
    return out


def review_audio(tl, sc):
    project.SetCurrentTimeline(tl); S = tl.GetStartFrame()
    info = []; ntr = 2
    for n, N, st in sc:
        f = afolder(n)
        clips = {c.GetName(): c for c in f.GetClipList()}
        for fn, at, tr, fr in json.load(open(B + 'audio/adegan_%02d/items.json' % n))['items']:
            info.append({'mediaPoolItem': clips[fn], 'startFrame': 0, 'endFrame': min(fr, N - at), 'recordFrame': S + st + at, 'trackIndex': tr, 'mediaType': 2})
            ntr = max(ntr, tr)
    while tl.GetTrackCount('audio') < ntr: tl.AddTrack('audio', 'stereo')
    tl.SetTrackName('audio', 1, 'VO'); tl.SetTrackName('audio', 2, 'BGM')
    for t in range(3, ntr + 1): tl.SetTrackName('audio', t, 'SFX %d' % (t - 2))
    r = mp.AppendToTimeline(info)
    return {'audio_appended': len(r or []), 'audio_want': len(info), 'tracks': ntr}


def markers(tl, sc, labels=None):
    for n, N, st in sc:
        tl.AddMarker(st, 'Blue', 'adegan %d' % n, (labels or {}).get(n, ''), 1)
    end = sc[-1][2] + sc[-1][1]
    tl.AddMarker(end - 1, 'Red', 'akhir video', '', 1)


def still(tl, frame, path, wait=4.0):
    """graded single frame (Color page grade included) without rendering: seek, wait, export"""
    project.SetCurrentTimeline(tl)
    tl.SetCurrentTimecode(tc(tl.GetStartFrame() + frame)); time.sleep(wait)
    return project.ExportCurrentFrameAsStill(path)


def dump_mediain(item, tool, part=0):
    """write the MediaIn Resolve made from a top-level Loader to comp/mediain_<name>_<part>.setting (deferred Lua)"""
    comp = item.GetFusionCompByIndex(1)
    comp.Execute('local t = comp:FindTool("%s"); local s = comp:CopySettings(t); local f = io.open("%scomp/mediain_%s_%d.setting", "w"); f:write(bmd.writestring(s)); f:close()'
                 % (tool, B, tool[2:] if tool.startswith('L_') else tool, part))


def replace_comps(tl, ns):
    """re-import the comps of scenes ns into the clips already on the timeline (after editing a scene script)"""
    S = tl.GetStartFrame(); out = []
    for n, N, st in scenes():
        if n not in ns: continue
        for k, suf in enumerate([''] + ['_b', '_c', '_d'][:max(0, (N - 1) // 150)]):
            its = [i for i in tl.GetItemListInTrack('video', 1) if i.GetStart() - S == st + 150 * k]
            if not its: out.append((n, k, 'missing')); continue
            it = its[0]; old = list(it.GetFusionCompNameList())
            it.ImportFusionComp(B + 'comp/adegan_%02d%s.comp' % (n, suf))
            nm = list(it.GetFusionCompNameList()); new = [x for x in nm if x not in old]
            it.LoadFusionCompByName(new[-1] if new else nm[-1])
            for o in old: it.DeleteFusionCompByName(o)
            out.append((n, k, list(it.GetFusionCompNameList())))
    return out


LUTDIR = 'C:/ProgramData/Blackmagic Design/DaVinci Resolve/Support/LUT/4 Video HP Desember 2026/'


def grade(tl, gname, pre, post):
    """Color page grade (adez's rule): one colour group per video, pre-clip LUT + post-clip LUT (mklut4.py), all V1 clips"""
    project.RefreshLUTList()
    g = [x for x in project.GetColorGroupsList() if x.GetName() == gname]
    g = g[0] if g else project.AddColorGroup(gname)
    n = 0
    for it in tl.GetItemListInTrack('video', 1):
        if it.AssignToColorGroup(g): n += 1
    a = g.GetPreClipNodeGraph(); b = g.GetPostClipNodeGraph()
    r = (a.GetNumNodes(), b.GetNumNodes(), a.SetLUT(1, LUTDIR + pre), b.SetLUT(1, LUTDIR + post))
    return {'group': g.GetName(), 'clips': n, 'pre_post': r}
