# FINAL 3: put the reviewed comps into the kopi_full_f2 timeline (2D shot F on V1, outlined captions cap_*.comp on
# every V2 clip; old comps deleted), save, then render 5 check stills (f2e_*) and the 1080x1920 H.264 master with
# the narration: render/Kopi150Ribu_final.mp4. Log: logs/final3.log
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
LOGP = os.path.join(ROOT, "logs", "final3.log")
PREV = os.path.join(ROOT, "previews")
FINAL = os.path.join(ROOT, "render")
COMPS = os.path.join(ROOT, "comps")
os.makedirs(FINAL, exist_ok=True)
FPS = 30
SHOTS = ['A', 'B', 'C', 'D', 'E', 'E2', 'F', 'G', 'H', 'I']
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


def swap(it, comp_file):
    if not it:
        log("no item for", comp_file)
        return
    before = list(it.GetFusionCompNameList() or [])
    step("Import " + comp_file, lambda: it.ImportFusionComp(os.path.join(COMPS, comp_file)))
    names = list(it.GetFusionCompNameList() or [])
    new = [n for n in names if n not in before]
    if new:
        step("Load " + new[-1], lambda: it.LoadFusionCompByName(new[-1]))
        for n in before:
            step("Delete old comp " + n, lambda n=n: it.DeleteFusionCompByName(n))
    log(comp_file, "before", before, "now", it.GetFusionCompNameList())


swap(item_at(1, starts["F"]), "shot_f.comp")
for name in SHOTS:
    swap(item_at(2, starts[name]), "cap_%s.comp" % name)
step("park2", lambda: tl.SetCurrentTimecode(tc(st)))
step("SaveProject", lambda: pm.SaveProject())

jobs = []
codecs = proj.GetRenderCodecs("jpg")
jcodec = list(codecs.values())[0] if codecs else None
for name, f in [("F", 100), ("F", 175), ("F", 210), ("C", 135), ("B", 100)]:
    def add(fabs=starts[name] + f, nm="f2e_%s_%03d_" % (name, f)):
        proj.SetCurrentRenderFormatAndCodec("jpg", jcodec)
        proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": fabs, "MarkOut": fabs, "TargetDir": PREV, "CustomName": nm,
                                "ExportVideo": True, "ExportAudio": False, "FormatWidth": 1080, "FormatHeight": 1920})
        j = proj.AddRenderJob()
        jobs.append(j)
        return j
    step("still %s %d" % (name, f), add)

codecs = proj.GetRenderCodecs("mp4") or {}
log("mp4 codecs", codecs)
vals = list(codecs.values())
codec = next((c for c in ("H264_NVIDIA", "H264") if c in vals), vals[0] if vals else "H264")
first = info["st"] + info["gap"]


def add_final():
    proj.SetCurrentRenderFormatAndCodec("mp4", codec)
    ok = proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": first, "MarkOut": info["end"], "TargetDir": FINAL,
                                 "CustomName": "Kopi150Ribu_final", "ExportVideo": True, "ExportAudio": True,
                                 "FormatWidth": 1080, "FormatHeight": 1920, "FrameRate": "30"})
    log("settings ok", ok, "codec", codec, "range", first, info["end"])
    step("audio settings", lambda: proj.SetRenderSettings({"AudioCodec": "aac", "AudioSampleRate": 48000}))
    step("quality", lambda: proj.SetRenderSettings({"VideoQuality": 16000}))
    j = proj.AddRenderJob()
    jobs.append(j)
    return j


step("final job", add_final)
step("SaveProject2", lambda: pm.SaveProject())
with open(os.path.join(ROOT, "logs", "jobs_final3.json"), "w") as f:
    json.dump({"jobs": jobs, "start": time.time(), "codec": codec, "first": first, "end": info["end"]}, f)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== final3 queued", time.ctime())
