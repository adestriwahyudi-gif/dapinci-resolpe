# f2d test: put the 2D shot F (comps/shot_f.comp, no Renderer3D) into the F clip of the kopi_full_f2 timeline and
# delete the old 3D comps there; try a black caption outline on C / E2 / G (capt_*.comp, old comps kept);
# then render stills: captions first, F frames after, F 85/100 (where 3D stalled) last. Log: logs/f2d.log
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
LOGP = os.path.join(ROOT, "logs", "f2d.log")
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
info = json.load(open(os.path.join(ROOT, "logs", "jobs_f2.json")))
starts = info["starts"]
tl = None
for i in range(1, (proj.GetTimelineCount() or 0) + 1):
    t = proj.GetTimelineByIndex(i)
    if t and t.GetName() == info["timeline"]:
        tl = t
log("timeline", tl.GetName() if tl else None)
step("SetCurrentTimeline", lambda: proj.SetCurrentTimeline(tl))
st = tl.GetStartFrame()
step("park", lambda: tl.SetCurrentTimecode(tc(st)))


def item_at(track, start):
    for it in tl.GetItemListInTrack("video", track) or []:
        if it.GetStart() == start:
            return it
    return None


def swap(it, comp_file, delete_old):
    if not it:
        log("no item for", comp_file)
        return
    before = list(it.GetFusionCompNameList() or [])
    step("Import " + comp_file, lambda: it.ImportFusionComp(os.path.join(COMPS, comp_file)))
    names = list(it.GetFusionCompNameList() or [])
    new = [n for n in names if n not in before]
    log(comp_file, "comps before", before, "after", names)
    if new:
        step("Load " + new[-1], lambda: it.LoadFusionCompByName(new[-1]))
        if delete_old:
            for n in before:
                step("Delete old comp " + n, lambda n=n: it.DeleteFusionCompByName(n))
    log(comp_file, "comps now", it.GetFusionCompNameList())


swap(item_at(1, starts["F"]), "shot_f.comp", True)
for name in ("C", "E2", "G"):
    swap(item_at(2, starts[name]), "capt_%s.comp" % name, False)
step("park2", lambda: tl.SetCurrentTimecode(tc(st)))
step("SaveProject", lambda: pm.SaveProject())

codecs = proj.GetRenderCodecs("jpg")
jcodec = list(codecs.values())[0] if codecs else None
jobs = []
order = [("C", 135, "f2o"), ("E2", 185, "f2o"), ("G", 150, "f2o")]
order += [("F", f, "f2d") for f in (175, 10, 60, 210, 270, 315, 400, 430, 85, 100)]
for name, f, tag in order:
    def add(fabs=starts[name] + f, nm="%s_%s_%03d_" % (tag, name, f)):
        proj.SetCurrentRenderFormatAndCodec("jpg", jcodec)
        proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": fabs, "MarkOut": fabs, "TargetDir": PREV, "CustomName": nm,
                                "ExportVideo": True, "ExportAudio": False, "FormatWidth": 1080, "FormatHeight": 1920})
        j = proj.AddRenderJob()
        jobs.append(j)
        return j
    step("still %s %d" % (name, f), add)
with open(os.path.join(ROOT, "logs", "jobs_f2d.json"), "w") as f:
    json.dump({"jobs": jobs, "start": time.time(), "order": order}, f)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== f2d queued", time.ctime())
