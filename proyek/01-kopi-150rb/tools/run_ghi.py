# Stills for shots G, H, I only (shot F's first still did not finish in 6 min -> skipped, investigated separately).
# Reuses the current timeline kopi_full_f1_* and the shot start frames saved by run_full.py in logs/jobs_f1.json.
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
LOGP = os.path.join(ROOT, "logs", "build_ghi.log")
PREV = os.path.join(ROOT, "previews")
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


res = resolve
pm = res.GetProjectManager()
proj = pm.GetCurrentProject()
log("project", proj.GetName(), time.ctime())
if proj.IsRenderingInProgress():
    step("StopRendering", lambda: proj.StopRendering())
step("DeleteAllRenderJobs", lambda: proj.DeleteAllRenderJobs())
starts = json.load(open(os.path.join(ROOT, "logs", "jobs_f1.json")))["starts"]
log("starts", starts, "timeline", proj.GetCurrentTimeline().GetName())
codecs = proj.GetRenderCodecs("jpg")
jcodec = list(codecs.values())[0] if codecs else None
jobs = []
for name, f in [("G", 120), ("H", 40), ("I", 50)]:
    def add(fabs=starts[name] + f, nm="f1_%s_%03d_" % (name, f)):
        proj.SetCurrentRenderFormatAndCodec("jpg", jcodec)
        proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": fabs, "MarkOut": fabs, "TargetDir": PREV, "CustomName": nm,
                                "ExportVideo": True, "ExportAudio": False, "FormatWidth": 1080, "FormatHeight": 1920})
        j = proj.AddRenderJob()
        jobs.append(j)
        return j
    step("still %s %d" % (name, f), add)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== ghi queued", time.ctime())
