# tex_phone_blue.py - bright light-blue version of the anonymous phone back (adez 2026-12-04: "ganti warna hp dengan biru muda cerah")
# keeps the photo's shading/reflections: body luminance -> light blue, highlights roll off to white, camera glass stays dark.
import numpy as np
from PIL import Image
from gfx import T
a = np.array(Image.open(T + 'phone_back_anon.png').convert('RGBA')).astype(np.float32) / 255
Y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
k = Y / 0.24                                              # body median -> 1
H, W = Y.shape
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
g = (1 - 0.18 * (yy / H) - 0.08 * (xx / W))[..., None]    # slightly lighter towards the top-left, like the glass gradient
base = np.array([0.38, 0.78, 1.0], np.float32)            # biru muda cerah
rgb = base * np.clip(k, 0, 1)[..., None] * g
hi = np.clip((k - 1) / 2.0, 0, 1)[..., None]               # reflections above the body level -> towards white
rgb = rgb * (1 - hi) + np.clip(base * 1.25 + 0.35, 0, 1) * hi
out = np.dstack([np.clip(rgb, 0, 1), a[..., 3:4]])
Image.fromarray((out * 255).astype(np.uint8), 'RGBA').save(T + 'phone_back_blue.png')
bg = Image.new('RGBA', (W, H), (25, 25, 60, 255)); bg.alpha_composite(Image.open(T + 'phone_back_blue.png'))
bg.convert('RGB').resize((W // 3, H // 3)).save('C:/Users/NAMA/AppData/Local/Temp/scratchpad/blue.jpg')
