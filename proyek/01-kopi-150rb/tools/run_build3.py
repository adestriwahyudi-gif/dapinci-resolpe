# BUILD 3: swap the frozen giant-expression captions for keyframe captions (cap_A.comp), drop the old heavy test
# timeline, then queue preview stills + half-res MP4 of shot A (async render queue).
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
TAG = "t3"
LOGP = os.path.join(ROOT, "logs", "build3.log")
PREV = os.path.join(ROOT, "previews")
COMPS = os.path.join(ROOT, "comps")
os.makedirs(PREV, exist_ok=True)
open(LOGP, "w", encoding="utf-8").close()
FPS = 30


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

# second menu entry "Claude Status" -> tools/status.py (render progress without touching the build script)
STATUS_LAUNCHER = r"""import os, traceback, datetime
ROOT = r"D:\Video Kerja\Shorts Animasi Bisnis"
RUN = os.path.join(ROOT, "tools", "status.py")
LOG = os.path.join(ROOT, "logs", "launcher.log")
try:
    src = open(RUN, encoding="utf-8").read()
    g = dict(globals()); g["__file__"] = RUN; g["ROOT"] = ROOT
    exec(compile(src, RUN, "exec"), g)
    status = "OK"
except Exception:
    status = "ERROR\n" + traceback.format_exc()
with open(LOG, "a", encoding="utf-8") as f:
    f.write("[%s] status %s\n" % (datetime.datetime.now().isoformat(timespec="seconds"), status))
"""


def write_status_launcher():
    util = os.path.join(os.environ.get("APPDATA", ""), "Blackmagic Design", "DaVinci Resolve", "Support", "Fusion", "Scripts", "Utility")
    p = os.path.join(util, "Claude Status.py")
    with open(p, "w", encoding="utf-8") as f:
        f.write(STATUS_LAUNCHER)
    return p


step("status launcher", write_status_launcher)
if proj.IsRenderingInProgress():
    step("StopRendering", lambda: proj.StopRendering())
step("DeleteAllRenderJobs", lambda: proj.DeleteAllRenderJobs())
tl = proj.GetCurrentTimeline()
log("timeline", tl.GetName())
st = tl.GetStartFrame()
GAP, A, P = 90, 330, 60
S0 = st + GAP
step("park", lambda: tl.SetCurrentTimecode(tc(st)))

for tr in range(1, (tl.GetTrackCount("video") or 0) + 1):
    for it in tl.GetItemListInTrack("video", tr) or []:
        try:
            log(" V%d" % tr, it.GetName(), it.GetStart(), it.GetEnd(), it.GetFusionCompNameList())
        except Exception:
            log(" V%d ?" % tr, traceback.format_exc()[-200:])

v2 = tl.GetItemListInTrack("video", 2) or []
if v2:
    step("delete V2 items", lambda: tl.DeleteClips(v2, False))

# remove the old heavy build-1 timeline so it never opens/renders again
old = []
for i in range(1, (proj.GetTimelineCount() or 0) + 1):
    t = proj.GetTimelineByIndex(i)
    if t and t.GetName().startswith("kopi_test1"):
        old.append(t)
log("old timelines", [t.GetName() for t in old])
if old:
    step("DeleteTimelines", lambda: mp.DeleteTimelines(old))

black = None
for cl in mp.GetRootFolder().GetClipList() or []:
    if cl.GetName() == "black_150s.mov":
        black = cl
items = step("append caption placeholder", lambda: mp.AppendToTimeline(
    [{"mediaPoolItem": black, "startFrame": 0, "endFrame": A - 1, "trackIndex": 2, "recordFrame": S0, "mediaType": 1}]))
step("park", lambda: tl.SetCurrentTimecode(tc(st)))
fc = step("CreateFusionClip cap_A", lambda: tl.CreateFusionClip([items[0]])) if items else None
if fc:
    step("park", lambda: tl.SetCurrentTimecode(tc(st)))
    step("ImportFusionComp cap_A", lambda: fc.ImportFusionComp(os.path.join(COMPS, "cap_A.comp")))
    names = fc.GetFusionCompNameList() or []
    log(" comps", names)
    if names:
        step("Load " + names[-1], lambda: fc.LoadFusionCompByName(names[-1]))
step("park2", lambda: tl.SetCurrentTimecode(tc(st)))
step("SaveProject", lambda: pm.SaveProject())

codecs = step("jpg codecs", lambda: proj.GetRenderCodecs("jpg"))
jcodec = list(codecs.values())[0] if codecs else None
jobs = []


def add_still(fabs, name):
    proj.SetCurrentRenderFormatAndCodec("jpg", jcodec)
    proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": fabs, "MarkOut": fabs, "TargetDir": PREV, "CustomName": name,
                            "ExportVideo": True, "ExportAudio": False, "FormatWidth": 1080, "FormatHeight": 1920})
    j = proj.AddRenderJob()
    jobs.append(j)
    return j


have = os.listdir(PREV)
for f in [10, 45]:
    if not any(n.startswith("t2_P_%02d_" % f) for n in have):
        step("job still P %d" % f, lambda: add_still(S0 + A + f, "%s_P_%02d_" % (TAG, f)))
for f in [0, 165, 329, 60, 120, 210, 270]:
    step("job still A %d" % f, lambda: add_still(S0 + f, "%s_A_%03d_" % (TAG, f)))


def add_mp4():
    proj.SetCurrentRenderFormatAndCodec("mp4", "H264_NVIDIA")
    proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": S0, "MarkOut": S0 + A - 1, "TargetDir": PREV, "CustomName": "%s_shotA" % TAG,
                            "ExportVideo": True, "ExportAudio": False, "FormatWidth": 540, "FormatHeight": 960})
    j = proj.AddRenderJob()
    jobs.append(j)
    return j


step("job mp4", add_mp4)
with open(os.path.join(ROOT, "logs", "jobs_%s.json" % TAG), "w") as f:
    json.dump({"jobs": jobs, "start": time.time()}, f)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== build3 queued", time.ctime())
