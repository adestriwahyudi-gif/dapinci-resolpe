# claude_lib.py - shared helpers for Claude Build tasks in DaVinci Resolve.
# A task uses it with:  from claude_lib import *
# To extend: add a function here (or a new module in this core folder) and bump VERSION. build.py reloads this
# module on every click, so an update works without restarting Resolve.
import os, re, json, time, traceback

VERSION = "1.0 (2026-12-02)"
FPS = 30
_state = {"resolve": None, "fusion": None, "bmd": None, "root": None, "log": None}


def bind(resolve_obj, root=None, fusion=None, bmd=None):
    """called by build.py before each task: remembers Resolve and the task's work folder (ROOT)"""
    _state.update({"resolve": resolve_obj, "root": root, "fusion": fusion, "bmd": bmd, "log": None})


def R():
    return _state["resolve"]


def root(*parts):
    """a path inside the task's work folder"""
    return os.path.join(_state["root"] or "", *parts)


def task_header(path):
    """read the "# TASK:", "# PROJECT:" and "# ROOT:" lines at the top of a task file"""
    h = {"task": None, "project": None, "root": None}
    with open(path, encoding="utf-8") as f:
        for _ in range(15):
            line = f.readline()
            if not line:
                break
            m = re.match(r"\s*#\s*(TASK|PROJECT|ROOT)\s*:\s*(.+?)\s*$", line, re.I)
            if m:
                h[m.group(1).lower()] = m.group(2)
    return h


# ---------------------------------------------------------------- logging
def setup_log(name):
    """start a fresh log file ROOT\\logs\\<name>.log for this task"""
    p = root("logs", name if name.endswith(".log") else name + ".log")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").close()
    _state["log"] = p
    return p


def log(*a):
    line = " ".join(str(x) for x in a)
    print(line)
    if _state["log"]:
        with open(_state["log"], "a", encoding="utf-8") as f:
            f.write(line + "\n")


def step(name, fn):
    """run fn(), log ok/error with its duration; never raises, returns the result or None"""
    try:
        t0 = time.time()
        r = fn()
        log("[ok]", name, "(%.1fs)" % (time.time() - t0), "->", repr(r)[:200])
        return r
    except Exception:
        log("[ERR]", name, traceback.format_exc())
        return None


def write_json(name, data):
    p = root("logs", name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, default=str)
    return p


def read_json(name, default=None):
    p = root("logs", name)
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def tell(msg, title="Claude Build"):
    """small OK window inside Resolve; falls back to the console if the UI is not available"""
    print("%s: %s" % (title, msg))
    try:
        b = _state["bmd"]
        if b is None:
            import BlackmagicFusion as b
        fu = _state["fusion"] or R().Fusion()
        ui = fu.UIManager
        disp = b.UIDispatcher(ui)
        win = disp.AddWindow({"ID": "ClaudeMsg", "WindowTitle": title, "Geometry": [520, 320, 500, 170]},
                             [ui.VGroup([ui.Label({"Text": msg, "WordWrap": True}),
                                         ui.Button({"ID": "OK", "Text": "OK"})])])

        def close(ev):
            disp.ExitLoop()
        win.On.OK.Clicked = close
        win.On.ClaudeMsg.Close = close
        win.Show()
        disp.RunLoop()
        win.Hide()
        return True
    except Exception:
        log("(window not shown: %s)" % traceback.format_exc().strip().splitlines()[-1])
        return False


# ---------------------------------------------------------------- project, timelines, media
def tc(frame, fps=None):
    fps = fps or FPS
    s, fr = divmod(int(frame), fps)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return "%02d:%02d:%02d:%02d" % (h, m, s, fr)


def pm():
    return R().GetProjectManager()


def project():
    return pm().GetCurrentProject()


def media_pool():
    return project().GetMediaPool()


def save():
    return step("SaveProject", lambda: pm().SaveProject())


def timelines():
    p = project()
    return [p.GetTimelineByIndex(i) for i in range(1, (p.GetTimelineCount() or 0) + 1)]


def find_timeline(name=None, prefix=None):
    """timeline with this exact name, or the LAST one whose name starts with prefix"""
    hit = None
    for t in timelines():
        n = t.GetName()
        if name and n == name:
            return t
        if prefix and n.startswith(prefix):
            hit = t
    return hit


def use_timeline(tl):
    project().SetCurrentTimeline(tl)
    return tl


def item_at(tl, track, start, kind="video"):
    """the clip on <kind> track <track> whose record start is <start>"""
    for it in tl.GetItemListInTrack(kind, track) or []:
        if it.GetStart() == start:
            return it
    return None


def find_clip(name, folder=None):
    folder = folder or media_pool().GetRootFolder()
    for cl in folder.GetClipList() or []:
        if cl.GetName() == name:
            return cl
    return None


def import_media(paths):
    return media_pool().ImportMedia(list(paths)) or []


def swap_comp(item, comp_path, delete_old=True):
    """import a .comp into a Fusion clip and make it the active comp (older comps deleted)"""
    before = list(item.GetFusionCompNameList() or [])
    step("Import " + os.path.basename(comp_path), lambda: item.ImportFusionComp(comp_path))
    names = list(item.GetFusionCompNameList() or [])
    new = [n for n in names if n not in before]
    if new:
        step("Load " + new[-1], lambda: item.LoadFusionCompByName(new[-1]))
        if delete_old:
            for n in before:
                step("Delete comp " + n, lambda n=n: item.DeleteFusionCompByName(n))
    return item.GetFusionCompNameList()


# ---------------------------------------------------------------- render
def clear_render_queue():
    p = project()
    if p.IsRenderingInProgress():
        step("StopRendering", lambda: p.StopRendering())
    return step("DeleteAllRenderJobs", lambda: p.DeleteAllRenderJobs())


def still_job(frame, target_dir, name, width=None, height=None):
    """queue a one-frame JPG of the current timeline at absolute frame <frame>"""
    p = project()
    codecs = p.GetRenderCodecs("jpg") or {}
    p.SetCurrentRenderFormatAndCodec("jpg", list(codecs.values())[0] if codecs else "RGB")
    s = {"SelectAllFrames": False, "MarkIn": frame, "MarkOut": frame, "TargetDir": target_dir, "CustomName": name,
         "ExportVideo": True, "ExportAudio": False}
    if width and height:
        s.update({"FormatWidth": width, "FormatHeight": height})
    p.SetRenderSettings(s)
    return p.AddRenderJob()


def mp4_job(mark_in, mark_out, target_dir, name, width=None, height=None, fps=None, audio=True, kbps=None):
    """queue an H.264 MP4 (NVIDIA encoder when available) of the current timeline"""
    p = project()
    vals = list((p.GetRenderCodecs("mp4") or {}).values())
    codec = next((c for c in ("H264_NVIDIA", "H264") if c in vals), vals[0] if vals else "H264")
    p.SetCurrentRenderFormatAndCodec("mp4", codec)
    s = {"SelectAllFrames": False, "MarkIn": mark_in, "MarkOut": mark_out, "TargetDir": target_dir, "CustomName": name,
         "ExportVideo": True, "ExportAudio": bool(audio)}
    if width and height:
        s.update({"FormatWidth": width, "FormatHeight": height})
    if fps:
        s["FrameRate"] = str(fps)
    p.SetRenderSettings(s)
    if audio:
        p.SetRenderSettings({"AudioCodec": "aac", "AudioSampleRate": 48000})
    if kbps:
        p.SetRenderSettings({"VideoQuality": kbps})
    log("mp4", codec, "range", mark_in, mark_out, "->", os.path.join(target_dir, name))
    return p.AddRenderJob()


def start_render(jobs):
    return step("StartRendering", lambda: project().StartRendering(list(jobs)))
