# Claude Build core. The small "Claude Build" script in Resolve (Workspace > Scripts) only exec()s this file, so the
# logic can be updated in <HUB>\core without touching Resolve's scripts folder again.
#
# A task is a .py file in <HUB>\tasks\ that starts with:
#   # TASK: what it does (Indonesian, shown to the user)
#   # PROJECT: the exact Resolve project name it is meant for, or * for any project
#   # ROOT: work folder for its files and logs (optional, default <HUB>)
# On a click, the tasks for the open project (or *) run in file-name order and each one is moved to tasks\done\
# afterwards. Tasks for other projects are left alone. A task may set NOTE = "..." to add a line to the final
# message. Every click is logged in <HUB>\logs\launcher.log.
import os, sys, glob, importlib, traceback, datetime

HUB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(HUB, "core")
TASKS = os.path.join(HUB, "tasks")
DONE = os.path.join(TASKS, "done")
LOGS = os.path.join(HUB, "logs")
for _d in (TASKS, DONE, LOGS):
    os.makedirs(_d, exist_ok=True)
if CORE not in sys.path:
    sys.path.insert(0, CORE)
import claude_lib
claude_lib = importlib.reload(claude_lib)   # pick up library updates without restarting Resolve


def hub_log(s):
    with open(os.path.join(LOGS, "launcher.log"), "a", encoding="utf-8") as f:
        f.write("[%s] %s\n" % (datetime.datetime.now().isoformat(timespec="seconds"), s))


def run_tasks():
    res = globals().get("resolve")
    fu = globals().get("fusion") or globals().get("fu")
    bm = globals().get("bmd")
    claude_lib.bind(res, HUB, fusion=fu, bmd=bm)
    proj = None
    try:
        proj = res.GetProjectManager().GetCurrentProject()
    except Exception:
        pass
    pname = proj.GetName() if proj else None
    tasks = []
    for p in sorted(glob.glob(os.path.join(TASKS, "*.py"))):
        try:
            tasks.append((p, claude_lib.task_header(p)))
        except Exception:
            hub_log("unreadable task " + p)
    mine = [(p, h) for p, h in tasks if h["project"] in ("*", pname)]
    others = sorted({h["project"] or "(tanpa PROJECT)" for p, h in tasks if h["project"] not in ("*", pname)})
    hub_log("click: project=%r tasks=%d for_this_project=%d lib=%s" % (pname, len(tasks), len(mine), claude_lib.VERSION))
    if not mine:
        if others:
            claude_lib.tell("Belum ada tugas untuk proyek yang terbuka (%s).\nAda tugas untuk proyek: %s.\n"
                            "Buka proyek itu dulu, lalu klik Claude Build lagi." % (pname or "tidak ada", ", ".join(others)))
        else:
            claude_lib.tell("Belum ada tugas baru dari Claude. Minta dulu di chat, nanti filenya dikirim ke PC ini.")
        return
    lines = []
    for p, h in mine:
        name = os.path.basename(p)
        task = h["task"] or name
        root = h["root"] or HUB
        hub_log("START %s | %s | root=%s" % (name, task, root))
        claude_lib.bind(res, root, fusion=fu, bmd=bm)
        g = dict(globals())
        g.update({"__name__": "__claude_task__", "__file__": p, "resolve": res, "fusion": fu, "fu": fu, "bmd": bm,
                  "ROOT": root, "HUB": HUB, "PROJECT": pname, "TASK": task, "NOTE": None})
        try:
            exec(compile(open(p, encoding="utf-8").read(), p, "exec"), g)
            status = "OK"
        except Exception:
            status = "ERROR\n" + traceback.format_exc()
        try:
            os.replace(p, os.path.join(DONE, "%s_%s" % (datetime.datetime.now().strftime("%Y%m%d_%H%M%S"), name)))
        except Exception:
            status += "\n(task not moved: %s)" % traceback.format_exc().strip().splitlines()[-1]
        hub_log("END %s: %s" % (name, status))
        line = "%s: %s" % (task, "berhasil dijalankan" if status == "OK" else "GAGAL, detailnya ada di Claude Build\\logs\\launcher.log")
        if g.get("NOTE"):
            line += "\n   " + str(g["NOTE"])
        lines.append(line)
    claude_lib.tell("Claude Build menjalankan %d tugas:\n%s" % (len(lines), "\n".join(lines)))


run_tasks()
