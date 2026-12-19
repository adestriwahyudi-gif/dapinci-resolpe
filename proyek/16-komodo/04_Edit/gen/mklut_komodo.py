# mklut_komodo.py - one gentle look LUT for the Color page group "Komodo Utama" (adez: grading on the Color page, clean,
# no grain): soft S-contrast, a touch more saturation, warm highlights, slightly teal shadows (Adalah.67 bright clean look).
import os
import numpy as np
N = 33
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
g = np.linspace(0, 1, N)
b, gg, r = np.meshgrid(g, g, g, indexing='ij')          # .cube order: red fastest
rgb = np.stack([r, gg, b], -1)
l = rgb @ np.array([0.2126, 0.7152, 0.0722])
# contrast S around 0.45
def s_curve(x, k=1.12, p=0.45):
    return np.where(x < p, p * (x / p) ** k, 1 - (1 - p) * ((1 - x) / (1 - p)) ** k)
lc = s_curve(l)
out = rgb + (lc - l)[..., None]
# saturation +8 %
l2 = out @ np.array([0.2126, 0.7152, 0.0722])
out = l2[..., None] + (out - l2[..., None]) * 1.08
# warm highlights, teal shadows
hi = np.clip((l2 - 0.55) / 0.45, 0, 1)[..., None]; sh = np.clip((0.4 - l2) / 0.4, 0, 1)[..., None]
out = out + hi * np.array([0.020, 0.006, -0.018]) + sh * np.array([-0.012, 0.004, 0.012])
out = np.clip(out, 0, 1)
with open(B + 'lut/Komodo_Look.cube', 'w') as f:
    f.write('TITLE "Komodo Look"\nLUT_3D_SIZE %d\n' % N)
    for v in out.reshape(-1, 3): f.write('%.6f %.6f %.6f\n' % tuple(v))
print('ok', out.shape)
