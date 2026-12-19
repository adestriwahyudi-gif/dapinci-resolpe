# F STALL BISECTION: timeline "kopi_ftest_<ts>" with one clip per test comp (comps/ft*.comp), one still each, in order
# ft01 .. ft10 (cheap textures first, 3D scene last). The first missing previews/ft_*.jpg = the part that stalls.
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
LOGP = os.path.join(ROOT, "logs", "ftest.log")
PREV = os.path.join(ROOT, "previews")
COMPS = os.path.join(ROOT, "comps")
open(LOGP, "w", encoding="utf-8").close()
FPS = 30
TESTS = [("ft01_overlays", 30, 10), ("ft02_curtain", 30, 10), ("ft03_valance", 30, 10), ("ft04_sign", 30, 10),
         ("ft05_anchor", 30, 10), ("ft06_brain", 30, 10), ("ft07_tubes", 30, 10), ("ft08_spot", 30, 10),
         ("ft09_set", 438, 175), ("ft10_cones", 438, 175), ("ft11_anchor", 438, 175), ("ft12_brain", 438, 175),
         ("ft13_chain", 438, 175), ("ft14_tubes", 438, 175), ("ft15_post", 438, 175)]


def log(*a):
    with open(LOGP, "a", encoding="utf-8") as f:
        f.write(" ".join(str(x) for x in a) + "\n")


def step(name, fn):
    try:
        t0 = time.time()
        r = fn()
        log("[ok]", name, "(%.1fs)" % (time.time() - t0), "->", repr(r)[:160])
        return r
    except Exception:
        log("[ERR]", name, traceback.format_exc())
        return None


def tc(f):
    s, fr = divmod(int(f), FPS)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return "%02d:%02d:%02d:%02d" % (h, m, s, fr)


res = resolve
pm = res.GetProjectManager()
proj = pm.GetCurrentProject()
mp = proj.GetMediaPool()
log("project", proj.GetName(), time.ctime())
if proj.IsRenderingInProgress():
    step("StopRendering", lambda: proj.StopRendering())
step("DeleteAllRenderJobs", lambda: proj.DeleteAllRenderJobs())
step("OpenPage edit", lambda: res.OpenPage("edit"))
black = None
for cl in mp.GetRootFolder().GetClipList() or []:
    if cl.GetName() == "black_150s.mov":
        black = cl
NEWNAME = "kopi_ftest_%d" % int(time.time())
old = []
for i in range(1, (proj.GetTimelineCount() or 0) + 1):
    t = proj.GetTimelineByIndex(i)
    if t and t.GetName().startswith("kopi_ftest"):
        old.append(t)
if old:
    step("DeleteTimelines", lambda: mp.DeleteTimelines(old))
tl = mp.CreateEmptyTimeline(NEWNAME)
proj.SetCurrentTimeline(tl)
st = tl.GetStartFrame()
infos, starts = [], {}
rec = st + 60
for name, n, f in TESTS:
    starts[name] = rec
    infos.append({"mediaPoolItem": black, "startFrame": 0, "endFrame": n - 1, "trackIndex": 1, "recordFrame": rec, "mediaType": 1})
    rec += n
items = step("append", lambda: mp.AppendToTimeline(infos)) or []
step("park", lambda: tl.SetCurrentTimecode(tc(st)))
for k, (name, n, f) in enumerate(TESTS):
    if k < len(items):
        fc = step("CreateFusionClip " + name, lambda: tl.CreateFusionClip([items[k]]))
        if fc:
            step("park", lambda: tl.SetCurrentTimecode(tc(st)))
            step("Import " + name, lambda: fc.ImportFusionComp(os.path.join(COMPS, name + ".comp")))
            names = fc.GetFusionCompNameList() or []
            if names:
                step("Load", lambda: fc.LoadFusionCompByName(names[-1]))
step("park2", lambda: tl.SetCurrentTimecode(tc(st)))
step("SaveProject", lambda: pm.SaveProject())
codecs = proj.GetRenderCodecs("jpg")
jcodec = list(codecs.values())[0] if codecs else None
jobs = []
for name, n, f in TESTS:
    def add(fabs=starts[name] + f, nm="ft_%s_" % name):
        proj.SetCurrentRenderFormatAndCodec("jpg", jcodec)
        proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": fabs, "MarkOut": fabs, "TargetDir": PREV, "CustomName": nm,
                                "ExportVideo": True, "ExportAudio": False, "FormatWidth": 1080, "FormatHeight": 1920})
        j = proj.AddRenderJob()
        jobs.append(j)
        return j
    step("still " + name, add)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== ftest queued", time.ctime())
