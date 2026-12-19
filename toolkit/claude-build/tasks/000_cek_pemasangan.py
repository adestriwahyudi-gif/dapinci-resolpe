# TASK: Cek pemasangan Claude Build (hanya membaca info, tidak mengubah apa pun)
# PROJECT: *
from claude_lib import *
setup_log("cek_pemasangan")
info = {"lib": VERSION, "resolve": resolve.GetVersionString(), "project": PROJECT, "page": resolve.GetCurrentPage(),
        "root": ROOT}
log("cek pemasangan:", info)
write_json("cek_pemasangan.json", info)
NOTE = "Semua bagian terhubung. Resolve %s, pustaka Claude versi %s." % (info["resolve"], VERSION)
