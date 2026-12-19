# prep_foto.py - E Ink look for photos/footage frames (16 grey levels, Floyd-Steinberg dither, paper white / ink black).
# Sources: stills pulled with ffmpeg from adez's Pustaka Footage (Mixkit free licence, no attribution needed):
#   cars = kota_timelapse_03 (two avenues at night), city = kota_timelapse_04, mount = alam_dramatis_02,
#   pack = toko_belanja_01 (sealing a package), scroll = hp_teknologi_02 (hand scrolling a sales page).
import glob, os, sys
import numpy as np
from PIL import Image, ImageOps, ImageEnhance
from tx import T, save

SRC = 'C:/Users/NAMA/AppData/Local/Temp/scratchpad/fr_mp/'
INK = np.array([22, 22, 22], np.float32); PAPER = np.array([214, 212, 204], np.float32)


def eink(path, size, levels=16, contrast=1.35, bright=1.05, crop=None, px=1):
    im = Image.open(path).convert('L')
    if crop: im = im.crop(crop)
    im = ImageOps.fit(im, (size[0] // px, size[1] // px), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(contrast); im = ImageEnhance.Brightness(im).enhance(bright)
    a = np.asarray(im, np.float32) / 255.0
    h, w = a.shape; q = levels - 1
    a = a.copy()
    for y in range(h):                      # Floyd-Steinberg
        row = a[y]
        for x in range(w):
            o = row[x]; n = round(o * q) / q; row[x] = n; e = o - n
            if x + 1 < w: row[x + 1] += e * 7 / 16
            if y + 1 < h:
                if x > 0: a[y + 1, x - 1] += e * 3 / 16
                a[y + 1, x] += e * 5 / 16
                if x + 1 < w: a[y + 1, x + 1] += e * 1 / 16
    a = np.clip(a, 0, 1)[..., None]
    rgb = INK + (PAPER - INK) * a
    out = Image.fromarray(rgb.astype(np.uint8), 'RGB')
    if px > 1: out = out.resize(size, Image.NEAREST)
    return out


def blue_photo(path, size):
    """colour photo with the bluish cast reviewers saw on the 16 MP rear camera"""
    im = ImageOps.fit(Image.open(path).convert('RGB'), size, Image.LANCZOS)
    a = np.asarray(im, np.float32)
    a[..., 0] *= 0.80; a[..., 1] *= 0.93; a[..., 2] = np.clip(a[..., 2] * 1.18 + 18, 0, 255)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB'), im


if __name__ == '__main__':
    SW, SH = 829, 1106
    for k, p in enumerate(sorted(glob.glob(SRC + 'cars_*.png'))):
        eink(p, (SW, SH), px=2).save(T + 'scr_vid_%02d.png' % k)
    eink(SRC + 'city.png', (SW, SH), px=2).save(T + 'scr_city.png')
    for k, p in enumerate(sorted(glob.glob(SRC + 'pack_*.png'))):
        eink(p, (600, 760), px=2).save(T + 'pack_%02d.png' % k)
    for k, p in enumerate(sorted(glob.glob(SRC + 'scroll_*.png'))):
        eink(p, (600, 760), px=2).save(T + 'scroll_%02d.png' % k)
    b, orig = blue_photo(SRC + 'mount.png', (700, 900))
    b.save(T + 'foto_biru.png'); orig.save(T + 'foto_asli.png')
    print('ok')
