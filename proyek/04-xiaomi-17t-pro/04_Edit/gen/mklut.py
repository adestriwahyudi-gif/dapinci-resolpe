# mklut.py - LUTs for the Color page grade (standing rule from adez 2026-12-04: grade on the Color page, not in Fusion). Xiaomi 17T Pro copy.
# The film look that used to be a FileLUT inside every Fusion comp (Kodak 2383 at 55 %) moves to the Color page:
#   XM_Film_Look_2383_55.cube  = Rec709 Kodak 2383 D65 blended 55 % with identity (same look adez approved)
#   XM_Finish_Clean_Pop.cube   = gentle S-contrast around the mids + vibrance, black/white points kept (captions stay white)
import os, numpy as np
SRC = 'C:/ProgramData/Blackmagic Design/DaVinci Resolve/Support/LUT/Film Looks/Rec709 Kodak 2383 D65.cube'
DST = 'C:/ProgramData/Blackmagic Design/DaVinci Resolve/Support/LUT/Xiaomi 17T Pro/'
os.makedirs(DST, exist_ok=True)


def read_cube(p):
    n, rows = None, []
    for ln in open(p, encoding='utf-8', errors='ignore'):
        t = ln.strip()
        if not t or t.startswith('#'): continue
        if t.startswith('LUT_3D_SIZE'): n = int(t.split()[1]); continue
        if t[0].isalpha(): continue
        rows.append([float(v) for v in t.split()[:3]])
    return n, np.array(rows, np.float32)


def write_cube(p, title, n, rgb):
    with open(p, 'w', encoding='utf-8') as f:
        f.write('# %s\nTITLE "%s"\nLUT_3D_SIZE %d\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n' % (title, title, n))
        for r in np.clip(rgb, 0, 1): f.write('%.6f %.6f %.6f\n' % tuple(r))


n, lut = read_cube(SRC)
g = np.linspace(0, 1, n, dtype=np.float32)
b_, g_, r_ = np.meshgrid(g, g, g, indexing='ij')                 # .cube order: red changes fastest
ident = np.stack([r_.ravel(), g_.ravel(), b_.ravel()], -1)
write_cube(DST + 'XM_Film_Look_2383_55.cube', 'XM Film Look 2383 55%', n, ident * 0.45 + lut * 0.55)

N = 33; g = np.linspace(0, 1, N, dtype=np.float32); b_, g_, r_ = np.meshgrid(g, g, g, indexing='ij')
x = np.stack([r_.ravel(), g_.ravel(), b_.ravel()], -1)
k = 5.0; s0, s1 = 1 / (1 + np.exp(k * 0.5)), 1 / (1 + np.exp(-k * 0.5))
sig = (1 / (1 + np.exp(-k * (x - 0.5))) - s0) / (s1 - s0)
y = x * 0.78 + sig * 0.22                                           # 22 % S-curve, 0 -> 0 and 1 -> 1
Y = (y * np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
sat = (y.max(-1, keepdims=True) - y.min(-1, keepdims=True))
vib = 1 + 0.12 * (1 - np.clip(sat * 1.6, 0, 1))                     # vibrance: lifts muted colours more than strong ones
y = Y + (y - Y) * vib
write_cube(DST + 'XM_Finish_Clean_Pop.cube', 'XM Finish Clean Pop', N, y)
print(os.listdir(DST))
