# mklut_poco.py - Color page look "Panggung Kuning-Hitam" for the POCO M3 Short (adez's rule: grade on the Color page).
# Two LUTs for the colour group (pre-clip = balance, post-clip = finish), written to 04_Edit/lut/; pipe_poco.grade()
# copies them to Resolve's LUT folder "Poco M3". python mklut_poco.py [outdir]
import os, sys
import numpy as np
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lut')
N = 33


def grid():
    g = np.linspace(0, 1, N, dtype=np.float32); b_, g_, r_ = np.meshgrid(g, g, g, indexing='ij')   # red fastest
    return np.stack([r_.ravel(), g_.ravel(), b_.ravel()], -1)


def write(name, title, rgb):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write('# %s\nTITLE "%s"\nLUT_3D_SIZE %d\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n' % (title, title, N))
        for r in np.clip(rgb, 0, 1): f.write('%.6f %.6f %.6f\n' % tuple(r))


def luma(x): return (x * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)


def scurve(x, amount, k=5.0, pivot=0.5):
    s0, s1 = 1 / (1 + np.exp(k * pivot)), 1 / (1 + np.exp(-k * (1 - pivot)))
    sig = (1 / (1 + np.exp(-k * (x - pivot))) - s0) / (s1 - s0)
    return x * (1 - amount) + sig * amount


def tint(x, sh=(0, 0, 0), mid=(0, 0, 0), hi=(0, 0, 0)):
    Y = luma(x); ws = np.clip(1 - Y * 2.2, 0, 1); wh = np.clip((Y - 0.55) * 2.2, 0, 1); wm = 1 - ws - wh
    return x + ws * np.array(sh, np.float32) + wm * np.array(mid, np.float32) + wh * np.array(hi, np.float32)


def hue(x):
    r, g, b = x[:, 0], x[:, 1], x[:, 2]; mx = x.max(-1); mn = x.min(-1); d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, mx - mn


# balance: blacks kept just off clip (the dark stage keeps its halftone dots), faint cool shadows, a touch of warmth in
# the mids (POCO yellow), neutral whites
x = grid()
y = tint(x, sh=(-0.002, 0.0, 0.004), mid=(0.004, 0.002, -0.004), hi=(0.0, 0.0, 0.0))
y = 0.012 + y * (0.988 - 0.012)
write('POCO_Panggung_Balance.cube', 'POCO Panggung Balance', y)
# finish: gentle S-curve with a soft highlight roll-off, the yellow family a little richer, everything else calmer
x = grid(); y = scurve(x, 0.18, k=4.8, pivot=0.47)
y = np.where(y > 0.88, 0.88 + (y - 0.88) * 0.8, y)
h, c = hue(np.clip(y, 0, 1))
yel = np.clip(1 - np.abs(h - 48) / 22.0, 0, 1) * np.clip(c * 3, 0, 1)
Y = luma(y); k = (0.97 + 0.09 * yel)[:, None]
y = Y + (y - Y) * k
write('POCO_Panggung_Finish.cube', 'POCO Panggung Finish', y)
print('ok', OUT)
