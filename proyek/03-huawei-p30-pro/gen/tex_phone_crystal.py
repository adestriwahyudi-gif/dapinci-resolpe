# tex_phone_crystal.py - anonymous phone back recoloured to the real P30 Pro "Breathing Crystal" gradient
# (adez 2026-12-04: "warna biru dari aset ini", aset/produk/p30pro_breathing_crystal_scan_pd.jpg = aset/_kandidat/k05.jpg).
# Only the colour is sampled (row medians, so no logo/sticker detail); shading and reflections come from phone_back_anon.png.
import numpy as np, cv2
from PIL import Image
from gfx import T, R
ref = np.array(Image.open(R + 'aset/produk/p30pro_breathing_crystal_scan_pd.jpg').convert('RGB')).astype(np.float32) / 255
y0, y1 = 70, 1950                                          # glass body rows in the scan
rows = ref[y0:y1]
centre = np.median(rows[:, 250:650], axis=1)               # robust to the printed text / stickers
edge = np.median(np.concatenate([rows[:, 40:100], rows[:, 790:850]], axis=1), axis=1)
centre = cv2.GaussianBlur(centre[:, None, :], (1, 0), sigmaX=1, sigmaY=25)[:, 0]
edge = cv2.GaussianBlur(edge[:, None, :], (1, 0), sigmaX=1, sigmaY=25)[:, 0]
src = np.array(Image.open(T + 'phone_back_anon.png').convert('RGBA')).astype(np.float32) / 255
H, W = src.shape[:2]
yi = np.clip((np.arange(H) / (H - 1) * (len(centre) - 1)).astype(int), 0, len(centre) - 1)
u = np.abs(np.arange(W) / (W - 1) - 0.5) * 2
w = np.clip((u - 0.55) / 0.4, 0, 1); w = (w * w * (3 - 2 * w))[None, :, None]
col = centre[yi][:, None, :] * (1 - w) + edge[yi][:, None, :] * w
Y = 0.2126 * src[..., 0] + 0.7152 * src[..., 1] + 0.0722 * src[..., 2]
k = (Y / 0.25)[..., None]
rgb = col * np.clip(k, 0, 1)
hi = np.clip((k - 1) / 2.0, 0, 1)
rgb = rgb * (1 - hi) + np.clip(col * 0.6 + 0.45, 0, 1) * hi
out = np.dstack([np.clip(rgb, 0, 1), src[..., 3:4]])
Image.fromarray((out * 255).astype(np.uint8), 'RGBA').save(T + 'phone_back_crystal.png')
bg = Image.new('RGBA', (W, H), (25, 25, 60, 255)); bg.alpha_composite(Image.open(T + 'phone_back_crystal.png'))
ref_s = Image.open(R + 'aset/produk/p30pro_breathing_crystal_scan_pd.jpg').convert('RGB').resize((W // 3, H // 3))
sheet = Image.new('RGB', (2 * W // 3 + 20, H // 3), (0, 0, 0)); sheet.paste(bg.convert('RGB').resize((W // 3, H // 3)), (0, 0)); sheet.paste(ref_s, (W // 3 + 20, 0))
sheet.save('C:/Users/NAMA/AppData/Local/Temp/scratchpad/crystal.jpg')
