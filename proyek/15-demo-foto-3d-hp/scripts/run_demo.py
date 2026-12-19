# run_demo.py - bangun ulang kedua comp dari config_demo.json lalu (opsional) antre still cek.
# Dipakai lewat run_script_unsafe: exec(open(path).read()); hasil = jalankan(resolve, stills=True)
import json, os, sys

D = r"D:\Video Kerja\Demo Foto 3D HP"


def jalankan(resolve, stills=True, frames=(0, 40, 75, 110, 149), only=None):
    p = resolve.GetProjectManager().GetCurrentProject()
    assert p.GetName() == "Demo Foto 3D HP", p.GetName()
    g = {}
    exec(open(D + r"\scripts\build_demo.py", encoding="utf-8").read(), g)
    cfg = json.load(open(D + r"\scripts\config_demo.json"))
    tl = p.GetCurrentTimeline()
    items = tl.GetItemListInTrack("video", 1)
    res = {}
    for it, k in zip(items, ["xperia", "pixel"]):
        if only and k not in only:
            continue
        res[k] = g["build"](it.GetFusionCompByIndex(1), cfg[k])
    resolve.GetProjectManager().SaveProject()
    if stills:
        sys.path.insert(0, r"D:\Video Kerja\Claude Build\core")
        import claude_lib as L
        L.bind(resolve, root=D)
        out = os.path.join(D, r"04_Edit\render\cek")
        os.makedirs(out, exist_ok=True)
        for f in os.listdir(out):
            try: os.remove(os.path.join(out, f))
            except Exception: pass
        resolve.OpenPage("deliver")
        L.clear_render_queue()
        jobs = []
        for it, tag in zip(items, ["x", "p"]):
            for f in frames:
                jobs.append(L.still_job(it.GetStart() + f, out, "%s_%03d" % (tag, f)))
        res["render"] = p.StartRendering(jobs)
    return res
