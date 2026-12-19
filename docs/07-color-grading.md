# 07 · Color grading untuk Short

## Prinsip
- Grading selalu di **halaman Color**, bukan di Fusion. Node rapi dan dinamai (label diisi manual, API tidak punya SetNodeLabel).
- Gambar **bersih dan tajam**; grain sangat tipis atau tidak sama sekali.
- Pakai **Color Group** per mood, supaya satu perubahan berlaku ke semua adegan sejenis.

## Struktur yang dipakai di proyek
| Video | Group | Pre-clip | Post-clip |
|---|---|---|---|
| Poco M3 | POCO Panggung | POCO_Panggung_Balance | POCO_Panggung_Finish |
| Pixel 11 Pro | Pixel Utama (1-7, 12-15), Pixel Tapi (8-11) | PIXEL_Balance | PIXEL_Utama_Finish / PIXEL_Tapi_Finish |
| Oppo A57 | Oppo Utama, Oppo Minus (11-12) | OPPO_Balance | OPPO_Utama_Finish / OPPO_Minus_Finish |
| Komodo | Komodo Utama | – | Komodo_Look |
| Cinema shots | node 1 | – | LUT hangat / garnet per shot |

LUT .cube dibuat oleh `mklut_*.py` (ada di setiap folder proyek), disalin ke `C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\LUT\<Nama Video>\`, lalu `project.RefreshLUTList()`.

Bagian "Tapi..." (sisi minus produk) diberi grade lebih gelap/merah tua, bagian reveal kembali cerah.

## Pipeline film look (kalau dibutuhkan)
Koreksi per klip -> LUT film (mis. Kodak 2383) di 50-70% (Key Output Gain) -> grain 8-15% (untuk konten ini: minimal) -> blur < 1 px. Film Look Creator untuk halation/bloom. LUT penuh di footage AI menghancurkan shadow. Grade satu klip hero, ekspor .cube, terapkan ke sisanya dengan kekuatan lebih rendah.

## Look per gaya
- Panggung produk: palet warna produk + hitam, satu aksen; reveal dari gelap dengan rim light.
- Explainer "kenapa": navy + biru blueprint, kontras sedang, teks putih.
- Hewan (Adalah.67): teal cerah, bersih, tanpa grain.
- Hangat sinematik (Pixel XL): tint peach Multiply, halo, sheen lantai.
