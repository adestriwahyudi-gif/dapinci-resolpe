# pipe_xperia.py - puts the Xperia 1 VIII shot into DaVinci Resolve (exec'd inside Resolve with run_script_unsafe):
#   exec(open(r'D:/Video Kerja/Cinema Shots/Xperia 1 VIII/gen/pipe_xperia.py', encoding='utf-8').read())
#   r = setup()        -> project "Cinema Shots" (opened/created only if nothing else of adez's is open), timeline
#                         "CS Xperia 1 VIII" with one 240-frame clip "Adegan 01" carrying the comp
#   r = recomp()       -> swap in a rebuilt comp (same clip; name, grade stay)
#   r = stills([0, 40, 130, 220, 239], 'v1_')  -> PNGs in ...\Xperia 1 VIII\stills via the render queue
#   r = grade()        -> LUT on the clip's node 1 (Color page, adez's rule)
#   r = save()
import os, time
ROOT = r'D:\Video Kerja\Cinema Shots'
SHOT = ROOT + r'\Xperia 1 VIII'
PNAME = 'Cinema Shots'; TLNAME = 'CS Xperia 1 VIII'; CLIP = 'Adegan 01'
COMP = SHOT + r'\comp\xperia_1_viii.comp'
exec(open(ROOT + r'\_lib\cs_fusion.py', encoding='utf-8').read())
pm = resolve.GetProjectManager()


def proj():
    p = pm.GetCurrentProject()
    if not p or p.GetName() != PNAME: raise RuntimeError('open project is %r, not %r' % (p.GetName() if p else None, PNAME))
    return p


def findtl(p, name):
    for i in range(1, p.GetTimelineCount() + 1):
        t = p.GetTimelineByIndex(i)
        if t and t.GetName() == name: return t


def open_project():
    cur = pm.GetCurrentProject()
    if cur and cur.GetName() == PNAME: return cur
    if cur and not cur.GetName().startswith('Untitled Project'):
        raise RuntimeError('adez has project %r open: ask before switching' % cur.GetName())
    if cur and (cur.GetTimelineCount() or cur.GetMediaPool().GetRootFolder().GetClipList()):
        raise RuntimeError('Untitled Project has work in it: ask before switching')
    p = pm.LoadProject(PNAME) or pm.CreateProject(PNAME)
    if not p: raise RuntimeError('could not open/create %s' % PNAME)
    return p


def _swap(item):
    before = list(item.GetFusionCompNameList() or [])
    ok = item.ImportFusionComp(COMP)
    nm = list(item.GetFusionCompNameList() or [])
    new = [x for x in nm if x not in before]
    gone = 0
    if new:
        item.LoadFusionCompByName(new[-1]); gone = sum(1 for x in before if item.DeleteFusionCompByName(x))
    return {'import': bool(ok), 'comps': list(item.GetFusionCompNameList() or []), 'deleted': gone}


def setup():
    p = open_project()
    out = {'project': p.GetName()}
    tl = findtl(p, TLNAME)
    if tl:
        out['exists'] = True
    else:
        s = create_shot(p, TLNAME, 8.0, ROOT, 1080, 1920, 30)
        tl = s['timeline']; out['warnings'] = s['warnings']; out['frames'] = s['frames']
    p.SetCurrentTimeline(tl)
    item = tl.GetItemListInTrack('video', 1)[0]
    item.SetName(CLIP)
    out.update(_swap(item))
    out.update({'clip': item.GetName(), 'dur': item.GetDuration(),
                'res': (tl.GetSetting('timelineResolutionWidth'), tl.GetSetting('timelineResolutionHeight')),
                'fps': tl.GetSetting('timelineFrameRate')})
    pm.SaveProject()
    return out


def recomp():
    p = proj(); tl = findtl(p, TLNAME); p.SetCurrentTimeline(tl)
    item = tl.GetItemListInTrack('video', 1)[0]
    out = _swap(item); pm.SaveProject(); return out


def verify():
    p = proj(); tl = findtl(p, TLNAME); item = tl.GetItemListInTrack('video', 1)[0]
    comp = item.GetFusionCompByIndex(item.GetFusionCompCount())
    tools = comp.GetToolList(False) or {}
    r3 = [t for t in tools.values() if t.ID == 'Renderer3D']
    return {'tools': len(tools), 'renderers': [(t.Name, t.GetInput('RendererType')) for t in r3],
            'range': (comp.GetAttrs('COMPN_RenderStart'), comp.GetAttrs('COMPN_RenderEnd')),
            'loaders_missing': [t.Name for t in tools.values() if t.ID == 'Loader' and not t.GetAttrs('TOOLB_PassThrough')
                                and not (t.GetAttrs('TOOLST_Clip_Name') or [None])[0]]}


def stills(frames, prefix):
    p = proj(); tl = findtl(p, TLNAME)
    return render_stills(resolve, p, tl, frames, SHOT + r'\stills', prefix)


def grade(lut=r'C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT\MCP\xperia_garnet.cube'):
    p = proj(); tl = findtl(p, TLNAME); item = tl.GetItemListInTrack('video', 1)[0]
    p.RefreshLUTList()
    return apply_lut(item, lut)


def save():
    proj(); return pm.SaveProject()
