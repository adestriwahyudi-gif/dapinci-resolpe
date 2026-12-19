# STATUS: dump render-queue progress + timelines to logs/status.json (run via Workspace > Scripts > Claude Status)
import os, json, time, traceback

ROOT = globals().get("ROOT", r"D:\Video Kerja\Shorts Animasi Bisnis")
OUT = os.path.join(ROOT, "logs", "status.json")
res = resolve
out = {"time": time.ctime()}
try:
    pm = res.GetProjectManager()
    proj = pm.GetCurrentProject()
    out["project"] = proj.GetName() if proj else None
    out["page"] = res.GetCurrentPage()
    if proj:
        out["rendering"] = proj.IsRenderingInProgress()
        jobs = []
        for j in proj.GetRenderJobList() or []:
            jid = j.get("JobId")
            jobs.append({"id": jid, "name": j.get("OutputFilename"), "in": j.get("MarkIn"), "out": j.get("MarkOut"),
                         "status": proj.GetRenderJobStatus(jid)})
        out["jobs"] = jobs
        tl = proj.GetCurrentTimeline()
        out["timeline"] = tl.GetName() if tl else None
        out["timelines"] = [proj.GetTimelineByIndex(i).GetName() for i in range(1, (proj.GetTimelineCount() or 0) + 1)]
except Exception:
    out["error"] = traceback.format_exc()
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, default=str)
