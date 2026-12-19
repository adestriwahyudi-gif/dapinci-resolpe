# xp_tex.py - textures for the Xperia 1 VIII cinematic shot (Cinema Shots\Xperia 1 VIII\tex):
# text cards (title, callouts, colour names), light/atmosphere cards (glow, beam), floor, contact shadow, and the phone
# textures cut from Sony's official press renders (front, back, frame silhouette, edge strips).
# Run in the cloud: python3 xp_tex.py [renders_dir]   -> ../tex/*.png  (+ ../tex/layout.json with text box sizes)
import json, math, os, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(os.path.dirname(HERE), 'tex') + '/'
FONTS = '/usr/share/fonts/opentype/inter/'
W, H = 1080, 1920
os.makedirs(TEX, exist_ok=True)
LAYOUT = {}

# phone (Sony spec sheet: 162 x 74 x 8.3 mm)
HMM, WMM, TMM = 162.0, 74.0, 8.3
TW = 1000                                   # front/back texture width (px)
TH = int(round(TW * HMM / WMM))             # 2189
COLS = {  # key: (display name, Sony file colour word, frame rgb guess, swatch rgb)
    'black': ('Graphite Black', 'Graphite black', (58, 58, 60), (62, 62, 66)),
    'silver': ('Iolite Silver', 'Iolite silver', (196, 196, 206), (205, 205, 218)),
    'red': ('Garnet Red', 'Garnet red', (120, 22, 46), (150, 24, 58)),
    'gold': ('Native Gold', 'Native gold', (206, 180, 128), (218, 192, 140)),
}


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


def save(im, name, **meta):
    im.save(TEX + name)
    LAYOUT[name] = dict(w=im.width, h=im.height, **meta)


def shadowed(im, radius=8, alpha=150, pad=0):
    """soft dark shadow under the alpha of im (text readability on bright bokeh)"""
    a = im.split()[3].filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * alpha / 255)))
    return Image.alpha_composite(sh, im)


def spaced(d, xy, s, f, fill, sp):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + sp
    return x


def spaced_len(d, s, f, sp):
    return sum(d.textlength(ch, font=f) + sp for ch in s) - sp


# ---------------- text cards ----------------
def title():
    f = font('Inter-ExtraBold.otf', 104); sp = 6
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = int(spaced_len(tmp, 'XPERIA 1 VIII', f, sp)); pad = 30
    im = Image.new('RGBA', (tw + 2 * pad, 104 + 2 * pad + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    spaced(d, (pad, pad - 6), 'XPERIA 1 VIII', f, (255, 255, 255, 255), sp)
    save(shadowed(im, 10, 150), 'judul.png')


def sub():
    f = font('Inter-SemiBold.otf', 52); sp = 3; s = '4 pilihan warna'
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = int(spaced_len(tmp, s, f, sp)); pad = 24
    im = Image.new('RGBA', (tw + 2 * pad, 52 + 2 * pad + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    spaced(d, (pad, pad - 4), s, f, (244, 206, 158, 255), sp)
    save(shadowed(im, 8, 150), 'sub_warna.png')


def callout(name, big, small, line_len, side):
    """leader line + label. side 'left' = label on the left of the anchor (line runs right to the anchor).
    The anchor is NOT in the card: layout.json gives its offset (ax, ay) from the card's top-left."""
    fb = font('Inter-ExtraBold.otf', 86); fs = font('Inter-Medium.otf', 44)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    wb, ws = tmp.textlength(big, font=fb), tmp.textlength(small, font=fs)
    tw = int(max(wb, ws)); pad = 26; gap = 18
    cw = tw + gap + line_len + 2 * pad; ch = 86 + 44 + 30 + 2 * pad
    im = Image.new('RGBA', (int(cw), int(ch)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ly = pad + 86 + 6                                   # line height = just under the big text baseline
    if side == 'left':
        tx = pad + tw                                   # text right edge
        d.text((tx, pad + 86), big, font=fb, fill=(255, 255, 255, 255), anchor='rs')
        d.text((tx, ly + 14), small, font=fs, fill=(236, 216, 206, 255), anchor='rt')
        x0, x1 = tx + gap, cw - pad
        ax = x1
    else:
        tx = pad + line_len + gap
        d.text((tx, pad + 86), big, font=fb, fill=(255, 255, 255, 255), anchor='ls')
        d.text((tx, ly + 14), small, font=fs, fill=(236, 216, 206, 255), anchor='lt')
        x0, x1 = pad, pad + line_len
        ax = x0
    d.line([(x0, ly), (x1, ly)], fill=(255, 255, 255, 240), width=3)
    save(shadowed(im, 7, 160), name, ax=ax, ay=ly, side=side, text_w=tw)


def dot():
    s = 64; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([12, 12, s - 12, s - 12], outline=(255, 255, 255, 255), width=4)
    d.ellipse([25, 25, s - 25, s - 25], fill=(255, 255, 255, 255))
    g = im.filter(ImageFilter.GaussianBlur(4))
    save(Image.alpha_composite(shadowed(g, 6, 120), im), 'titik.png')


def names():
    f = font('Inter-Bold.otf', 40)
    for k, (disp, _, _, sw) in COLS.items():
        a, b = disp.split(' ')
        tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
        tw = int(max(tmp.textlength(a, font=f), tmp.textlength(b, font=f))); pad = 20
        im = Image.new('RGBA', (tw + 2 * pad, 34 + 2 * 48 + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        cx = im.width / 2
        d.ellipse([cx - 13, pad, cx + 13, pad + 26], fill=sw + (255,), outline=(255, 255, 255, 255), width=3)
        d.text((cx, pad + 36), a, font=f, fill=(255, 255, 255, 255), anchor='mt')
        d.text((cx, pad + 36 + 48), b, font=f, fill=(255, 255, 255, 255), anchor='mt')
        save(shadowed(im, 7, 170), 'nama_%s.png' % k)


# ---------------- light and set ----------------
def glow():
    y, x = np.mgrid[0:H, 0:W].astype(float)
    g = np.exp(-(((x - 540) / 470) ** 2 + ((y - 900) / 640) ** 2))
    g2 = np.exp(-(((x - 540) / 260) ** 2 + ((y - 860) / 380) ** 2))
    rgb = np.zeros((H, W, 4))
    rgb[..., 0] = 255; rgb[..., 1] = 92; rgb[..., 2] = 110
    a = np.clip(g * 0.55 + g2 * 0.35, 0, 1)
    rgb[..., 3] = a * 255
    save(Image.fromarray(rgb.astype(np.uint8)), 'cahaya_belakang.png')


def beam():
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.polygon([(90, -60), (300, -60), (930, 1500), (380, 1500)], fill=150)
    m = m.filter(ImageFilter.GaussianBlur(70))
    y = np.linspace(1, 0.15, H)[:, None]
    a = (np.asarray(m).astype(float) * y).astype(np.uint8)
    im = Image.new('RGBA', (W, H), (255, 222, 196, 0)); im.putalpha(Image.fromarray(a))
    save(im, 'sinar.png')


def floor():
    s = 2048; y, x = np.mgrid[0:s, 0:s].astype(float) / s - 0.5
    r = np.sqrt((x / 0.5) ** 2 + (y / 0.5) ** 2)
    pool = np.exp(-((x / 0.16) ** 2 + ((y - 0.02) / 0.10) ** 2))
    base = np.array([16, 6, 9], float); hi = np.array([92, 30, 40], float)
    rgb = base[None, None, :] + (hi - base)[None, None, :] * pool[..., None]
    a = np.clip(1.0 - r * 1.55, 0, 1) ** 1.6
    im = np.dstack([rgb, a[..., None] * 255]).astype(np.uint8)
    save(Image.fromarray(im, 'RGBA'), 'lantai.png')


def contact():
    w, h = 512, 256; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    d.ellipse([60, 80, w - 60, h - 80], fill=230); im = im.filter(ImageFilter.GaussianBlur(26))
    o = Image.new('RGBA', (w, h), (0, 0, 0, 0)); o.putalpha(im)
    save(o, 'bayangan.png')


# ---------------- phone textures ----------------
def cut_white(im, thr=246):
    """alpha cut-out of a product render on white: near-white regions connected to the border are background"""
    from scipy import ndimage
    a = np.asarray(im.convert('RGB')).astype(int)
    white = a.min(2) > thr
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    al = Image.fromarray(((~bg) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    o = im.convert('RGBA'); o.putalpha(al)
    return o.crop(o.getbbox())


def body_columns(cut):
    """side render: keep only the columns covered over most of the height (drops buttons sticking out)"""
    a = np.asarray(cut.split()[3]) > 128
    cov = a.mean(0); cols = np.where(cov > 0.9)[0]
    if len(cols) < 3: return cut
    return cut.crop((int(cols[0]), 0, int(cols[-1]) + 1, cut.height))


def lens_uv(face):
    """centre of the lower-left lens (the periscope telephoto) on a back texture, as (u, v)"""
    from scipy import ndimage
    a = np.asarray(face).astype(float); al = a[..., 3] > 200
    lum = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
    h, w = lum.shape
    dark = (lum < 45) & al
    dark[int(h * 0.45):, :] = False; dark[:, int(w * 0.75):] = False
    lab, n = ndimage.label(dark)
    if n == 0: return None
    sizes = ndimage.sum(dark, lab, range(1, n + 1))
    big = [i + 1 for i in np.argsort(sizes)[::-1][:3] if sizes[i] > (w * 0.08) ** 2]
    cs = [ndimage.center_of_mass(dark, lab, i) for i in big]
    if not cs: return None
    cs.sort(key=lambda c: (-c[0], c[1]))      # lowest first
    y, x = cs[0]
    return (round(x / w, 4), round(y / h, 4), [(round(c[1] / w, 3), round(c[0] / h, 3)) for c in cs])


def to_face(cut):
    return cut.resize((TW, TH), Image.LANCZOS)


def corner_radius_mm(face):
    """corner radius from the alpha: the first opaque pixel on the 45-degree diagonal sits at R*(1-1/sqrt2)"""
    al = np.asarray(face.split()[3]) > 128
    for d in range(0, min(al.shape) // 4):
        if al[d, d]: break
    return d / 0.2929 / TW * WMM


def frame_tex(face, rgb):
    a = face.split()[3]
    im = Image.new('RGBA', face.size, rgb + (255,)); im.putalpha(a)
    return im


def strip(w, h, rgb, shade=True):
    x = np.linspace(-1, 1, w)[None, :, None]
    k = (1 - 0.35 * x ** 2) if shade else 1.0
    a = np.ones((h, w, 1)) * np.array(rgb, float)[None, None, :] * k
    hl = np.exp(-((np.linspace(-1, 1, w) - 0.25) / 0.18) ** 2)[None, :, None] * 40
    return Image.fromarray(np.clip(a + hl, 0, 255).astype(np.uint8)).convert('RGBA')


def phones(rdir):
    """rdir holds Sony's press renders: back_<colour word>.jpg for 4 colours, front_red.jpg, left_red.jpg"""
    info = {}
    for k, (disp, word, frgb, sw) in COLS.items():
        bp = os.path.join(rdir, 'back_%s.jpg' % k)
        if not os.path.exists(bp): continue
        back = to_face(cut_white(Image.open(bp)))
        save(back, 'hp_%s_belakang.png' % k)
        # frame colour: median of the outermost ring of the back (the metal frame)
        a = np.asarray(back); al = a[..., 3] > 200
        er = np.asarray(back.split()[3].filter(ImageFilter.MinFilter(15))) > 200
        ring = al & ~er
        frgb = tuple(int(v) for v in np.median(a[ring][:, :3], axis=0)) if ring.sum() > 100 else frgb
        save(frame_tex(back, frgb), 'hp_%s_rangka.png' % k)
        fp = os.path.join(rdir, 'front_%s.jpg' % k)
        if os.path.exists(fp):
            save(to_face(cut_white(Image.open(fp))), 'hp_%s_depan.png' % k)
        else:   # never seen from the front: dark glass inside the frame
            fr = frame_tex(back, frgb); g = Image.new('RGBA', back.size, (6, 6, 8, 255))
            m = back.split()[3].filter(ImageFilter.MinFilter(41)); fr.paste(g, (0, 0), m)
            save(fr, 'hp_%s_depan.png' % k)
        R = corner_radius_mm(back)
        tt = int(round(TW * TMM / WMM))
        lp = os.path.join(rdir, 'left_%s.jpg' % k)
        side_h = int(round(TH * (HMM - 2 * R) / HMM))
        if os.path.exists(lp):
            sc = body_columns(cut_white(Image.open(lp)))
            # the side render is the full height; keep the straight part between the corners
            cut = int(round(sc.height * R / HMM))
            sc = sc.crop((0, cut, sc.width, sc.height - cut)).resize((tt, side_h), Image.LANCZOS)
            save(sc, 'hp_%s_kiri.png' % k); save(sc.transpose(Image.FLIP_LEFT_RIGHT), 'hp_%s_kanan.png' % k)
        else:
            s_ = strip(tt, side_h, frgb); save(s_, 'hp_%s_kiri.png' % k); save(s_, 'hp_%s_kanan.png' % k)
        tb = strip(int(round(TW * (WMM - 2 * R) / WMM)), tt, frgb).transpose(Image.ROTATE_90).resize(
            (int(round(TW * (WMM - 2 * R) / WMM)), tt))
        save(tb, 'hp_%s_atas.png' % k); save(tb, 'hp_%s_bawah.png' % k)
        info[k] = dict(frame=frgb, R_mm=round(R, 2), lens=lens_uv(back))
    return info


if __name__ == '__main__':
    title(); sub(); dot(); names()
    callout('callout_48mp.png', '48 MP', 'Tele 70 mm', 120, 'left')
    callout('callout_layar.png', '6,5"', 'OLED 120 Hz', 110, 'right')
    glow(); beam(); floor(); contact()
    if len(sys.argv) > 1:
        LAYOUT['_phones'] = phones(sys.argv[1])
    json.dump(LAYOUT, open(TEX + 'layout.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in LAYOUT.items()}, indent=0)[:1500])
