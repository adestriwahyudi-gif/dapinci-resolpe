# Toolkit

| Folder | Isi | Dokumen |
|---|---|---|
| `fusion-kit/` | generator comp Fusion dari Python (versi terbaru Des 2026) + helper shot sinematik | [05-alur-produksi-short](../docs/05-alur-produksi-short.md), [06-fusion-3d-dan-sinematik](../docs/06-fusion-3d-dan-sinematik.md) |
| `fusion-kit/arsip-v4/` | pipeline v4 (Nothing, Minimal, TriFold, Vivo, Poco) | |
| `claude-build/` | hub tombol "Claude Build" / "Claude Status" di menu Workspace > Scripts | [04-otomasi-resolve-claude](../docs/04-otomasi-resolve-claude.md) |
| `transisi-smooth/` | paket 18 transisi Fusion (.drfx siap instal) + generator | [17-transisi-fusion-drfx](../docs/17-transisi-fusion-drfx.md) |
| `efek-davinci/` | judul Follower, speed ramp, topeng pena, potongan tokoh, pelacak bidang, preset judul, alat cek render | [19-teknik-editing-dari-44-tutorial](../docs/19-teknik-editing-dari-44-tutorial.md) |
| `pustaka-audio/` | pembuat ulang Pustaka Audio (Mixkit, Freesound CC0) | [12-aset-lisensi-dan-pustaka](../docs/12-aset-lisensi-dan-pustaka.md) |
| `pustaka-footage/` | pembuat ulang Pustaka Footage (95 klip Mixkit) + daftar lisensi | sama |
| `audit-node/` | analisa dan pelangsingan comp Fusion (bake statis ke PNG) | [06-fusion-3d-dan-sinematik](../docs/06-fusion-3d-dan-sinematik.md) |

## fusion-kit
| File | Fungsi |
|---|---|
| `fgen.py` | penulis file .comp: tool, input, ekspresi (`Expr` aman dari komentar Lua), animasi, group per aset, pemecahan comp > 150 frame |
| `common.py` | kelas Scene: stage, loader, kamera, label, pop/ease |
| `k2d.py`, `k3d.py` | blok 2D (kartu, bar, badge, teks) dan 3D (HP, plane, mirror/refleksi, kamera) |
| `tx.py` | pembuat tekstur (Pillow): chip, badge, kartu, teks |
| `vo_align.py` | perkiraan waktu kata dari VO + jeda (silencedetect) |
| `mkfinal.py` | render final: video copy + loudnorm 2-pass -14 LUFS (`FINAL_DST`, `FINAL_LIMIT`) |
| `mklisensi.py` | daftar lisensi aset untuk deskripsi YouTube |
| `cs_fusion.py` | helper shot sinematik lewat MCP (create_shot, orbit, push_in, render_stills, queue_render) |

Jalur di skrip memakai placeholder `D:/Video Kerja`. Font Windows dibaca dari `C:/Users/NAMA/AppData/Local/Microsoft/Windows/Fonts/` (ganti NAMA).
