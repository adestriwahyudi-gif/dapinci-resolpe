# Claude Status (menu button in Workspace > Scripts). The real logic lives in
# D:\Video Kerja\Claude Build\core\status.py, so Claude can update it there without touching this file.
# If the "Claude Build" folder is ever moved, change HUB below.
import os, traceback
HUB = r"D:\Video Kerja\Claude Build"
CORE = os.path.join(HUB, "core", "status.py")
try:
    _g = dict(globals())
    _g["__file__"] = CORE
    exec(compile(open(CORE, encoding="utf-8").read(), CORE, "exec"), _g)
except Exception:
    _err = traceback.format_exc()
    print("Claude Status error:\n" + _err)
    try:
        os.makedirs(os.path.join(HUB, "logs"), exist_ok=True)
        with open(os.path.join(HUB, "logs", "stub_error.log"), "a", encoding="utf-8") as _f:
            _f.write(_err + "\n")
    except Exception:
        pass
