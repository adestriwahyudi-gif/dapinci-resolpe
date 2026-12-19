# FINAL f2: queue + start the 1080x1920 H.264 master (video + narration audio) of the kopi_full_f2 timeline built by
# run_full2.py. Output: render/Kopi150Ribu_f2.mp4. Log: logs/final_f2.log.
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
LOGP = os.path.join(ROOT, "logs", "final_f2.log")
FINAL = os.path.join(ROOT, "render")
os.makedirs(FINAL, exist_ok=True)
open(LOGP, "w", encoding="utf-8").close()


def log(*a):
    with open(LOGP, "a", encoding="utf-8") as f:
        f.write(" ".join(str(x) for x in a) + "\n")


def step(name, fn):
    try:
        t0 = time.time()
        r = fn()
        log("[ok]", name, "(%.1fs)" % (time.time() - t0), "->", repr(r)[:300])
        return r
    except Exception:
        log("[ERR]", name, traceback.format_exc())
        return None


res = resolve
pm = res.GetProjectManager()
proj = pm.GetCurrentProject()
log("project", proj.GetName(), time.ctime())
info = json.load(open(os.path.join(ROOT, "logs", "jobs_f2.json")))
if proj.IsRenderingInProgress():
    step("StopRendering", lambda: proj.StopRendering())
step("DeleteAllRenderJobs", lambda: proj.DeleteAllRenderJobs())
tl = None
for i in range(1, (proj.GetTimelineCount() or 0) + 1):
    t = proj.GetTimelineByIndex(i)
    if t and t.GetName() == info["timeline"]:
        tl = t
log("timeline", tl.GetName() if tl else None)
step("SetCurrentTimeline", lambda: proj.SetCurrentTimeline(tl))
codecs = proj.GetRenderCodecs("mp4") or {}
log("mp4 codecs", codecs)
vals = list(codecs.values())
codec = next((c for c in ("H264_NVIDIA", "H264") if c in vals), vals[0] if vals else "H264")
first = info["st"] + info["gap"]
jobs = []


def add_final():
    proj.SetCurrentRenderFormatAndCodec("mp4", codec)
    ok = proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": first, "MarkOut": info["end"], "TargetDir": FINAL,
                                 "CustomName": "Kopi150Ribu_f2", "ExportVideo": True, "ExportAudio": True,
                                 "FormatWidth": 1080, "FormatHeight": 1920, "FrameRate": "30"})
    log("settings ok", ok, "codec", codec, "range", first, info["end"])
    step("audio settings", lambda: proj.SetRenderSettings({"AudioCodec": "aac", "AudioSampleRate": 48000}))
    step("quality", lambda: proj.SetRenderSettings({"VideoQuality": 16000}))
    j = proj.AddRenderJob()
    jobs.append(j)
    return j


step("final job", add_final)
step("SaveProject", lambda: pm.SaveProject())
with open(os.path.join(ROOT, "logs", "jobs_final_f2.json"), "w") as f:
    json.dump({"jobs": jobs, "start": time.time(), "codec": codec}, f)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== final queued", time.ctime())
