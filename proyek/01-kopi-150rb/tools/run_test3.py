# TEST 3 (small + safe): fresh timeline with the light shot A (V1), keyframe captions cap_A (V2) and the probe (V1 after A);
# old test timelines removed; only 5 JPEG stills queued (no MP4, no tool dump).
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


res = resolve
pm = res.GetProjectManager()
proj = pm.GetCurrentProject()
mp = proj.GetMediaPool()
log("project", proj.GetName(), time.ctime())
step("status launcher", write_status_launcher)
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

tl = mp.CreateEmptyTimeline("kopi_%s_%d" % (TAG, int(time.time())))
step("SetCurrentTimeline", lambda: proj.SetCurrentTimeline(tl))
st = tl.GetStartFrame()
step("add V2", lambda: tl.AddTrack("video"))
GAP, A, P = 90, 330, 60
S0 = st + GAP
infos = [{"mediaPoolItem": black, "startFrame": 0, "endFrame": A - 1, "trackIndex": 1, "recordFrame": S0, "mediaType": 1},
         {"mediaPoolItem": black, "startFrame": 0, "endFrame": P - 1, "trackIndex": 1, "recordFrame": S0 + A, "mediaType": 1},
         {"mediaPoolItem": black, "startFrame": 0, "endFrame": A - 1, "trackIndex": 2, "recordFrame": S0, "mediaType": 1}]
items = step("append", lambda: mp.AppendToTimeline(infos)) or []
step("park", lambda: tl.SetCurrentTimecode(tc(st)))


def make_fusion(item, comp_name):
    fc = step("CreateFusionClip " + comp_name, lambda: tl.CreateFusionClip([item]))
    if not fc:
        return None
    step("park", lambda: tl.SetCurrentTimecode(tc(st)))
    step("Import " + comp_name, lambda: fc.ImportFusionComp(os.path.join(COMPS, comp_name)))
    names = step("names " + comp_name, lambda: fc.GetFusionCompNameList()) or []
    if names:
        step("Load " + names[-1], lambda: fc.LoadFusionCompByName(names[-1]))
    return fc


if len(items) == 3:
    make_fusion(items[0], "shot_a.comp")
    make_fusion(items[1], "probe3.comp")
    make_fusion(items[2], "cap_A.comp")
step("park2", lambda: tl.SetCurrentTimecode(tc(st)))

# drop my earlier test timelines (heavy / broken comps) so they never load again
old = []
for i in range(1, (proj.GetTimelineCount() or 0) + 1):
    t = proj.GetTimelineByIndex(i)
    if t and (t.GetName().startswith("kopi_test1") or t.GetName().startswith("kopi_t2")):
        old.append(t)
log("old timelines", [t.GetName() for t in old])
if old:
    step("DeleteTimelines", lambda: mp.DeleteTimelines(old))
step("SaveProject", lambda: pm.SaveProject())

codecs = step("jpg codecs", lambda: proj.GetRenderCodecs("jpg")) or {}
jcodec = list(codecs.values())[0] if codecs else None
jobs = []


def add_still(fabs, name):
    proj.SetCurrentRenderFormatAndCodec("jpg", jcodec)
    proj.SetRenderSettings({"SelectAllFrames": False, "MarkIn": fabs, "MarkOut": fabs, "TargetDir": PREV, "CustomName": name,
                            "ExportVideo": True, "ExportAudio": False, "FormatWidth": 1080, "FormatHeight": 1920})
    j = proj.AddRenderJob()
    jobs.append(j)
    return j


for f in [10, 45]:
    step("still P %d" % f, lambda: add_still(S0 + A + f, "%s_P_%02d_" % (TAG, f)))
for f in [20, 165, 300]:
    step("still A %d" % f, lambda: add_still(S0 + f, "%s_A_%03d_" % (TAG, f)))
with open(os.path.join(ROOT, "logs", "jobs_%s.json" % TAG), "w") as f:
    json.dump({"jobs": jobs, "start": time.time()}, f)
step("StartRendering", lambda: proj.StartRendering(jobs))
log("=== test3 queued", time.ctime())
