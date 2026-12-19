# prep_aset_pixel.py - 2D scene graphics for the Pixel 11 Pro Short ("Cahaya Kontak" style): leader-line labels
# (bold title + light sub-line), captions with one accent keyword, contact chips, badges, charts, price tags, the
# dot-matrix world map (Natural Earth 1:110m land, public domain), LED price band, pillars, CTA buttons.
# Text lives in LABELS / CAPS below (the scene script imports them). No brand name before scene 13.
#   python prep_aset_pixel.py            -> all textures into 04_Edit/tex
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from tx import *
import prep_pixel as pp
from common import G

ACC = {'biru': (76, 141, 255), 'pink': (255, 95, 162), 'hijau': (61, 220, 132), 'kuning': (255, 201, 60), 'ungu': (167, 123, 255),
       'merah': (255, 77, 77), 'peach': (255, 178, 150), 'putih': (255, 255, 255)}
WH = (255, 255, 255); INK = (12, 11, 12)

# label key: (title, sub, accent)
LABELS = {
    'lampu': ('Lampu LED kecil', 'di sekitar flash', 'biru'),
    'nyala': ('Tetap nyala', 'walau mode senyap', 'kuning'),
    'sensor': ('Sensor suhu', 'ukur suhu benda', 'merah'),
    'lama': ('Generasi lalu', 'masih ada sensor suhu', 'putih'),
    'bagus': ('Paling bagus', 'kata pengulas: 30x sampai 70x', 'hijau'),
    'impor': ('Jalur impor', 'tanpa garansi resmi', 'peach'),
}
# caption key: text with *accent* words, accent colour
CAPS = {
    'a01_cap1': ('Tahu siapa|yang *nelpon*', 'biru'), 'a01_cap2': ('cuma dari|*warna lampu*', 'biru'),
    'a02_cap1': ('Beda orang,|*beda warna*', 'pink'),
    'a03_cap1': ('*5* pilihan warna', 'kuning'), 'a03_cap2': ('Tanpa lihat *layar*', 'pink'),
    'a04_cap1': ('Tetap nyala|saat *senyap*', 'kuning'), 'a04_cap2': ('Kedip *biru* = AI mikir', 'biru'),
    'a05_cap1': ('Sensor suhu *dihapus*', 'merah'),
    'a06_cap1': ('Zoom AI sampai *120x*', 'peach'), 'a06_cap2': ('Paling bagus|*30x sampai 70x*', 'hijau'),
    'a08_cap1': ('Grafis *kalah jauh*', 'merah'),
    'a09_cap1': ('RAM *turun*,|harga *naik*', 'merah'),
}


def label_png(key):
    """bold title + light sub-line, left aligned, accent tick at the left; soft dark backing for legibility"""
    t, sub, acc = LABELS[key]
    ft, fs = F('poppins_sb', 46), F('poppins_r', 31)
    w = int(max(text_size(t, ft), text_size(sub, fs))) + 64; h = 128
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    bk = Image.new('L', im.size, 0); ImageDraw.Draw(bk).rounded_rectangle([14, 14, im.width - 14, im.height - 14], 26, fill=120)
    sh = fill(im.size, (0, 0, 0)); sh.putalpha(bk.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 32, 27, 32 + 96], 3, fill=ACC[acc] + (255,))
    d.text((44, 24), t, font=ft, fill=WH + (255,)); d.text((44, 84), sub, font=fs, fill=(225, 225, 228, 205))
    save(im, 'lbl_%s.png' % key)


def cap_png(key):
    txt, acc = CAPS[key]
    t = rich(txt, 'poppins', 76, color=WH, hi=ACC[acc], maxw=900, stroke=5, stroke_fill=(16, 14, 16))
    im = pad(t, 30); sh = shadow(im.getchannel('A'), 14, (0, 8), 0.55); save(over(sh, im), key + '.png')


def line_png(name, col=WH, w=800, h=10):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.exp(-((yy - h / 2 + 0.5) / 1.6) ** 2) * 255
    save(arr2img(np.dstack([np.full_like(a, col[0]), np.full_like(a, col[1]), np.full_like(a, col[2]), a])), name)


def dot_png():
    s = 4; im = Image.new('RGBA', (64 * s, 64 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([8 * s, 8 * s, 56 * s, 56 * s], outline=(255, 255, 255, 150), width=3 * s); d.ellipse([22 * s, 22 * s, 42 * s, 42 * s], fill=(255, 255, 255, 255))
    save(im.resize((64, 64), Image.LANCZOS), 'titik.png')


def glass_card(w, h, r=44, tint=(28, 26, 30), alpha=210, border=(255, 255, 255, 60)):
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([30, 36, 30 + w, 36 + h], r, fill=150)
    sh = fill(im.size, (0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(sh)
    c = arr2img(lin(w, h, [(0, tuple(min(255, v + 16) for v in tint) + (alpha,)), (1, tint + (alpha,))], ang=90))
    c.putalpha(ImageChops.multiply(c.getchannel('A'), rrmask(w, h, r))); im.alpha_composite(c, (30, 30))
    ImageDraw.Draw(im).rounded_rectangle([30, 30, 30 + w, 30 + h], r, outline=border, width=2)
    return im


def emoji(stem, size):
    p = P_ROOT + '03_Aset/foto/emoji_fluent/%s' % stem
    return Image.open(p).convert('RGBA').resize((size, size), Image.LANCZOS)


def contact_chip(name, sub, stem, acc, fn):
    w, h = 470, 150; im = glass_card(w, h, 75)
    im.alpha_composite(emoji(stem, 112), (30 + 20, 30 + 19))
    d = ImageDraw.Draw(im)
    d.text((30 + 150, 30 + 30), name, font=F('poppins_sb', 46), fill=WH)
    d.text((30 + 152, 30 + 88), sub, font=F('poppins_r', 28), fill=(210, 210, 214))
    cx, cy = 30 + w - 56, 30 + h / 2
    g = arr2img(radial_arr(90, 90, [(0, ACC[acc] + (255,)), (0.45, ACC[acc] + (200,)), (1, ACC[acc] + (0,))])); im.alpha_composite(g, (int(cx - 45), int(cy - 45)))
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=ACC[acc]); d.ellipse([cx - 7, cy - 9, cx + 1, cy - 1], fill=(255, 255, 255, 180))
    save(im, fn)


def handset(px, col='white'):
    """simple phone-handset glyph (own drawing): curved handle + ear/mouth pieces, tilted like the usual call icon"""
    import cairosvg, io
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 100 100"><g transform="rotate(-135 50 50)" fill="%s">'
           '<path d="M16 52 Q50 14 84 52" stroke="%s" stroke-width="15" fill="none" stroke-linecap="round"/>'
           '<rect x="6" y="44" width="28" height="20" rx="9"/><rect x="66" y="44" width="28" height="20" rx="9"/></g></svg>') % (px, px, col, col)
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGBA')


def call_card():
    w, h = 760, 210; im = glass_card(w, h, 60, tint=(20, 22, 30))
    im.alpha_composite(emoji('old_woman_3d_default.png', 150), (30 + 26, 30 + 30))
    d = ImageDraw.Draw(im)
    d.text((30 + 200, 30 + 40), 'Ibu', font=F('poppins_sb', 60), fill=WH)
    d.text((30 + 202, 30 + 122), 'Memanggil...', font=F('poppins_r', 36), fill=(200, 210, 230))
    cx, cy = 30 + w - 90, 30 + h / 2                                    # green answer button + white handset glyph
    d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(52, 200, 110))
    hs = handset(64); im.alpha_composite(hs, (int(cx - 32), int(cy - 32)))
    save(im, 'kartu_panggilan.png')


def big_number(txt, fn, size=900, cols=((255, 214, 196), (255, 150, 120)), stroke=0, alpha=255):
    f = F('poppins_bl', size); w = int(text_size(txt, f)) + 60; asc, desc = f.getmetrics(); h = asc + desc + 40
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((30, 20), txt, font=f, fill=255)
    m = m.crop(m.getbbox()); im = arr2img(lin(m.width, m.height, [(0, cols[0] + (alpha,)), (1, cols[1] + (alpha,))], ang=90)); im.putalpha(ImageChops.multiply(im.getchannel('A'), m))
    save(pad(im, 20), fn)


def orb(col, fn, size=150):
    a = radial_arr(size, size, [(0, (255, 255, 255, 255)), (0.18, col + (255,)), (0.42, col + (255,)), (0.46, col + (140,)), (1, col + (0,))], cx=0.5, cy=0.5)
    save(arr2img(a), fn)


def pill(text, fn, icon=None, acc='putih', size=44, h=110, tint=(26, 24, 28)):
    f = F('poppins_sb', size); tw = int(text_size(text, f)); iw = (h - 20) if icon else 0
    w = tw + iw + 90; im = glass_card(w, h, h // 2, tint=tint)
    x = 30 + 40
    if icon: im.alpha_composite(emoji(icon, h - 24), (30 + 26, 30 + 12)); x = 30 + 26 + h - 10
    ImageDraw.Draw(im).text((x, 30 + h / 2), text, font=f, fill=WH, anchor='lm')
    save(im, fn)


def balloon():
    w, h = 520, 150; im = Image.new('RGBA', (w + 60, h + 90), (0, 0, 0, 0))
    base = glass_card(w, h, 70, tint=(18, 30, 60)); im.alpha_composite(base)
    d = ImageDraw.Draw(im); d.polygon([(110, 30 + h - 4), (90, 30 + h + 50), (160, 30 + h - 4)], fill=(18, 30, 60, 210))
    sp = emoji('sparkles_3d.png', 84); im.alpha_composite(sp, (52, 30 + 33))
    d.text((150, 30 + h / 2), 'AI lagi mikir', font=F('poppins_sb', 44), fill=WH, anchor='lm')
    save(im, 'balon_ai.png')
    s = 3; dt = Image.new('RGBA', (24 * s, 24 * s), (0, 0, 0, 0)); ImageDraw.Draw(dt).ellipse([2 * s, 2 * s, 22 * s, 22 * s], fill=(160, 200, 255, 255))
    save(dt.resize((24, 24), Image.LANCZOS), 'titik_ai.png')


def stamp(text, fn, col=(232, 52, 48), size=120, angle=-12):
    f = F('poppins_bl', size); tw = int(text_size(text, f)); w, h = tw + 120, size + 110
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, w - 10, h - 10], 26, outline=col + (255,), width=14)
    d.rounded_rectangle([30, 30, w - 30, h - 30], 16, outline=col + (200,), width=4)
    d.text((w / 2, h / 2 + 4), text, font=f, fill=col + (255,), anchor='mm')
    rng = np.random.default_rng(5); n = rng.random((h, w)) > 0.86      # worn ink
    a = np.asarray(im.getchannel('A'), np.float32); a[n] *= 0.35; im.putalpha(Image.fromarray(a.astype(np.uint8)))
    save(im.rotate(angle, expand=True, resample=Image.BICUBIC), fn)


def temp_tag():
    w, h = 300, 120; im = glass_card(w, h, 60, tint=(60, 20, 18))
    im.alpha_composite(emoji('thermometer_3d.png', 92), (30 + 14, 30 + 14))
    ImageDraw.Draw(im).text((30 + 120, 30 + h / 2), '62°C', font=F('poppins_bl', 58), fill=WH, anchor='lm')
    save(im, 'tag_suhu.png')


# ------------------------------------------------------------ S6 zoom
ZTICKS = [0.5, 1, 2, 5, 10, 30, 70, 120]
RUL_W, RUL_H = 940, 220


def zx(z):
    """ruler x (px inside the ruler texture) for a zoom value (log scale)"""
    a, b = math.log(0.5), math.log(120)
    return 50 + (math.log(z) - a) / (b - a) * (RUL_W - 100)


def ruler():
    im = glass_card(RUL_W, RUL_H, 50, tint=(14, 14, 18)); d = ImageDraw.Draw(im); y0 = 30 + 120
    for k in range(0, 101):
        z = math.exp(math.log(0.5) + k / 100.0 * (math.log(120) - math.log(0.5))); x = 30 + zx(z)
        d.line([(x, y0 - 18), (x, y0 + 18)], fill=(255, 255, 255, 90), width=2)
    for z in ZTICKS:
        x = 30 + zx(z); d.line([(x, y0 - 34), (x, y0 + 34)], fill=(255, 255, 255, 230), width=4)
        d.text((x, y0 + 62), ('%gx' % z).replace('.', ','), font=F('poppins_sb', 30), fill=WH, anchor='mm')
    save(im, 'zoom_penggaris.png')
    x0, x1 = 30 + zx(30), 30 + zx(70)
    b = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle([x0 - 8, 30 + 70, x1 + 8, 30 + 170], 22, fill=ACC['hijau'] + (70,), outline=ACC['hijau'] + (255,), width=5)
    save(b, 'zoom_pita.png')
    n = Image.new('RGBA', (60, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(n)
    d.polygon([(30, 150), (12, 120), (48, 120)], fill=ACC['peach'] + (255,)); d.rounded_rectangle([26, 10, 34, 124], 4, fill=ACC['peach'] + (255,))
    save(n, 'zoom_jarum.png')


def viewfinder():
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (255, 255, 255, 220); L = 90; m = 70; t = 7
    for (x, y, sx, sy) in ((m, 260, 1, 1), (1080 - m, 260, -1, 1), (m, 1500, 1, -1), (1080 - m, 1500, -1, -1)):
        d.line([(x, y), (x + sx * L, y)], fill=c, width=t); d.line([(x, y), (x, y + sy * L)], fill=c, width=t)
    d.ellipse([1080 - 160, 200, 1080 - 136, 224], fill=(255, 70, 70, 230))
    d.text((1080 - 176, 212), 'REC', font=F('poppins_sb', 30), fill=(255, 255, 255, 230), anchor='rm')
    cx, cy = 540, 880
    d.line([(cx - 40, cy), (cx + 40, cy)], fill=(255, 255, 255, 160), width=3); d.line([(cx, cy - 40), (cx, cy + 40)], fill=(255, 255, 255, 160), width=3)
    save(im, 'vf_bingkai.png')
    chip = glass_card(250, 110, 55, tint=(20, 18, 30)); chip.alpha_composite(emoji('sparkles_3d.png', 80), (30 + 18, 30 + 15))
    ImageDraw.Draw(chip).text((30 + 112, 30 + 55), 'AI', font=F('poppins_bl', 56), fill=WH, anchor='lm'); save(chip, 'chip_ai.png')


# ------------------------------------------------------------ S7 screen
def chip_text(text, fn, size=54, acc=None, tint=(22, 20, 24), h=120):
    f = F('poppins_bl', size); w = int(text_size(text, f)) + 90; im = glass_card(w, h, h // 2, tint=tint)
    ImageDraw.Draw(im).text((30 + w / 2, 30 + h / 2), text, font=f, fill=ACC[acc] if acc else WH, anchor='mm'); save(im, fn)


def badge_icon(stem, l1, l2, fn, acc='kuning', w=640, h=170):
    im = glass_card(w, h, 60); im.alpha_composite(emoji(stem, 120), (30 + 26, 30 + 25)); d = ImageDraw.Draw(im)
    d.text((30 + 170, 30 + 52), l1, font=F('poppins_sb', 46), fill=ACC[acc] if acc != 'putih' else WH, anchor='lm')
    d.text((30 + 172, 30 + 116), l2, font=F('poppins_r', 32), fill=(220, 220, 224), anchor='lm'); save(im, fn)


def meter():
    w, h = 300, 760; im = glass_card(w, h, 50, tint=(16, 16, 20)); d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 30 + 110, 30 + 190, 30 + 120, 30 + h - 60
    d.rounded_rectangle([x0, y0, x1, y1], 40, outline=(255, 255, 255, 120), width=4)
    for k in range(0, 11):
        y = y1 - (y1 - y0) * k / 10.0; d.line([(x1 + 10, y), (x1 + 30, y)], fill=(255, 255, 255, 140), width=3)
    im.alpha_composite(emoji('sun_3d.png', 86), (30 + 107, 30 + 18)); save(im, 'meter_terang.png')
    fillh = int(y1 - y0 - 16); f_ = arr2img(lin(64, fillh, [(0, (255, 250, 220, 255)), (0.5, (255, 214, 120, 255)), (1, (255, 150, 90, 255))], ang=90))
    f_.putalpha(ImageChops.multiply(f_.getchannel('A'), rrmask(64, fillh, 32))); save(f_, 'meter_isi.png')


def diag_line(len_px, fn='garis_diag.png'):
    w, h = int(len_px) + 40, 60; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(20, h / 2), (w - 20, h / 2)], fill=(255, 255, 255, 235), width=5)
    for x in (20, w - 20): d.line([(x, h / 2 - 22), (x, h / 2 + 22)], fill=(255, 255, 255, 235), width=5)
    save(im, fn)


# ------------------------------------------------------------ S8 chart
def glass_bar(w, h, col, fn):
    a = lin(w, h, [(0, tuple(min(255, v + 40) for v in col) + (235,)), (1, col + (200,))], ang=90); im = arr2img(a)
    m = rrmask(w, h, 26); im.putalpha(ImageChops.multiply(im.getchannel('A'), m))
    d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], 26, outline=(255, 255, 255, 160), width=3)
    sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).rectangle([int(w * 0.12), 8, int(w * 0.28), h - 8], fill=70)
    s2 = fill((w, h), (255, 255, 255)); s2.putalpha(sh.filter(ImageFilter.GaussianBlur(6))); im = Image.alpha_composite(im, s2)
    save(im, fn)


def text_png(txt, fn, font='poppins_sb', size=44, col=WH, align='center', maxw=900, stroke=0):
    t = rich(txt, font, size, color=col, hi=ACC['merah'], maxw=maxw, align=align, stroke=stroke, stroke_fill=(10, 10, 10))
    im = pad(t, 16); save(over(shadow(im.getchannel('A'), 10, (0, 5), 0.5), im), fn)


def dashed(w, fn='garis_putus.png', col=(255, 255, 255)):
    im = Image.new('RGBA', (w, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in range(0, w, 34): d.rounded_rectangle([x, 4, x + 20, 11], 3, fill=col + (235,))
    save(im, fn)


def mini_phone(warna, fn, h=380, generic=False):
    if generic:
        w = int(h * 71.9 / 152.7); im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([15, 15, 15 + w, 15 + h], int(w * 0.14), fill=(150, 152, 160), outline=(210, 212, 218), width=3)
        for k in range(3): d.ellipse([15 + 18, 15 + 22 + k * 46, 15 + 56, 15 + 60 + k * 46], fill=(30, 30, 34))
        save(im, fn); return
    b = Image.open(TEX + 'pv_back_%s_anon.png' % warna).convert('RGBA'); cap = Image.open(TEX + 'pv_bar_%s.png' % warna)
    b.alpha_composite(cap, (int(pp.mm(pp.BAR_X0)), int(pp.mm(pp.BAR_Y0))))
    w = int(h * 1000 / 2124.0); save(pad(b.resize((w, h), Image.LANCZOS), 15), fn)


# ------------------------------------------------------------ S9 RAM + price tags
def ram_chip(gb, fn, col=(255, 255, 255)):
    w, h = 560, 400; im = Image.new('RGBA', (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0, y0 = 40, 40
    for k in range(12):
        x = x0 + 50 + k * 39; d.rounded_rectangle([x, y0 - 26, x + 18, y0 + 6], 4, fill=(214, 180, 90)); d.rounded_rectangle([x, y0 + h - 6, x + 18, y0 + h + 26], 4, fill=(214, 180, 90))
    body = arr2img(lin(w, h, [(0, (46, 46, 52, 255)), (1, (20, 20, 24, 255))], ang=60)); body.putalpha(rrmask(w, h, 36)); im.alpha_composite(body, (x0, y0))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 36, outline=(120, 120, 130), width=4)
    d.text((x0 + 40, y0 + 40), 'RAM', font=F('poppins_sb', 46), fill=(180, 180, 190))
    d.text((x0 + w / 2, y0 + h / 2 + 30), '%d GB' % gb, font=F('poppins_bl', 150), fill=col, anchor='mm')
    save(im, fn)


def price_tag(l1, l2, fn, col=(232, 168, 140), txtcol=INK, arrow=None, w=620, h=300):
    """paper price tag: notched shape, gradient + gloss band, stitched inner border, eyelet + curved string, embossed text.
    Width grows to fit the text."""
    s = 2; f1, f2 = F('poppins_sb', 40 * s), F('poppins_bl', 92 * s); notch = 110
    need = notch + 40 + max(text_size(l1, f1) / s + (80 if arrow else 0), text_size(l2, f2) / s) + 56
    w = int(max(w, need))
    W2, H2 = (w + 120) * s, (h + 120) * s; im = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0 = 60 * s, 60 * s; x1, y1 = x0 + w * s, y0 + h * s; nt = notch * s; R = 26 * s
    pts = [(x0 + nt, y0), (x1, y0), (x1, y1), (x0 + nt, y1), (x0, (y0 + y1) / 2)]
    m = Image.new('L', (W2, H2), 0); md = ImageDraw.Draw(m); md.polygon(pts, fill=255)
    # round the two right corners
    cm = Image.new('L', (W2, H2), 255); cd = ImageDraw.Draw(cm)
    for cx, cy in ((x1 - R, y0 + R), (x1 - R, y1 - R)):
        cd.rectangle([cx, cy - R if cy < (y0 + y1) / 2 else cy, cx + R, cy if cy < (y0 + y1) / 2 else cy + R], fill=0)
        cd.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    m = ImageChops.multiply(m, cm)
    sh = fill((W2, H2), (0, 0, 0)); sh.putalpha(m.point(lambda v: int(v * 0.55)).filter(ImageFilter.GaussianBlur(18 * s)))
    im.alpha_composite(sh, (0, 16 * s))
    hi_ = tuple(min(255, v + 34) for v in col); lo_ = tuple(int(v * 0.80) for v in col)
    g = arr2img(lin(W2, H2, [(0, hi_ + (255,)), (0.55, col + (255,)), (1, lo_ + (255,))], ang=70)); g.putalpha(m)
    im.alpha_composite(g)
    gl = arr2img(lin(W2, H2, [(0, (255, 255, 255, 90)), (0.42, (255, 255, 255, 0)), (1, (255, 255, 255, 0))], ang=90))   # gloss band
    gl.putalpha(ImageChops.multiply(gl.getchannel('A'), m)); im.alpha_composite(gl)
    ol = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); od = ImageDraw.Draw(ol)
    od.polygon(pts, outline=(255, 255, 255, 190), width=4 * s)
    ol.putalpha(ImageChops.multiply(ol.getchannel('A'), m)); im.alpha_composite(ol)
    inner = [(x0 + nt + 14 * s, y0 + 18 * s), (x1 - 18 * s, y0 + 18 * s), (x1 - 18 * s, y1 - 18 * s), (x0 + nt + 14 * s, y1 - 18 * s), (x0 + 24 * s, (y0 + y1) / 2)]
    stitch = tuple(int(v * 0.62) for v in col) + (190,)
    for (ax, ay), (bx, by) in zip(inner, inner[1:] + inner[:1]):          # stitched (dashed) border
        L = math.hypot(bx - ax, by - ay); n = int(L / (22 * s))
        for k in range(n):
            t0, t1 = k / n, (k + 0.55) / n
            d.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)], fill=stitch, width=3 * s)
    hx, hy = x0 + 60 * s, (y0 + y1) / 2                                   # eyelet + curved string
    d.ellipse([hx - 24 * s, hy - 24 * s, hx + 24 * s, hy + 24 * s], fill=(236, 214, 170, 255), outline=(150, 120, 80, 255), width=3 * s)
    d.ellipse([hx - 14 * s, hy - 14 * s, hx + 14 * s, hy + 14 * s], fill=(24, 20, 20, 255))
    pts_s = [(hx + (-70 * s) * t - 30 * s * math.sin(math.pi * t), hy + (-90 * s) * t) for t in [i / 24 for i in range(25)]]
    d.line(pts_s, fill=(250, 244, 232, 240), width=5 * s, joint='curve')
    tx_ = x0 + nt + 40 * s
    for (txt, f, yy) in ((l1, f1, y0 + 74 * s), (l2, f2, y0 + 182 * s)):
        d.text((tx_, yy + 3 * s), txt, font=f, fill=(255, 255, 255, 110), anchor='lm')   # emboss light edge
        d.text((tx_, yy), txt, font=f, fill=txtcol, anchor='lm')
    if arrow == 'naik':
        ax, ay = x1 - 76 * s, y0 + 74 * s; c = (210, 30, 40, 255)
        d.polygon([(ax, ay - 34 * s), (ax - 30 * s, ay + 6 * s), (ax + 30 * s, ay + 6 * s)], fill=c); d.rectangle([ax - 11 * s, ay, ax + 11 * s, ay + 36 * s], fill=c)
    save(im.resize((W2 // s, H2 // s), Image.LANCZOS), fn)


def arrow_down(fn='panah_turun.png', col=(255, 77, 77)):
    s = 2; w, h = 200 * s, 260 * s; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([70 * s, 0, 130 * s, 150 * s], fill=col + (255,)); d.polygon([(10 * s, 140 * s), (190 * s, 140 * s), (100 * s, 255 * s)], fill=col + (255,))
    save(glow(im.resize((200, 260), Image.LANCZOS), 10, 0.8), fn)


def strike_tag(text, fn):
    f = F('poppins_bl', 66); w = int(text_size(text, f)) + 110; im = glass_card(w, 120, 60, tint=(30, 28, 32))
    s = 3; t = Image.new('RGBA', (im.size[0] * s, im.size[1] * s), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.text(((30 + w / 2) * s, (30 + 60) * s), text, font=F('poppins_bl', 66 * s), fill=(196, 196, 202), anchor='mm')
    d.line([((30 + 34) * s, (30 + 80) * s), ((30 + w - 34) * s, (30 + 40) * s)], fill=(255, 77, 77, 255), width=10 * s)
    im.alpha_composite(t.resize(im.size, Image.LANCZOS)); save(im, fn)


# ------------------------------------------------------------ S10 charging
def cable(fn='kabel_usbc.png'):
    s = 2; w, h = 120 * s, 900 * s; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([44 * s, 150 * s, 76 * s, h], 16 * s, fill=(236, 236, 240, 255))
    d.rounded_rectangle([20 * s, 60 * s, 100 * s, 200 * s], 22 * s, fill=(246, 246, 248, 255), outline=(190, 190, 196, 255), width=3 * s)
    d.rounded_rectangle([34 * s, 0, 86 * s, 70 * s], 12 * s, fill=(196, 198, 204, 255)); d.rounded_rectangle([42 * s, 18 * s, 78 * s, 34 * s], 6 * s, fill=(60, 60, 66, 255))
    save(im.resize((120, 900), Image.LANCZOS), fn)


def cable_short(fn='kabel_pendek.png', h=440, f0=230):
    """the USB-C cable cut short with its end fading out (scene 10: keeps the progress bar below it clean)"""
    im = Image.open(T + 'kabel_usbc.png').crop((0, 0, 120, h)); a = np.array(im).astype(np.float32)
    k = np.clip((np.arange(h) - f0) / float(h - f0), 0, 1); a[:, :, 3] *= (1 - k * k * (3 - 2 * k))[:, None]
    save(Image.fromarray(a.astype(np.uint8)), fn)


def progress(fn='bar_progres.png', w=820, h=46):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=(255, 255, 255, 50), outline=(255, 255, 255, 120), width=3)
    save(im, fn)
    f_ = arr2img(lin(w - 12, h - 12, [(0, ACC['hijau'] + (255,)), (1, (180, 255, 200, 255))], ang=0)); f_.putalpha(rrmask(w - 12, h - 12, (h - 12) // 2)); save(f_, 'bar_progres_isi.png')


# ------------------------------------------------------------ S11 map (Natural Earth, Pacific centred)
MAP_W, MAP_H = 1600, 900
LON0 = 40.0                                     # left edge longitude; map spans 360 deg -> Pacific in the middle


def map_xy(lon, lat):
    x = ((lon - LON0) % 360) / 360.0 * MAP_W
    y = (90 - lat) / 180.0 * MAP_H * 1.0
    return x, y


def world_map():
    gj = json.load(open(P_ROOT + '03_Aset/peta/ne_110m_land.geojson'))
    s = 2; m = Image.new('L', (MAP_W * s, MAP_H * s), 0); d = ImageDraw.Draw(m)
    def ring(coords):
        pts = []; prev = None
        for lon, lat in coords:
            x, y = map_xy(lon, lat)
            if prev is not None and abs(x - prev) > MAP_W / 2:      # crosses the seam: split
                if len(pts) > 2: d.polygon([(a * s, b * s) for a, b in pts], fill=255)
                pts = []
            pts.append((x, y)); prev = x
        if len(pts) > 2: d.polygon([(a * s, b * s) for a, b in pts], fill=255)
    for f in gj['features']:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys: ring(poly[0])
    land = np.asarray(m.resize((MAP_W, MAP_H), Image.BILINEAR), np.float32) / 255
    step = 14; out = Image.new('RGBA', (MAP_W, MAP_H), (0, 0, 0, 0)); hi = Image.new('RGBA', (MAP_W, MAP_H), (0, 0, 0, 0))
    do, dh = ImageDraw.Draw(out), ImageDraw.Draw(hi)
    for y in range(step // 2, MAP_H, step):
        for x in range(step // 2, MAP_W, step):
            if land[y, x] > 0.5:
                do.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(150, 150, 160, 200))
                lon = LON0 + x / MAP_W * 360.0; lat = 90 - y / MAP_H * 180.0
                if 94 <= lon <= 141.5 and -11.5 <= lat <= 6.5:          # Indonesia box (dots on land only)
                    dh.ellipse([x - 5, y - 5, x + 5, y + 5], fill=ACC['merah'] + (255,))
    save(out, 'peta_titik.png'); save(glow(hi, 8, 1.2), 'peta_indonesia.png')
    a = map_xy(-118.2, 34.0); b = map_xy(106.8, -6.2)                   # Los Angeles -> Jakarta
    arc = Image.new('RGBA', (MAP_W, MAP_H), (0, 0, 0, 0)); d = ImageDraw.Draw(arc); pts = []
    for k in range(0, 101):
        t = k / 100.0; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t - math.sin(math.pi * t) * 230; pts.append((x, y))
    for k in range(0, 100, 2): d.line([pts[k], pts[k + 1]], fill=ACC['peach'] + (255,), width=6)
    for (x, y) in (a, b): d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=ACC['peach'] + (255,))
    save(arc, 'peta_rute.png')
    json.dump({'a': a, 'b': b, 'pts': pts[::5], 'W': MAP_W, 'H': MAP_H}, open(G + 'peta_rute.json', 'w'))


# ------------------------------------------------------------ S12 price band, podium, pillars
def led_band(text='RP19,6 JUTA  •  RAM 12 GB  •  256 GB  •  ', fn='led_pita.png'):
    t = dot_text(text.replace('•', '-'), dot=9, gap=4, color=(255, 196, 120), glow_r=6)
    w = t.width; h = 150; im = Image.new('RGBA', (w * 2, h), (0, 0, 0, 0))
    bg_ = arr2img(lin(w * 2, h, [(0, (40, 20, 12, 230)), (0.5, (14, 8, 6, 240)), (1, (40, 20, 12, 230))], ang=90)); im.alpha_composite(bg_)
    d = ImageDraw.Draw(im); d.line([(0, 3), (w * 2, 3)], fill=(255, 200, 150, 200), width=4); d.line([(0, h - 4), (w * 2, h - 4)], fill=(255, 200, 150, 200), width=4)
    for k in range(2): im.alpha_composite(t, (k * w, (h - t.height) // 2))
    save(im, fn); return w


def podium():
    s = 2; w, h = 900 * s, 360 * s; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = arr2img(lin(w, 140 * s, [(0, (70, 62, 60, 255)), (1, (40, 36, 36, 255))], ang=90))
    m = Image.new('L', (w, 140 * s), 0); ImageDraw.Draw(m).ellipse([0, 0, w - 1, 140 * s - 1], fill=255); top.putalpha(m)
    side = arr2img(lin(w, h - 70 * s, [(0, (34, 30, 30, 255)), (0.5, (60, 54, 52, 255)), (1, (26, 24, 24, 255))], ang=0))
    sm_ = Image.new('L', (w, h - 70 * s), 0); ImageDraw.Draw(sm_).rectangle([0, 0, w, h - 140 * s], fill=255); ImageDraw.Draw(sm_).ellipse([0, h - 210 * s, w - 1, h - 70 * s - 1], fill=255)
    side.putalpha(sm_); im.alpha_composite(side, (0, 70 * s)); im.alpha_composite(top, (0, 0))
    d.ellipse([6 * s, 6 * s, w - 6 * s, 134 * s], outline=(255, 190, 150, 200), width=4 * s)
    save(im.resize((900, 360), Image.LANCZOS), 'podium.png')


def pillar(stem_or_fn, l1, l2, fn, acc='peach', w=330, h=760, draw_icon=None):
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    body = arr2img(lin(w, h, [(0, (54, 48, 50, 240)), (0.5, (32, 28, 30, 240)), (1, (18, 16, 18, 240))], ang=0))
    body.putalpha(ImageChops.multiply(body.getchannel('A'), rrmask(w, h, 40))); im.alpha_composite(body, (30, 30))
    d = ImageDraw.Draw(im); d.rounded_rectangle([30, 30, 30 + w, 30 + h], 40, outline=ACC[acc] + (180,), width=4)
    d.rounded_rectangle([30 + 30, 30 + 26, 30 + w - 30, 30 + 34], 4, fill=ACC[acc] + (255,))
    if draw_icon: im.alpha_composite(draw_icon(170), (30 + (w - 170) // 2, 30 + 70))
    elif stem_or_fn: im.alpha_composite(emoji(stem_or_fn, 170), (30 + (w - 170) // 2, 30 + 70))
    tt = rich(l1, 'poppins_bl', 56, color=WH, maxw=w - 30); im.alpha_composite(tt, (30 + (w - tt.width) // 2, 30 + 270))
    if l2:
        t2 = rich(l2, 'poppins_r', 32, color=(220, 220, 224), maxw=w - 40); im.alpha_composite(t2, (30 + (w - t2.width) // 2, 30 + 270 + tt.height))
    save(im, fn)


def icon_hilight(sz):
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); c = sz / 2
    for k, col in enumerate(['biru', 'pink', 'hijau', 'kuning', 'ungu']):
        a0 = k * 72 - 90; d = ImageDraw.Draw(im)
        d.arc([10, 10, sz - 10, sz - 10], a0 + 4, a0 + 68, fill=ACC[col] + (255,), width=18)
    ImageDraw.Draw(im).ellipse([c - 34, c - 34, c + 34, c + 34], fill=(236, 236, 240, 255))
    return glow(im, 10, 1.0)


def icon_star4(sz):
    """generic four-point sparkle (astroid-like curve, drawn here, not the Gemini logo)"""
    s = 4; S = sz * s; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); c = S / 2; R = S * 0.46; pts = []
    for k in range(256):
        t = k / 256.0 * 2 * math.pi; ct, st = math.cos(t), math.sin(t)
        pts.append((c + R * math.copysign(abs(ct) ** 2.6, ct), c + R * math.copysign(abs(st) ** 2.6, st)))
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    g = arr2img(lin(S, S, [(0, (120, 160, 255, 255)), (0.5, (170, 120, 255, 255)), (1, (255, 140, 190, 255))], ang=45)); g.putalpha(m)
    return glow(g.resize((sz, sz), Image.LANCZOS), 8, 0.9)


def icon_chip(sz, label='G6'):
    s = 3; S = sz * s; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = S * 0.18
    for k in range(5):
        t = m + (S - 2 * m) * (k + 0.5) / 5.0
        for (x0, y0, x1, y1) in ((t - 6 * s, 0, t + 6 * s, m), (t - 6 * s, S - m, t + 6 * s, S), (0, t - 6 * s, m, t + 6 * s), (S - m, t - 6 * s, S, t + 6 * s)):
            d.rounded_rectangle([x0, y0, x1, y1], 3 * s, fill=(214, 180, 90, 255))
    d.rounded_rectangle([m, m, S - m, S - m], 14 * s, fill=(40, 40, 46, 255), outline=(150, 150, 160, 255), width=3 * s)
    d.text((S / 2, S / 2), label, font=F('poppins_bl', int(S * 0.26)), fill=(255, 220, 190, 255), anchor='mm')
    return im.resize((sz, sz), Image.LANCZOS)


# ------------------------------------------------------------ S13 reveal, S15 CTA
def google_white(fn='logo_google_putih.png', w=760):
    lg = Image.open(P_ROOT + '03_Aset/logo/google_2015_logo_pd.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
    lg = lg.resize((w, int(w * lg.height / lg.width)), Image.LANCZOS); wh = fill(lg.size, (255, 246, 240)); wh.putalpha(lg.getchannel('A'))
    save(pad(wh, 20), fn)


def cta_button(text, fn, col, stem):
    w, h = 430, 140; im = glass_card(w, h, 70, tint=tuple(int(v * 0.35) for v in col), border=col + (255,))
    im.alpha_composite(emoji(stem, 96), (30 + 24, 30 + 22))
    ImageDraw.Draw(im).text((30 + 140, 30 + h / 2), text, font=F('poppins_bl', 58), fill=WH, anchor='lm'); save(im, fn)


def copy_emoji():
    for stem in ('old_woman_3d_default', 'woman_3d_default', 'man_office_worker_3d_default', 'thermometer_3d', 'hot_beverage_3d',
                 'video_game_3d', 'snail_3d', 'airplane_3d', 'package_3d', 'spiral_calendar_3d', 'sun_3d', 'bell_with_slash_3d',
                 'high_voltage_3d', 'stopwatch_3d', 'eye_3d', 'sparkles_3d', 'speech_balloon_3d', 'trophy_3d', 'prohibited_3d',
                 'electric_plug_3d', 'battery_3d'):
        im = emoji(stem + '.png', 256); save(im, 'em_%s.png' % stem.replace('_3d_default', '').replace('_3d', ''))


if __name__ == '__main__':
    copy_emoji()
    for k in LABELS: label_png(k)
    for k in CAPS: cap_png(k)
    line_png('garis.png'); dot_png()
    for k in ('biru', 'pink', 'hijau', 'kuning', 'ungu', 'peach', 'merah'): line_png('garis_%s.png' % k, ACC[k], h=14)
    contact_chip('Ibu', 'Kontak favorit', 'old_woman_3d_default.png', 'biru', 'kontak_ibu.png')
    contact_chip('Pacar', 'Kontak favorit', 'woman_3d_default.png', 'pink', 'kontak_pacar.png')
    contact_chip('Bos', 'Kontak favorit', 'man_office_worker_3d_default.png', 'hijau', 'kontak_bos.png')
    call_card()
    big_number('5', 'angka_5.png', 1100, cols=((255, 236, 226), (255, 150, 120)))
    for k in ('biru', 'pink', 'hijau', 'kuning', 'ungu'): orb(ACC[k], 'orb_%s.png' % k)
    pill('Mode senyap', 'pill_senyap.png', icon='bell_with_slash_3d.png')
    pill('Tanpa lihat layar', 'pill_layar.png', icon='eye_3d.png')
    balloon(); stamp('DIHAPUS', 'stempel_dihapus.png'); temp_tag()
    ruler(); viewfinder()
    k = Image.open(P_ROOT + '03_Aset/foto/kota_malam_mixkit40654.png').convert('RGBA'); save(k, 'kota.png')
    chip_text('6,3 inci', 'chip_63.png', 58); badge_icon('sun_3d.png', 'Paling terang', 'yang pernah mereka tes', 'badge_terang.png')
    meter(); diag_line(1020)
    glass_bar(170, 900, (255, 160, 130), 'batang_hp.png'); glass_bar(170, 900, (205, 208, 216), 'batang_pesaing.png')
    text_png('Skor grafis', 'judul_grafik.png', 'poppins_bl', 66)
    text_png('3DMark Wild Life Extreme', 'sub_grafik.png', 'poppins_r', 34, col=(210, 210, 214))
    text_png('HP ini', 'lbl_hp_ini.png', 'poppins_sb', 44); text_png('Pesaing flagship', 'lbl_pesaing.png', 'poppins_sb', 44)
    text_png('Galaxy S26 Ultra', 'lbl_pesaing2.png', 'poppins_r', 30, col=(200, 200, 206))
    text_png('3.113', 'angka_3113.png', 'poppins_bl', 70); text_png('6.645', 'angka_6645.png', 'poppins_bl', 70)
    dashed(620); chip_text('< 1/2', 'chip_setengah.png', 56, acc='merah', tint=(60, 16, 18))
    mini_phone('canyon', 'hp_kecil.png'); mini_phone(None, 'hp_generik.png', generic=True)
    ram_chip(16, 'ram_16.png'); ram_chip(12, 'ram_12.png', col=(255, 110, 100)); arrow_down(); strike_tag('16 GB', 'tag_16_coret.png')
    text_png('Generasi sebelumnya', 'lbl_gen_lalu.png', 'poppins_r', 34, col=(210, 210, 214))
    price_tag('Harga naik', '+Rp1,8 juta', 'tag_naik.png', arrow='naik')
    price_tag('Mulai sekitar', 'Rp19,6 juta', 'tag_harga.png', w=700)
    cable(); cable_short(); chip_text('30 W', 'chip_30w.png', 64, acc='kuning'); progress()
    world_map(); stamp('BELUM RESMI', 'stempel_belum_resmi.png', size=96, angle=-8)
    text_png('Indonesia', 'lbl_indonesia.png', 'poppins_sb', 44); text_png('Amerika Serikat', 'lbl_as.png', 'poppins_sb', 40)
    bw = led_band(); json.dump({'led_w': bw}, open(G + 'led_pita.json', 'w')); podium()
    pillar(None, 'RAM 12 GB', None, 'pilar_ram.png', draw_icon=lambda s_: icon_chip(s_, 'RAM'))
    pillar(None, 'Memori 256 GB', None, 'pilar_memori.png', draw_icon=lambda s_: icon_chip(s_, '256'))
    pillar(None, 'HiLight', 'lampu warna per kontak', 'pilar_hilight.png', acc='pink', draw_icon=icon_hilight)
    pillar(None, 'Gemini', 'asisten AI', 'pilar_gemini.png', acc='ungu', draw_icon=icon_star4)
    pillar(None, 'Tensor G6', 'buatan Google sendiri', 'pilar_tensor.png', acc='kuning', draw_icon=lambda s_: icon_chip(s_, 'G6'))
    big_number('Pixel 11 Pro', 'teks_raksasa.png', 300, cols=((255, 236, 228), (255, 170, 140)), alpha=235)
    google_white(); badge_icon('spiral_calendar_3d.png', 'Rilis Agustus 2026', 'diumumkan 12 Agustus', 'kartu_rilis.png', acc='putih', w=700)
    text_png('Pantas ditunggu|masuk resmi?', 'cta_judul.png', 'poppins_bl', 76, maxw=940)
    cta_button('PANTAS', 'tombol_pantas.png', (61, 200, 120), 'trophy_3d.png')
    cta_button('NGGAK', 'tombol_nggak.png', (255, 77, 77), 'prohibited_3d.png')
    text_png('Tulis di komentar', 'teks_komen.png', 'poppins_sb', 44, col=(230, 230, 234))
    print('ok', len(os.listdir(TEX)))
