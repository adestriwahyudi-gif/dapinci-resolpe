# mklut_pixel.py - Color page looks for the Google Pixel 11 Pro Short (adez's rule: grade on the Color page, clean, no grain).
# Three LUTs, written to 04_Edit/lut/; pipe_pixel.grade() copies them to Resolve's LUT folder "Pixel 11 Pro":
#   PIXEL_Balance.cube      pre-clip of both colour groups: blacks just off clip, faint cool shadows, neutral whites
#   PIXEL_Utama_Finish.cube post-clip "Pixel Utama" (scenes 1-7, 12-15): soft S-curve, highlight roll-off, warm Canyon
#                           family and HiLight blue a little richer, cool shadows / warm highlights (the "Cahaya Kontak" look)
#   PIXEL_Tapi_Finish.cube  post-clip "Pixel Tapi" (scenes 8-11, the red "Tapi..." part): more contrast, reds richer,
#                           everything else calmer
# python mklut_pixel.py [outdir]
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


def band(h, c, centre, width):
    """0..1 weight of a hue family (wraps at 360), faded out for near-greys"""
    d = np.abs((h - centre + 180) % 360 - 180)
    return np.clip(1 - d / width, 0, 1) * np.clip(c * 3, 0, 1)


def rolloff(y, knee=0.9, slope=0.75):
    return np.where(y > knee, knee + (y - knee) * slope, y)


def sat(y, k):
    Y = luma(y); return Y + (y - Y) * k[:, None]


# balance (shared): blacks kept just off clip so the dark stage keeps its detail, faint cool shadows, neutral whites
x = grid()
y = tint(x, sh=(-0.002, 0.0, 0.004), mid=(0.002, 0.001, -0.002))
y = 0.010 + y * (0.990 - 0.010)
write('PIXEL_Balance.cube', 'PIXEL Balance', y)

# Utama: soft contrast, Canyon peach/orange (hue ~25) and HiLight blue (hue ~210) a little richer, the rest calm
x = grid(); y = scurve(x, 0.16, k=4.6, pivot=0.46); y = rolloff(y)
y = tint(y, sh=(-0.003, 0.001, 0.005), hi=(0.004, 0.002, -0.003))
h, c = hue(np.clip(y, 0, 1))
k = 0.97 + 0.11 * band(h, c, 25, 25) + 0.08 * band(h, c, 210, 30)
y = sat(y, k)
write('PIXEL_Utama_Finish.cube', 'PIXEL Utama Finish', y)

# Tapi: more contrast, reds richer, other hues a little calmer, blacks a touch deeper (still off clip)
x = grid(); y = scurve(x, 0.22, k=5.0, pivot=0.5); y = rolloff(y, 0.9, 0.7)
y = tint(y, sh=(0.0, -0.002, 0.002))
h, c = hue(np.clip(y, 0, 1))
k = 0.94 + 0.16 * band(h, c, 0, 22)
y = sat(y, k)
y = np.maximum(y - 0.006 * (1 - np.clip(luma(y) * 4, 0, 1)), 0.006)
write('PIXEL_Tapi_Finish.cube', 'PIXEL Tapi Finish', y)
print('ok', OUT)
