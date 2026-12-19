# mklut4.py - Color page LUTs for the 4-video job (adez's rule: grade on the Color page, not in Fusion).
# One look per video, two LUTs each (pre-clip = balance/tone of the style, post-clip = finish), all in
# Support/LUT/4 Video HP Desember 2026/. python mklut4.py  (writes all of them; safe to re-run)
import os
import numpy as np
DST = 'C:/ProgramData/Blackmagic Design/DaVinci Resolve/Support/LUT/4 Video HP Desember 2026/'
N = 33


def grid():
    g = np.linspace(0, 1, N, dtype=np.float32); b_, g_, r_ = np.meshgrid(g, g, g, indexing='ij')   # red fastest
    return np.stack([r_.ravel(), g_.ravel(), b_.ravel()], -1)


def write(name, title, rgb):
    os.makedirs(DST, exist_ok=True)
    with open(DST + name, 'w', encoding='utf-8') as f:
        f.write('# %s\nTITLE "%s"\nLUT_3D_SIZE %d\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n' % (title, title, N))
        for r in np.clip(rgb, 0, 1): f.write('%.6f %.6f %.6f\n' % tuple(r))


def luma(x):
    return (x * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)


def scurve(x, amount, k=5.0, pivot=0.5):
    s0, s1 = 1 / (1 + np.exp(k * pivot)), 1 / (1 + np.exp(-k * (1 - pivot)))
    sig = (1 / (1 + np.exp(-k * (x - pivot))) - s0) / (s1 - s0)
    return x * (1 - amount) + sig * amount


def sat(x, s, vib=0.0):
    Y = luma(x); c = x.max(-1, keepdims=True) - x.min(-1, keepdims=True)
    k = s * (1 + vib * (1 - np.clip(c * 1.6, 0, 1)))
    return Y + (x - Y) * k


def tint(x, sh=(0, 0, 0), mid=(0, 0, 0), hi=(0, 0, 0)):
    """lift/gamma/gain style colour offsets weighted by luminance zones"""
    Y = luma(x)
    ws = np.clip(1 - Y * 2.2, 0, 1); wh = np.clip((Y - 0.55) * 2.2, 0, 1); wm = 1 - ws - wh
    return x + ws * np.array(sh, np.float32) + wm * np.array(mid, np.float32) + wh * np.array(hi, np.float32)


def levels(x, black=0.0, white=1.0):
    return black + x * (white - black)


def minimal():
    # e-ink paper: ink never pure black (paper print), warm paper whites, a little calmer saturation except the orange
    x = grid()
    y = tint(x, sh=(0.006, 0.004, 0.0), mid=(0.008, 0.004, -0.006), hi=(0.006, 0.003, -0.008))
    y = levels(y, 0.025, 0.985)
    write('MP_EInk_Paper_Balance.cube', 'MP E-Ink Paper Balance', y)
    x = grid()
    y = sat(scurve(x, 0.16), 0.94, vib=0.0)
    write('MP_EInk_Finish.cube', 'MP E-Ink Finish', y)


def nothing():
    # Glyph dot matrix: true-black stage kept just off clip (dot grid stays visible), faint cool shadows, neutral whites;
    # finish = crisp contrast, everything but the red accent pulled toward monochrome, red kept saturated
    x = grid()
    y = tint(x, sh=(-0.002, 0.0, 0.004), mid=(0.0, 0.0, 0.002), hi=(0.0, 0.0, 0.0))
    y = levels(y, 0.012, 0.988)
    write('NP_Glyph_Balance.cube', 'NP Glyph Balance', y)
    x = grid()
    red = np.clip((x[:, :1] - np.maximum(x[:, 1:2], x[:, 2:3])) * 3.0, 0, 1)
    y = scurve(x, 0.2)
    Y = luma(y); y = Y + (y - Y) * (0.82 * (1 - red) + 1.06 * red)
    write('NP_Glyph_Finish.cube', 'NP Glyph Finish', y)


def trifold():
    """Video 3 "Lipatan Premium": deep navy shadows, clean silver mids, a touch of champagne in the highlights (pre);
    gentle filmic S-curve with soft highlight roll-off, blues held back a little, gold/skin kept (post)"""
    x = grid(); y = tint(x, sh=(-0.004, 0.0, 0.010), mid=(0.0, 0.0, 0.003), hi=(0.010, 0.006, -0.004)); y = levels(y, 0.010, 0.985)
    write('TF_Navy_Silver_Balance.cube', 'TF Navy Silver Balance', y)
    x = grid(); y = scurve(x, 0.22, k=4.6, pivot=0.46)
    y = np.where(y > 0.85, 0.85 + (y - 0.85) * 0.75, y)
    Y = luma(y); blue = np.clip((y[:, 2:3] - np.maximum(y[:, :1], y[:, 1:2])) * 2.5, 0, 1)
    warm = np.clip((y[:, :1] - y[:, 2:3]) * 2.0, 0, 1)
    y = Y + (y - Y) * (0.96 - 0.10 * blue + 0.06 * warm)
    write('TF_Premium_Finish.cube', 'TF Premium Finish', y)


def vivo():
    """Video 4 "Viewfinder ZEISS": warm golden-hour balance, charcoal shadows lifted a hair toward brown, creamy highlights
    (pre); filmic S-curve with a soft shoulder, warm amber/skin kept rich, the blue T* coating accent kept clean, other
    greens/cyans calmed (post). No grain (adez: grade only on the Color page)."""
    x = grid(); y = tint(x, sh=(0.006, 0.002, -0.004), mid=(0.006, 0.002, -0.006), hi=(0.010, 0.004, -0.010)); y = levels(y, 0.012, 0.98)
    write('VX_Golden_Hour_Balance.cube', 'VX Golden Hour Balance', y)
    x = grid(); y = scurve(x, 0.24, k=4.8, pivot=0.45)
    y = np.where(y > 0.86, 0.86 + (y - 0.86) * 0.7, y)
    Y = luma(y)
    warm = np.clip((y[:, :1] - y[:, 2:3]) * 2.0, 0, 1)
    blue = np.clip((y[:, 2:3] - np.maximum(y[:, :1], y[:, 1:2])) * 2.5, 0, 1)
    green = np.clip((y[:, 1:2] - np.maximum(y[:, :1], y[:, 2:3])) * 3.0, 0, 1)
    y = Y + (y - Y) * (0.97 + 0.07 * warm + 0.02 * blue - 0.18 * green)
    write('VX_Viewfinder_Finish.cube', 'VX Viewfinder Finish', y)


if __name__ == '__main__':
    minimal(); nothing(); trifold(); vivo()
    print(sorted(os.listdir(DST)))
