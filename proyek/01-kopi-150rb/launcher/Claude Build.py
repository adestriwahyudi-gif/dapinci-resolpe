# Claude Build launcher: runs <ROOT>\tools\run.py inside DaVinci Resolve (Workspace > Scripts > Claude Build).
# Safety (2026-12-02, adez runs it themselves): only runs when the open project is "Shorts Animasi Bisnis", and a
# finished task is moved to tools\done\ so it never runs twice. First line of run.py "# TASK: ..." = what it does.
import os, re, traceback, datetime
ROOT = r"D:\Video Kerja\Shorts Animasi Bisnis"
PROJECT = "Shorts Animasi Bisnis"
RUN = os.path.join(ROOT, "tools", "run.py")
DONE = os.path.join(ROOT, "tools", "done")
LOG = os.path.join(ROOT, "logs", "launcher.log")
os.makedirs(os.path.dirname(LOG), exist_ok=True)


def log(s):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("[%s] %s\n" % (datetime.datetime.now().isoformat(timespec="seconds"), s))


def tell(msg):
    """show a small OK window in Resolve (best effort: falls back to the console)"""
    print("Claude Build:", msg)
    try:
        b = globals().get("bmd")
        if b is None:
            import BlackmagicFusion as b
        fu = globals().get("fusion") or globals().get("fu") or resolve.Fusion()
        ui = fu.UIManager
        disp = b.UIDispatcher(ui)
        win = disp.AddWindow({"ID": "ClaudeMsg", "WindowTitle": "Claude Build", "Geometry": [520, 320, 480, 150]},
                             [ui.VGroup([ui.Label({"Text": msg, "WordWrap": True}),
                                         ui.Button({"ID": "OK", "Text": "OK"})])])

        def close(ev):
            disp.ExitLoop()
        win.On.OK.Clicked = close
        win.On.ClaudeMsg.Close = close
        win.Show()
        disp.RunLoop()
        win.Hide()
    except Exception:
        log("dialog failed: " + traceback.format_exc().strip().splitlines()[-1])


proj = None
try:
    proj = resolve.GetProjectManager().GetCurrentProject()
except Exception:
    pass
name = proj.GetName() if proj else None
if name != PROJECT:
    log("SKIP: open project is %r, not %r" % (name, PROJECT))
    tell('Claude Build tidak dijalankan. Buka dulu proyek "%s", lalu jalankan lagi. Proyek yang terbuka sekarang: %s.'
         % (PROJECT, name or "tidak ada"))
elif not os.path.exists(RUN):
    log("SKIP: no tools\\run.py (no new task)")
    tell("Belum ada tugas baru dari Claude. Minta dulu di chat, nanti filenya dikirim ke PC ini.")
else:
    src = open(RUN, encoding="utf-8").read()
    m = re.match(r"\s*#\s*TASK:\s*(.+)", src)
    task = m.group(1).strip() if m else "(tanpa keterangan)"
    log("START " + task)
    try:
        g = dict(globals())
        g["__file__"] = RUN
        g["ROOT"] = ROOT
        exec(compile(src, RUN, "exec"), g)
        status = "OK"
    except Exception:
        status = "ERROR\n" + traceback.format_exc()
    try:
        os.makedirs(DONE, exist_ok=True)
        os.replace(RUN, os.path.join(DONE, "run_%s.py" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")))
    except Exception:
        status += "\n(run.py not moved: %s)" % traceback.format_exc().strip().splitlines()[-1]
    log("END %s: %s" % (task, status))
    print("Claude Build:", status[:800])
