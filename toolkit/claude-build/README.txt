CLAUDE BUILD - tombol serbaguna untuk DaVinci Resolve
=====================================================

Apa ini?
Folder pusat untuk semua tugas yang Claude siapkan di DaVinci Resolve, untuk proyek apa pun.
Di Resolve ada dua tombol di menu Workspace > Scripts:
- Claude Build  : menjalankan tugas dari Claude untuk proyek yang sedang terbuka.
- Claude Status : menampilkan dan mencatat progres render serta tugas yang masih menunggu.

Cara pakai
1. Minta sesuatu ke Claude di chat.
2. Claude menaruh file tugas di folder "tasks" di sini dan memberi tahu isinya serta berapa lama.
3. Buka proyek yang disebut Claude di Resolve, lalu klik Workspace > Scripts > Claude Build.
4. Tugas untuk proyek itu dijalankan, lalu dipindah ke tasks\done supaya tidak jalan dua kali.
5. Bilang "sudah" ke Claude. Claude membaca hasilnya dari folder logs dan folder kerja proyek.

Pengaman
- Setiap tugas menyebut nama proyeknya (baris "# PROJECT:"). Tugas hanya jalan saat proyek itu yang terbuka.
- Tugas bertanda "# PROJECT: *" boleh jalan di proyek mana pun. Ini hanya dipakai untuk hal ringan,
  misalnya cek pemasangan.
- Kalau tidak ada tugas untuk proyek yang terbuka, Claude Build hanya memberi tahu dan tidak mengubah apa pun.

Isi folder
- core\build.py      : otak tombol Claude Build
- core\status.py     : otak tombol Claude Status
- core\claude_lib.py : kumpulan perintah siap pakai untuk tugas (timeline, Fusion, render, log, dan lain-lain)
- tasks\             : tugas yang menunggu dijalankan; tasks\done berisi arsip tugas yang sudah jalan
- logs\              : catatan setiap klik (launcher.log), status.json, dan log tugas umum

Format file tugas (untuk Claude)
  # TASK: keterangan singkat dalam Bahasa Indonesia
  # PROJECT: nama proyek Resolve persis, atau *
  # ROOT: folder kerja proyek (boleh dikosongkan)
  from claude_lib import *
  ...isi tugas...
  NOTE = "kalimat tambahan untuk pesan penutup (boleh dikosongkan)"

Pembaruan
Claude bisa memperbarui atau menambah kemampuan cukup dengan mengganti file di folder core.
Tombol di menu Resolve tidak perlu diubah dan Resolve tidak perlu ditutup.
Kalau folder ini dipindah, ubah baris HUB di file "Claude Build.py" dan "Claude Status.py" di
C:\Users\NAMA\AppData\Roaming\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility

Riwayat versi
1.0 (2 Desember 2026): versi umum pertama, bisa dipakai untuk semua proyek.
