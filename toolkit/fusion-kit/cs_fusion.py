"""cs_fusion.py - helpers for building cinema shots in DaVinci Resolve 21 (Fusion page)
through the Resolve MCP connector.

How to load it (inside a run_script_unsafe call on the user's PC):

    LIB = r"D:\\Video Kerja\\Cinema Shots\\_lib\\cs_fusion.py"
    exec(open(LIB, encoding="utf-8").read())
    # `resolve` and `project` are pre-injected by the connector.

Checked against Resolve Studio 21.1 (Windows, NVIDIA) on 13 Dec 2026: tool IDs,
input IDs used here, create_shot (exact durations, e.g. 2.6 s = 78 frames),
merge3d, camera_rig, orbit, push_in, animate/pop_in/pop_out/flicker_on/hold_keys
(keys merge, easing, holds), renderer_gl, refresh_output, render_stills (built and
rendered in one call) and an H.264 queue_render. Not yet exercised: queue_render
kind="png"/"alpha", time_frames, apply_lut, plate_scale. Verify any input ID not used below with
`input_ids(tool, "part")` before relying on it.
"""

import math
import os
import shutil
import subprocess
import time

# --------------------------------------------------------------------------
# Format and time
# --------------------------------------------------------------------------

FPS_DEFAULT = 30
SIZE_916_4K = (2160, 3840)
SIZE_916_HD = (1080, 1920)

# Film back for a 9:16 frame whose long side matches full-frame 36 mm, so focal
# lengths behave like full-frame lenses on the frame's height. Inches.
FILM_BACK_916 = (0.79724, 1.41732)


def frames_for(seconds, fps=FPS_DEFAULT):
    """Frame count for a duration. 7.3 s at 30 fps -> 219."""
    return max(1, int(round(float(seconds) * fps)))


def sec(seconds, fps=FPS_DEFAULT):
    """Seconds -> frame number inside the shot (frame 0 is the first frame)."""
    return int(round(float(seconds) * fps))


def check_project(project, expected_name):
    """Refuse to touch the wrong project (house rule: check the name first)."""
    name = project.GetName() if project else None
    if name != expected_name:
        raise RuntimeError("Open project is %r, expected %r. Stop." % (name, expected_name))
    return project


def timecode(timeline, frame):
    """Timeline timecode for a frame inside the shot that starts at the timeline start.
    Integer frame rates only (24, 25, 30, 50, 60)."""
    fps = int(round(float(timeline.GetSetting("timelineFrameRate"))))
    f = int(timeline.GetStartFrame()) + int(frame)
    return "%02d:%02d:%02d:%02d" % (f // (3600 * fps), (f // (60 * fps)) % 60, (f // fps) % 60, f % fps)


# --------------------------------------------------------------------------
# Shot timeline with an exact duration
# --------------------------------------------------------------------------

def ensure_base_clip(root, width, height, fps=FPS_DEFAULT, seconds=120):
    """A black H.264 clip used as the carrier for the shot's Fusion comp.
    Trimming it on append gives any exact duration (InsertFusionComposition is
    always 150 frames). Made once per size and frame rate, about 350 KB."""
    base_dir = os.path.join(root, "_base")
    os.makedirs(base_dir, exist_ok=True)
    path = os.path.join(base_dir, "cs_base_%dx%d_%dfps_%ds.mp4" % (width, height, fps, seconds))
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    ff = shutil.which("ffmpeg")
    if not ff:
        raise RuntimeError("ffmpeg not found on this PC; make the base clip elsewhere and copy it to " + path)
    cmd = [ff, "-y", "-f", "lavfi", "-i", "color=c=black:s=%dx%d:r=%d:d=%d" % (width, height, fps, seconds),
           "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage", "-crf", "40",
           "-g", "300", "-pix_fmt", "yuv420p", path]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=55)
    if r.returncode != 0 or not os.path.exists(path):
        raise RuntimeError("ffmpeg failed: " + r.stderr[-300:])
    return path


def _find_clip(folder, file_path):
    for clip in folder.GetClipList() or []:
        if os.path.normcase(clip.GetClipProperty("File Path") or "") == os.path.normcase(file_path):
            return clip
    for sub in folder.GetSubFolderList() or []:
        found = _find_clip(sub, file_path)
        if found:
            return found
    return None


def create_shot(project, shot_name, seconds, root, width=2160, height=3840, fps=FPS_DEFAULT):
    """New timeline '<shot_name>' holding one clip of exactly `seconds`, with an
    empty Fusion comp on it. Returns dict(timeline, item, comp, frames, warnings)."""
    warnings = []
    n = frames_for(seconds, fps)
    if project.GetTimelineCount() == 0:
        project.SetSetting("timelineResolutionWidth", str(width))
        project.SetSetting("timelineResolutionHeight", str(height))
        project.SetSetting("timelineFrameRate", str(fps))
    mp = project.GetMediaPool()
    base = ensure_base_clip(root, width, height, fps, seconds=max(120, int(math.ceil(seconds)) + 5))
    clip = _find_clip(mp.GetRootFolder(), base) or mp.ImportMedia([base])[0]
    tl = mp.CreateEmptyTimeline(shot_name)
    if not tl:
        raise RuntimeError("Timeline name %r already exists" % shot_name)
    project.SetCurrentTimeline(tl)
    if (tl.GetSetting("timelineResolutionWidth"), tl.GetSetting("timelineResolutionHeight")) != (str(width), str(height)):
        tl.SetSetting("useCustomSettings", "1")
        tl.SetSetting("timelineResolutionWidth", str(width))
        tl.SetSetting("timelineResolutionHeight", str(height))
    if int(round(float(tl.GetSetting("timelineFrameRate")))) != fps:
        warnings.append("Timeline frame rate is %s, not %d (project fps is fixed once timelines exist)."
                        % (tl.GetSetting("timelineFrameRate"), fps))
    # endFrame is exclusive: endFrame = n gives exactly n frames (checked in 21.1).
    item = mp.AppendToTimeline([{"mediaPoolItem": clip, "startFrame": 0, "endFrame": n, "mediaType": 1}])[0]
    item.SetName(shot_name)
    comp = item.AddFusionComp()
    if int(item.GetDuration()) != n:
        warnings.append("Clip is %d frames, expected %d." % (item.GetDuration(), n))
    return {"timeline": tl, "item": item, "comp": comp, "frames": n, "warnings": warnings}


def get_shot(project, shot_name):
    """Find an existing shot timeline and its comp (for later edits)."""
    for i in range(1, project.GetTimelineCount() + 1):
        tl = project.GetTimelineByIndex(i)
        if tl.GetName() == shot_name:
            project.SetCurrentTimeline(tl)
            item = tl.GetItemListInTrack("video", 1)[0]
            return {"timeline": tl, "item": item, "comp": item.GetFusionCompByIndex(1), "frames": int(item.GetDuration())}
    raise RuntimeError("No timeline named %r" % shot_name)


# --------------------------------------------------------------------------
# Building the node tree
# --------------------------------------------------------------------------

def clear_comp(comp, keep=("MediaIn", "MediaOut")):
    for t in list(comp.GetToolList().values()):
        if t.GetAttrs()["TOOLS_RegID"] not in keep:
            t.Delete()


def add(comp, regid, name, x=0, y=0, **inputs):
    """Add a tool, name it, set inputs. Use '__' for '.' in keyword names:
    add(comp, "Camera3D", "Cam", Transform3DOp__Translate__Z=4)."""
    t = comp.AddTool(regid, x, y)
    if t is None:
        raise RuntimeError("AddTool(%r) failed; check the ID with fusion.GetToolList()" % regid)
    t.SetAttrs({"TOOLS_Name": name})
    for k, v in inputs.items():
        t.SetInput(k.replace("__", "."), v)
    return t


def set_inputs(tool, values):
    """values: {"Transform3DOp.Translate.Y": 0.5, ...}"""
    for k, v in values.items():
        tool.SetInput(k, v)


def input_ids(tool, contains=None):
    ids = [i.GetAttrs()["INPS_ID"] for i in tool.GetInputList().values()]
    return [i for i in ids if not contains or contains.lower() in i.lower()]


def connect(dst, input_id, src):
    if not dst.ConnectInput(input_id, src):
        raise RuntimeError("Could not connect %s.%s" % (dst.GetAttrs()["TOOLS_Name"], input_id))


def next_scene_input(merge3d):
    """First free SceneInput slot. New slots do not appear in GetInputList()
    until the UI refreshes, so count connected slots instead (checked in 21.1:
    connecting to 'SceneInput3' works before it is listed)."""
    used = 0
    for i in merge3d.GetInputList().values():
        iid = i.GetAttrs()["INPS_ID"]
        if iid.startswith("SceneInput") and iid[10:].isdigit() and i.GetConnectedOutput():
            used = max(used, int(iid[10:]))
    return "SceneInput%d" % (used + 1)


def merge3d(comp, name, tools, x=0, y=0):
    """Merge3D with each tool on its own numbered input (SceneInput1..n)."""
    m = add(comp, "Merge3D", name, x, y)
    for i, t in enumerate(tools):
        connect(m, "SceneInput%d" % (i + 1), t)
    return m


def to_media_out(comp, tool):
    connect(comp.FindToolByID("MediaOut"), "Input", tool)


def camera_rig(comp, name="Cam", distance=4.0, height=0.0, tilt=0.0, focal_mm=50.0, x=0, y=0):
    """Portrait camera inside an orbit rig. Rotate rig 'Transform3DOp.Rotate.Y' to
    orbit around the origin; animate camera 'Transform3DOp.Translate.Z' to push in.
    Connect the returned rig (not the camera) into the scene Merge3D."""
    cam = add(comp, "Camera3D", name, x, y)
    cam.SetInput("ApertureW", FILM_BACK_916[0])
    cam.SetInput("ApertureH", FILM_BACK_916[1])
    cam.SetInput("FLength", focal_mm)
    cam.SetInput("Transform3DOp.Translate.Z", distance)
    cam.SetInput("Transform3DOp.Translate.Y", height)
    cam.SetInput("Transform3DOp.Rotate.X", tilt)
    rig = add(comp, "Transform3D", name + "_Rig", x + 1, y)
    connect(rig, "SceneInput", cam)
    return cam, rig


def renderer_gl(comp, name, scene, width, height, dof=False, x=0, y=0):
    """GPU OpenGL renderer with lighting and shadows on (house rule: always GPU).
    Do not name a tool "Render": Fusion renames it "Render_"; use "Renderer"."""
    r = add(comp, "Renderer3D", name, x, y)
    r.SetInput("RendererType", "RendererOpenGL")
    r.SetInput("Width", width)
    r.SetInput("Height", height)
    r.SetInput("RendererOpenGL.LightingEnabled", 1)
    r.SetInput("RendererOpenGL.ShadowsEnabled", 1)
    if dof:
        r.SetInput("RendererOpenGL.EnableAccumEffects", 1)
        r.SetInput("RendererOpenGL.EnableAccumDepthOfField", 1)
    connect(r, "SceneInput", scene)
    return r


# --------------------------------------------------------------------------
# Animation
# --------------------------------------------------------------------------
# BezierSpline handles in Resolve 21.1 are RELATIVE to their key:
#   {frame: {1: value, "LH": {1: -dt, 2: dv}, "RH": {1: dt, 2: dv}}}
# Flat handles (dv = 0) give ease-in/ease-out at that key.

def _spline_of(tool, input_id):
    out = tool[input_id].GetConnectedOutput()
    return out.GetTool() if out else None


def animate(tool, input_id, keys, ease="smooth"):
    """keys: [(frame, value), ...] in shot frames. Merges with keys already on the
    input (so pop_in then pop_out on one input both survive). ease: "smooth" (ease
    in/out at each new key), "linear", "out" (fast start, soft landing) or "in".

    Checked in 21.1: AddModifier drops a stray key at the comp's current time and
    SetKeyFrames(replace=True) does not always remove it, so stray keys are deleted
    explicitly and the result is read back."""
    new = {float(f): float(v) for f, v in keys}
    spl = _spline_of(tool, input_id)
    created = spl is None
    if created:
        if not tool.AddModifier(input_id, "BezierSpline"):
            raise RuntimeError("Cannot animate %s" % input_id)
        spl = _spline_of(tool, input_id)
    old = {} if created else {float(f): float(k[1]) for f, k in (spl.GetKeyFrames() or {}).items()}
    vals = dict(old)
    vals.update(new)
    frames = sorted(vals)
    table = {}
    for i, f in enumerate(frames):
        v = vals[f]
        mode = ease if f in new else "smooth"
        k = {1: v}
        if i > 0:
            pf = frames[i - 1]
            dt = (f - pf) / 3.0
            slope = (v - vals[pf]) / (f - pf)
            k["LH"] = {1: -dt, 2: 0.0 if mode in ("smooth", "out") else -slope * dt}
        if i < len(frames) - 1:
            nf = frames[i + 1]
            dt = (nf - f) / 3.0
            slope = (vals[nf] - v) / (nf - f)
            k["RH"] = {1: dt, 2: 0.0 if mode in ("smooth", "in") else slope * dt}
        table[f] = k
    spl.SetKeyFrames(table, True)
    for f in list((spl.GetKeyFrames() or {}).keys()):
        if float(f) not in table:
            spl.DeleteKeyFrames(float(f))
    got = sorted(float(f) for f in (spl.GetKeyFrames() or {}).keys())
    if got != frames:
        raise RuntimeError("Keys on %s are %s, expected %s" % (input_id, got, frames))
    return spl


def hold_keys(tool, input_id, keys):
    """Stepped values (flicker, blink, counters): a key on each change and one
    the frame before it holding the old value. If the input is already animated,
    the curve's value just before the first new key is held too, so it does not
    drift toward the first step (tested in 21.1)."""
    keys = sorted((float(f), float(v)) for f, v in keys)
    stepped = []
    if _spline_of(tool, input_id) is not None:
        f0 = keys[0][0] - 1
        stepped.append((f0, float(tool.GetInput(input_id, f0))))
    for i, (f, v) in enumerate(keys):
        prev = keys[i - 1] if i > 0 else None
        if prev and f - 1 > prev[0]:
            stepped.append((f - 1, prev[1]))
        stepped.append((f, v))
    return animate(tool, input_id, stepped, ease="linear")


def pop_in(tool, start, input_id="Transform3DOp.Scale.X", size=1.0, frames=10, overshoot=1.08):
    """Scale 0 -> overshoot -> size over ~frames (house rule: slight overshoot)."""
    peak = start + int(round(frames * 0.6))
    animate(tool, input_id, [(start, 0.0), (peak, size * overshoot), (start + frames, size)])


def pop_out(tool, end, input_id="Transform3DOp.Scale.X", size=1.0, frames=8):
    """Shrink away, finishing on `end` (the shot's last frame for widgets)."""
    animate(tool, input_id, [(end - frames, size), (end - frames + 2, size * 1.04), (end, 0.0)])


def flicker_on(tool, input_id, start, on=1.0, off=0.0, pattern=(1, 0, 1, 0, 1), step=2):
    keys = [(start - 1, off)] + [(start + i * step, on if p else off) for i, p in enumerate(pattern)]
    hold_keys(tool, input_id, keys)


def draw_on(tool, input_id, start, end, a=0.0, b=1.0):
    animate(tool, input_id, [(start, a), (end, b)], ease="out")


def expression(tool, input_id, expr):
    """Short expressions only (long iif chains freeze comp import). `time` is the
    comp frame; e.g. 'sin(time/90*2*pi)*0.05' loops every 90 frames."""
    tool[input_id].SetExpression(expr)


def orbit(rig, start, end, degrees):
    animate(rig, "Transform3DOp.Rotate.Y", [(start, -degrees / 2.0), (end, degrees / 2.0)])


def push_in(cam, start, end, from_dist, to_dist):
    animate(cam, "Transform3DOp.Translate.Z", [(start, from_dist), (end, to_dist)])


def plate_height_at(distance, focal_mm, film_h_mm=36.0):
    """Visible frame height (scene units) at `distance` from a camera_rig camera."""
    return film_h_mm * float(distance) / float(focal_mm)


def plate_scale(distance, focal_mm, plate_w, plate_h, overscan=1.12):
    """Uniform Transform3DOp.Scale.X for an ImagePlane3D (1 unit wide by default,
    height from the image aspect) so a plate placed `distance` in front of the
    camera fills the 9:16 frame, with overscan for the camera move. Check the
    edges in the test frame: if a plate edge shows, raise overscan."""
    need_h = plate_height_at(distance, focal_mm) * overscan
    need_w = need_h * 9.0 / 16.0
    aspect = float(plate_w) / float(plate_h)
    width_for_h = need_h * aspect
    return max(width_for_h, need_w)


# --------------------------------------------------------------------------
# Checking, stills and rendering
# --------------------------------------------------------------------------

def refresh_output(timeline):
    """Make the render queue see comp changes. Edits made inside comp.Lock() do not
    invalidate Resolve's clip output, so a render right after a build came out
    black (tested in 21.1). Reconnecting each comp's MediaOut outside the lock
    fixes it; render_stills() and queue_render() call this first."""
    for item in timeline.GetItemListInTrack("video", 1) or []:
        for i in range(1, item.GetFusionCompCount() + 1):
            comp = item.GetFusionCompByIndex(i)
            mo = comp.FindToolByID("MediaOut") if comp else None
            out = mo["Input"].GetConnectedOutput() if mo else None
            if out:
                src = out.GetTool()
                mo.ConnectInput("Input", None)
                mo.ConnectInput("Input", src)


def render_stills(resolve, project, timeline, frames, target_dir, prefix):
    """The test frame. Renders single frames through the render queue as 8-bit PNG
    (about 1 s each at 2160x3840) and returns their paths. This is the reliable
    way: ExportCurrentFrameAsStill depends on the viewer state and returned black
    frames in testing. Files are named <prefix>f<NNN>_<absolute frame>.png."""
    os.makedirs(target_dir, exist_ok=True)
    refresh_output(timeline)
    resolve.OpenPage("deliver")
    project.SetCurrentTimeline(timeline)
    if not project.SetCurrentRenderFormatAndCodec("png", "RGB8"):
        raise RuntimeError("PNG render format refused")
    s = int(timeline.GetStartFrame())
    w = int(timeline.GetSetting("timelineResolutionWidth"))
    h = int(timeline.GetSetting("timelineResolutionHeight"))
    jobs, paths = [], []
    for f in frames:
        name = "%sf%03d_" % (prefix, f)
        project.SetRenderSettings({"SelectAllFrames": False, "MarkIn": s + f, "MarkOut": s + f,
                                   "TargetDir": target_dir, "CustomName": name, "ExportVideo": True,
                                   "ExportAudio": False, "FormatWidth": w, "FormatHeight": h})
        jobs.append(project.AddRenderJob())
        paths.append(os.path.join(target_dir, "%s%08d.png" % (name, s + f)))
    t0 = time.time()
    project.StartRendering(jobs, False)
    while project.IsRenderingInProgress() and time.time() - t0 < 50:
        time.sleep(0.3)
    status = [project.GetRenderJobStatus(j).get("JobStatus") for j in jobs]
    for j in jobs:
        project.DeleteRenderJob(j)
    resolve.OpenPage("edit")
    missing = [pth for pth in paths if not os.path.exists(pth)]
    if missing:
        raise RuntimeError("Stills not written: %s (status %s)" % (missing, status))
    # An all-black 2160x3840 8-bit PNG is ~24.7 KB; real frames are several times larger.
    blank = 0.0032 * w * h
    if all(os.path.getsize(pth) < blank for pth in paths):
        raise RuntimeError("All stills look empty (black). Check MediaOut, the Merge3D slots "
                           "and the camera, then render again: %s" % paths)
    return paths


def export_still(resolve, project, timeline, frame, path):
    """Viewer still. UNRELIABLE (returned all-black frames in testing even when the
    render was correct). Use render_stills() for anything you judge the shot by."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    project.SetCurrentTimeline(timeline)
    timeline.SetCurrentTimecode(timecode(timeline, frame))
    return project.ExportCurrentFrameAsStill(path)


def _codec(project, fmt, wanted):
    codecs = project.GetRenderCodecs(fmt) or {}
    for desc, code in codecs.items():
        if wanted in (desc, code):
            return code
    return None


def queue_render(resolve, project, timeline, target_dir, name, width, height, fps=FPS_DEFAULT,
                 kind="mp4", mark=None, start=True):
    """kind: "mp4" (H.264, NVIDIA encoder when present), "png" (sequence),
    "alpha" (QuickTime ProRes 4444 with alpha). mark: (first, last) shot frames for
    a partial render. Returns the job id; does not wait (check render_status)."""
    os.makedirs(target_dir, exist_ok=True)
    refresh_output(timeline)
    resolve.OpenPage("deliver")
    project.SetCurrentTimeline(timeline)
    if kind == "mp4":
        fmt, codec = "mp4", _codec(project, "mp4", "H264_NVIDIA") or "H264"
    elif kind == "png":
        fmt, codec = "png", "RGB8"
    elif kind == "alpha":
        fmt, codec = "mov", _codec(project, "mov", "Apple ProRes 4444")
    else:
        raise ValueError(kind)
    if not project.SetCurrentRenderFormatAndCodec(fmt, codec):
        raise RuntimeError("Format/codec refused: %s %s" % (fmt, codec))
    s = int(timeline.GetStartFrame())
    settings = {"TargetDir": target_dir, "CustomName": name, "ExportVideo": True, "ExportAudio": False,
                "FormatWidth": width, "FormatHeight": height, "FrameRate": float(fps)}
    if mark:
        settings.update({"SelectAllFrames": False, "MarkIn": s + mark[0], "MarkOut": s + mark[1]})
    else:
        settings["SelectAllFrames"] = True
    project.SetRenderSettings(settings)  # may return False even when applied; verify below
    if kind == "alpha":
        project.SetRenderSettings({"ExportAlpha": True, "AlphaMode": 0})
    job = project.AddRenderJob()
    info = [j for j in project.GetRenderJobList() if j.get("JobId") == job]
    if info and info[0].get("TargetDir", "").rstrip("\\/") != target_dir.rstrip("\\/"):
        raise RuntimeError("Render job target dir not applied: %r" % info[0].get("TargetDir"))
    if start:
        project.StartRendering([job], False)
    return job


def render_status(project, job):
    return project.GetRenderJobStatus(job)


def time_frames(resolve, project, timeline, target_dir, width, height, fps=FPS_DEFAULT, frames=20):
    """Render `frames` frames from the hero section and return seconds per frame.
    Keep frames small enough to finish inside the 60 s tool limit."""
    n = int(timeline.GetEndFrame() - timeline.GetStartFrame())
    a = max(0, n // 2 - frames // 2)
    job = queue_render(resolve, project, timeline, target_dir, "_timing", width, height, fps,
                       kind="mp4", mark=(a, a + frames - 1))
    t0 = time.time()
    while project.IsRenderingInProgress() and time.time() - t0 < 52:
        time.sleep(1)
    st = project.GetRenderJobStatus(job)
    project.DeleteRenderJob(job)
    ms = st.get("TimeTakenToRenderInMs")
    if st.get("JobStatus") != "Complete" or not ms:
        return {"done": False, "status": st, "elapsed": round(time.time() - t0, 1)}
    return {"done": True, "sec_per_frame": round(ms / 1000.0 / frames, 2)}


def apply_lut(item, lut_path, node=1):
    """LUT on a Color page node (made with the connector's generate_lut tool, which
    writes to ...\\Support\\LUT\\MCP). Tries the path as given, then relative."""
    g = item.GetNodeGraph()
    if g.SetLUT(node, lut_path):
        return True
    rel = lut_path.split("\\LUT\\")[-1] if "\\LUT\\" in lut_path else lut_path
    return g.SetLUT(node, rel)
