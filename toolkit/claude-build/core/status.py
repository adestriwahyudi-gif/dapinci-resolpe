# Claude Status core: writes <HUB>\logs\status.json (open project, page, timelines, render queue with progress,
# pending tasks) so Claude can follow a render without screenshots, and shows a short summary. Works in any project.
import os, sys, glob, json, time, importlib, traceback

HUB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(HUB, "core")
LOGS = os.path.join(HUB, "logs")
os.makedirs(LOGS, exist_ok=True)
if CORE not in sys.path:
    sys.path.insert(0, CORE)
import claude_lib
claude_lib = importlib.reload(claude_lib)


def collect():
    res = globals().get("resolve")
    claude_lib.bind(res, HUB, fusion=globals().get("fusion") or globals().get("fu"), bmd=globals().get("bmd"))
    out = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "lib": claude_lib.VERSION}
    try:
        out["resolve_version"] = res.GetVersionString()
        out["page"] = res.GetCurrentPage()
        proj = res.GetProjectManager().GetCurrentProject()
        out["project"] = proj.GetName() if proj else None
        if proj:
            out["rendering"] = bool(proj.IsRenderingInProgress())
            jobs = []
            for j in proj.GetRenderJobList() or []:
                jid = j.get("JobId")
                st = proj.GetRenderJobStatus(jid) or {}
                jobs.append({"id": jid, "file": j.get("OutputFilename"), "dir": j.get("TargetDir"),
                             "timeline": j.get("TimelineName"), "in": j.get("MarkIn"), "out": j.get("MarkOut"),
                             "status": st.get("JobStatus"), "percent": st.get("CompletionPercentage"),
                             "eta_ms": st.get("EstimatedTimeRemainingInMs"), "error": st.get("Error")})
            out["render_jobs"] = jobs
            tl = proj.GetCurrentTimeline()
            out["timeline"] = tl.GetName() if tl else None
            out["timelines"] = [proj.GetTimelineByIndex(i).GetName() for i in range(1, (proj.GetTimelineCount() or 0) + 1)]
    except Exception:
        out["error"] = traceback.format_exc()
    pend = []
    for p in sorted(glob.glob(os.path.join(HUB, "tasks", "*.py"))):
        try:
            h = claude_lib.task_header(p)
            pend.append({"file": os.path.basename(p), "task": h["task"], "project": h["project"]})
        except Exception:
            pend.append({"file": os.path.basename(p), "task": None, "project": None})
    out["pending_tasks"] = pend
    with open(os.path.join(LOGS, "status.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, default=str)
    return out


def summary(out):
    lines = ["Proyek: %s" % (out.get("project") or "tidak ada")]
    jobs = out.get("render_jobs") or []
    active = [j for j in jobs if j.get("status") not in ("Complete", "Cancelled", "Failed")]
    if out.get("rendering") and active:
        j = active[0]
        eta = j.get("eta_ms")
        lines.append("Render berjalan: %s%% %s" % (j.get("percent"), ("(sisa sekitar %d menit)" % max(1, round(eta / 60000.0))) if eta else ""))
    elif jobs:
        lines.append("Render: %d dari %d selesai" % (sum(1 for j in jobs if j.get("status") == "Complete"), len(jobs)))
    else:
        lines.append("Tidak ada antrean render")
    n = len(out.get("pending_tasks") or [])
    lines.append("Tugas Claude yang menunggu: %d" % n)
    if out.get("error"):
        lines.append("Ada error saat membaca status, detailnya di logs\\status.json")
    return "\n".join(lines)


claude_lib.tell(summary(collect()), title="Claude Status")
