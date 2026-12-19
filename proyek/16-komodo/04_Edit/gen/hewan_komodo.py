# hewan_komodo.py - animal cut-out definitions for the Komodo Short + rig pieces (Pillow).
# Coordinates are in the cut-out PNG pixels (03_potong/<name>.png, made by rembg isnet in the cloud).
#   eyes: [(x, y, diameter_px)]  cartoon eye centres (on the real eye) and size
#   rig : {'kepala': (seam_x, pivot, ylimit), 'ekor': (seam_x, pivot)} -> tex/h_<name>_{badan,kepala,ekor}.png
#   feet: y of the ground contact (shadow), scale: texture downscale factor written into tex/
import os, sys
from PIL import Image, ImageChops
import numpy as np
G = os.path.dirname(os.path.abspath(__file__)) + '/'
B = os.path.dirname(G.rstrip('/')) + '/'
SRC = B + '03_potong/'; TEX = B + 'tex/'

H = {
    'komodo_jalan': {'eyes': [(2354, 70, 78)], 'feet': 760, 'max': 2000,
                     'rig': {'kepala': (2080, (2080, 230), 430), 'ekor': (1000, (1000, 420))}},
    'komodo_jalan_lidah': {'eyes': [(2615, 246, 70)], 'feet': 640, 'max': 2000,
                           'rig': {'kepala': (2330, (2330, 300), 520), 'ekor': (1050, (1060, 300))}},
    'komodo_mulut': {'eyes': [(2192, 168, 80)], 'feet': 1480, 'max': 2200},
    'komodo_kepala': {'eyes': [(985, 482, 170)], 'feet': 2000, 'max': 2200},
    'komodo_rebahan': {'eyes': [(2200, 237, 78)], 'feet': 1560, 'max': 2200},
    'komodo_berdiri': {'eyes': [(973, 81, 50)], 'feet': 1075, 'max': 1428},
    'komodo_depan': {'eyes': [(1725, 630, 95)], 'feet': 1947, 'max': 2200},
    'komodo_depan2': {'eyes': [(355, 466, 44), (533, 468, 44)], 'feet': 940, 'max': 1556},
    'kerbau_rumput': {'eyes': [(1120, 1090, 60)], 'feet': 1570, 'max': 1400},
    'rusa_samping': {'eyes': [(148, 364, 24), (232, 364, 24)], 'feet': 1074, 'max': 986},
    'tengkorak2': {'eyes': [], 'feet': 1650, 'max': 2000},
    'buaya': {'eyes': [(2025, 141, 40)], 'feet': 680, 'max': 2396},
}


def pad_of(name):
    """empty margin (source px) around rigged cut-outs so a rotated head / tail never leaves its canvas"""
    return 140 if 'rig' in H[name] else 0


def scale_of(name):
    im = Image.open(SRC + name + '.png'); return min(1.0, H[name]['max'] / float(im.width))


def ramp(n, a, b):
    """1-D ramp 0 below a, 1 above b"""
    x = np.arange(n, dtype=np.float32)
    return np.clip((x - a) / max(b - a, 1), 0, 1)


def clean(name, im):
    if name == 'komodo_jalan':          # sand stuck to the tail tip
        a = np.array(im); box = a[570:700, 330:540]
        lum = box[..., :3].mean(axis=2); box[..., 3][lum > 140] = 0; a[570:700, 330:540] = box
        im = Image.fromarray(a)
    return im


def build(name):
    d = H[name]; im = clean(name, Image.open(SRC + name + '.png').convert('RGBA'))
    s = scale_of(name)
    out = {}
    if 'rig' in d:
        a = np.array(im).astype(np.float32); Wd, Hd = im.size
        alpha = a[..., 3] / 255.0
        hk = d['rig']['kepala']; ek = d['rig']['ekor']
        X = ramp(Wd, hk[0] - 45, hk[0] + 45)[None, :]; Yl = 1 - ramp(Hd, hk[2] - 40, hk[2] + 40)[:, None]
        head = np.clip(X * Yl, 0, 1)
        T = 1 - ramp(Wd, ek[0] - 45, ek[0] + 45)[None, :] * np.ones((Hd, 1))
        tail = np.clip(T, 0, 1)
        # body keeps a little overlap under both pieces so no gap opens when they rotate
        body = 1 - np.clip(ramp(Wd, hk[0] + 10, hk[0] + 70)[None, :] * Yl, 0, 1)
        body = body * (1 - (1 - ramp(Wd, ek[0] - 70, ek[0] - 10)[None, :] * np.ones((Hd, 1))))
        for part, m in (('badan', body), ('kepala', head), ('ekor', tail)):
            b = a.copy(); b[..., 3] = alpha * m * 255
            p = Image.fromarray(b.astype(np.uint8), 'RGBA')
            out[part] = p
    out['utuh'] = im
    pd = pad_of(name)
    for part, p in out.items():
        if pd:
            q = Image.new('RGBA', (p.width + 2 * pd, p.height + 2 * pd), (0, 0, 0, 0)); q.paste(p, (pd, pd)); p = q
        if s < 1: p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
        p.save(TEX + 'h_%s%s.png' % (name, '' if part == 'utuh' else '_' + part))
    return s, im.size


def info(name):
    """sizes + scaled coordinates for the comp builder"""
    s = scale_of(name); im = Image.open(SRC + name + '.png'); d = H[name]; pd = pad_of(name)
    r = {'w': int((im.width + 2 * pd) * s), 'h': int((im.height + 2 * pd) * s), 's': s,
         'eyes': [((x + pd) * s, (y + pd) * s, dm * s) for x, y, dm in d['eyes']], 'feet': (d['feet'] + pd) * s}
    if 'rig' in d:
        r['pivot_kepala'] = tuple((v + pd) * s for v in d['rig']['kepala'][1]); r['pivot_ekor'] = tuple((v + pd) * s for v in d['rig']['ekor'][1])
    return r


if __name__ == '__main__':
    for n in (sys.argv[1:] or H):
        print(n, build(n))
