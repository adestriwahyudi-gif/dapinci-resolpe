# FULL BUILD: every shot on V1 + its keyframe captions on V2 -> timeline "kopi_full_<ts>".
# MODE "stills": queue review stills for every shot.  MODE "final": queue the 1080x1920 master render.
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
MODE = "stills"
TAG = "f1"  # stills: previews/f1_<shot>_<frame>_*.jpg
LOGP = os.path.join(ROOT, "logs", "build_full.log")
PREV = os.path.join(ROOT, "previews")
FINAL = os.path.join(ROOT, "render")
COMPS = os.path.join(ROOT, "comps")
for d in (PREV, FINAL):
    os.makedirs(d, exist_ok=True)
open(LOGP, "w", encoding="utf-8").close()
FPS = 30
SHOTS = [("A", 330), ("B", 360), ("C", 210), ("D", 270), ("E", 180), ("E2", 180), ("F", 450), ("G", 150), ("H", 60), ("I", 60)]
# review pass 1 (light): 14 stills, ~3 s each in test 3
STILLS = {"A": [20, 300], "B": [180], "C": [100], "D": [150], "E": [150], "E2": [160], "F": [80, 230, 380], "G": [120], "H": [40], "I": [50]}
GAP = 60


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
mp = proj.GetMediaPool()
log("project", proj.GetName(), time.ctime(), MODE)
if proj.IsRenderingInProgress():
    step("StopRendering", lambda: proj.StopRendering())
step("DeleteAllRenderJobs", lambda: proj.DeleteAllRenderJobs())
step("OpenPage edit", lambda: res.OpenPage("edit"))

black = None
for cl in mp.GetRootFolder().GetClipList() or []:
    if cl.GetName() == "black_150s.mov":
        black = cl
if not black:
    black = step("import black", lambda: mp.ImportMedia([os.path.join(ROOT, "assets", "black_150s.mov")])[0])
NEWNAME = "kopi_full_%s_%d" % (TAG, int(time.time()))
tl = mp.CreateEmptyTimeline(NEWNAME)
proj.SetCurrentTimeline(tl)
# remove my own earlier test/full timelines (never adez's) so the project only keeps the newest build
old = []
for i in range(1, (proj.GetTimelineCount() or 0) + 1):
    t = proj.GetTimelineByIndex(i)
    if t and t.GetName() != NEWNAME and (t.GetName().startswith("kopi_t3") or t.GetName().startswith("kopi_full")):
        old.append(t)
log("old timelines", [t.GetName() for t in old])
if old:
    step("DeleteTimelines", lambda: mp.DeleteTimelines(old))
st = tl.GetStartFrame()
step("add V2", lambda: tl.AddTrack("video"))
infos, starts = [], {}
rec = st + GAP
for name, n in SHOTS:
    starts[name] = rec
    infos.append({"mediaPoolItem": black, "startFrame": 0, "endFrame": n - 1, "trackIndex": 1, "recordFrame": rec, "mediaType": 1})
    infos.append({"mediaPoolItem": black, "startFrame": 0, "endFrame": n - 1, "trackIndex": 2, "recordFrame": rec, "mediaType": 1})
    rec += n
END = rec - 1
items = step("append", lambda: mp.AppendToTimeline(infos)) or []
log("items", len(items), "end", END)
step("park", lambda: tl.SetCurrentTimecode(tc(st)))


def make_fusion(item, comp_name):
    fc = step("CreateFusionClip " + comp_name, lambda: tl.CreateFusionClip([item]))
    if not fc:
        return None
    step("park", lambda: tl.SetCurrentTimecode(tc(st)))
    step("Import " + comp_name, lambda: fc.ImportFusionComp(os.path.join(COMPS, comp_name)))
    names = fc.GetFusionCompNameList() or []
    if names:
        step("Load " + names[-1], lambda: fc.LoadFusionCompByName(names[-1]))
    return fc


for k, (name, n) in enumerate(SHOTS):
    if 2 * k + 1 < len(items):
        make_fusion(items[2 * k], "shot_%s.comp" % name.lower())
        make_fusion(items[2 * k + 1], "cap_%s.comp" % name)
step("park2", lambda: tl.SetCurrentTimecode(tc(st)))
step("SaveProject", lambda: pm.SaveProject())

jobs = []
if MODE == "stills":
    codecs = proj.GetRenderCodecs("jpg")
    jcodec = list(codecs.values())[0] if codecs else None
    for name, n in SHOTS:
        for f in STILLS.get(name, []):
            def add(fabs=starts[name] + f, nm="%s_%s_%03d_" % (TAG, name, f)):
                proj.SetCurrentRenderFormatAndCodec("jpg", jcodec)
                proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": fabs, "MarkOut": fabs, "TargetDir": PREV, "CustomName": nm,
                                        "ExportVideo": True, "ExportAudio": False, "FormatWidth": 1080, "FormatHeight": 1920})
                j = proj.AddRenderJob()
                jobs.append(j)
                return j
            step("still %s %d" % (name, f), add)
else:
    def add_final():
        proj.SetCurrentRenderFormatAndCodec("mp4", "H264_NVIDIA")
        proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": st + GAP, "MarkOut": END, "TargetDir": FINAL,
                                "CustomName": "Kopi150Ribu_%s" % TAG, "ExportVideo": True, "ExportAudio": True,
                                "FormatWidth": 1080, "FormatHeight": 1920, "FrameRate": "30"})
        j = proj.AddRenderJob()
        jobs.append(j)
        return j
    step("final job", add_final)
with open(os.path.join(ROOT, "logs", "jobs_%s.json" % TAG), "w") as f:
    json.dump({"jobs": jobs, "start": time.time(), "starts": starts, "end": END}, f)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== full build queued", time.ctime())
