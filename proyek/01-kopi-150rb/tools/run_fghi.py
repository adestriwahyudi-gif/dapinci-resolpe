# Re-import the fixed shot_f.comp into the F clip of the current kopi_full_f1 timeline, then render stills:
# G, H, I first (fast), then F at 230 / 80 / 380. Writes logs/build_fghi.log.
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
LOGP = os.path.join(ROOT, "logs", "build_fghi.log")
PREV = os.path.join(ROOT, "previews")
COMPS = os.path.join(ROOT, "comps")
FPS = 30
open(LOGP, "w", encoding="utf-8").close()


def log(*a):
    with open(LOGP, "a", encoding="utf-8") as f:
        f.write(" ".join(str(x) for x in a) + "\n")


def step(name, fn):
    try:
        t0 = time.time()
        r = fn()
        log("[ok]", name, "(%.1fs)" % (time.time() - t0), "->", repr(r)[:200])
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
log("project", proj.GetName(), time.ctime())
if proj.IsRenderingInProgress():
    step("StopRendering", lambda: proj.StopRendering())
step("DeleteAllRenderJobs", lambda: proj.DeleteAllRenderJobs())
step("OpenPage edit", lambda: res.OpenPage("edit"))
tl = None
for i in range(1, (proj.GetTimelineCount() or 0) + 1):
    t = proj.GetTimelineByIndex(i)
    if t and t.GetName().startswith("kopi_full_f1"):
        tl = t
step("SetCurrentTimeline", lambda: proj.SetCurrentTimeline(tl))
st = tl.GetStartFrame()
step("park", lambda: tl.SetCurrentTimecode(tc(st)))
starts = json.load(open(os.path.join(ROOT, "logs", "jobs_f1.json")))["starts"]
items = tl.GetItemListInTrack("video", 1) or []
fitem = None
for it in items:
    if it.GetStart() == starts["F"]:
        fitem = it
log("F item", fitem.GetName() if fitem else None, "start", starts["F"])
if fitem:
    step("Import shot_f", lambda: fitem.ImportFusionComp(os.path.join(COMPS, "shot_f.comp")))
    names = fitem.GetFusionCompNameList() or []
    log("F comps", names)
    if names:
        step("Load " + names[-1], lambda: fitem.LoadFusionCompByName(names[-1]))
step("park2", lambda: tl.SetCurrentTimecode(tc(st)))
step("SaveProject", lambda: pm.SaveProject())
codecs = proj.GetRenderCodecs("jpg")
jcodec = list(codecs.values())[0] if codecs else None
jobs = []
for name, f in [("G", 120), ("H", 40), ("I", 50), ("F", 230), ("F", 80), ("F", 380)]:
    def add(fabs=starts[name] + f, nm="f2_%s_%03d_" % (name, f)):
        proj.SetCurrentRenderFormatAndCodec("jpg", jcodec)
        proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": fabs, "MarkOut": fabs, "TargetDir": PREV, "CustomName": nm,
                                "ExportVideo": True, "ExportAudio": False, "FormatWidth": 1080, "FormatHeight": 1920})
        j = proj.AddRenderJob()
        jobs.append(j)
        return j
    step("still %s %d" % (name, f), add)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== fghi queued", time.ctime())
