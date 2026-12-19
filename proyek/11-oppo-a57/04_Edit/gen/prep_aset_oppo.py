# prep_aset_oppo.py - 2D textures for the OPPO A57 "kenapa?" Short (Mie Tek Tech explainer format, adez 2026-12-07):
# navy blueprint grid stage, centre picture band (official oppo.com images, cover-cropped, brand hidden until scene 15),
# word-synced ALL CAPS captions with one accent keyword, section chips, giant ghost numbers, detailed badges / price tags,
# gauge, battery, phone front (official frame + drawn lock screen), VS cards, CTA button. Fluent 3D emoji (MIT).
#   python3 prep_aset_oppo.py   -> 04_Edit/tex
import json, math, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps, ImageEnhance
from tx import *
from common import G, P_ROOT

WEB = P_ROOT + '03_Aset/oppo_web/'
EMO = P_ROOT + '03_Aset/emoji_fluent/'
NAVY0 = (5, 12, 28); NAVY1 = (11, 29, 62); NAVY2 = (18, 44, 92); INK = (7, 16, 36)
MINT = (91, 227, 181); RED = (255, 77, 94); YEL = (255, 200, 60); WH = (255, 255, 255); SKY = (110, 170, 255)
ACC = {'mint': MINT, 'merah': RED, 'kuning': YEL, 'biru': SKY, 'putih': WH}
BW, BH = 1080, 860                      # picture band (y 470..1330)
BAND_Y = 900                            # band centre (px from top)
KB = 1.12                               # band textures are 12 % larger: slow push-in stays sharp
CAP_FONT = 'poppins_bl'

# ---------------------------------------------------------------- captions (word-synced chunks)
# scene: [(first word, text with *accent*, accent colour or None = scene default)]
CAPS = {
    1: [('pernah', 'PERNAH KEPIKIRAN'), ('nggak', '*NGGAK?*')],
    2: [('kenapa', 'KENAPA HP INI'), ('kameranya', 'KAMERANYA'), ('cuma', 'CUMA *13 MP*', 'merah')],
    3: [('padahal', 'PADAHAL SAINGANNYA'), ('udah', 'UDAH *50 MP?*', 'kuning')],
    4: [('jawabannya', '*JAWABANNYA*'), ('biayanya', 'BIAYANYA DIPINDAH'), ('dari', 'DARI *KAMERA*'), ('ke', 'KE HAL YANG KAMU'),
        ('pakai', 'PAKAI *TIAP HARI*')],
    5: [('contohnya', 'CONTOHNYA'), ('ngecas', 'NGECAS *33 WATT*')],
    6: [('10', '*10 MENIT* AJA'), ('cukup', 'CUKUP BUAT'), ('nonton', 'NONTON YOUTUBE'), ('hampir', 'HAMPIR *3 JAM*')],
    7: [('selain', 'SELAIN ITU'), ('speakernya', 'SPEAKERNYA *DUA*'), ('stereo', '*STEREO*')],
    8: [('kerasnya', 'KERASNYA SAMPAI'), ('85', '*85 DESIBEL*')],
    9: [('baterainya', 'BATERAINYA'), ('5000', '*5.000 mAh*')],
    10: [('ditinggal', 'DITINGGAL TIDUR'), ('semalaman', 'SEMALAMAN'), ('cuma', 'CUMA TURUN'), ('sekitar', 'SEKITAR *2 PERSEN*')],
    11: [('kurangnya', '*KURANGNYA*'), ('chipnya', 'CHIPNYA *HELIO G35*'), ('dan', 'DAN LAYARNYA *HD*')],
    12: [('jadi', 'JADI BUKAN BUAT'), ('game', '*GAME BERAT*')],
    13: [('harga', 'HARGA RILISNYA'), ('cuma', 'CUMA *2,4 JUTA*')],
    14: [('malah', 'MALAH *300 RIBU*'), ('lebih', 'LEBIH MURAH'), ('dari', 'DARI KAKAKNYA')],
    15: [('ini', 'INI *OPPO A57*')],
    16: [('kameranya', 'KAMERANYA'), ('dikorbankan', '*DIKORBANKAN*', 'merah'), ('biar', 'BIAR NGECAS,'), ('suara', 'SUARA,'),
         ('dan', 'DAN BATERAINYA'), ('naik', '*NAIK KELAS*', 'kuning')],
    17: [('kalau', 'KALAU KAMU,'), ('pilih', 'PILIH *FOTO TAJAM*', 'biru'), ('atau', 'ATAU *NGECAS KILAT?*'), ('coba', 'COBA *KOMEN*', 'kuning')],
}
CAP_ACC = {11: 'merah', 12: 'merah', 13: 'kuning', 14: 'kuning'}


def cap_png(k, j, txt, acc):
    t = rich(txt, CAP_FONT, 88, color=WH, hi=ACC[acc], maxw=2400, stroke=7, stroke_fill=INK, lh=1.0)
    im = pad(t, 34); sh = shadow(im.getchannel('A'), 10, (0, 9), 0.75, color=(0, 0, 0))
    save(over(sh, im), 'cap_%02d_%d.png' % (k, j))


# ---------------------------------------------------------------- stage
def stage():
    a = lin(1080, 1920, [(0, NAVY0), (0.45, NAVY1), (1, NAVY0)], ang=90)
    r = radial_arr(1080, 1920, [(0, NAVY2 + (150,)), (1, NAVY2 + (0,))], cx=0.5, cy=0.47, rx=0.75)
    im = arr2img(a); im.alpha_composite(arr2img(r)); save(im, 'bg_navy.png')
    # blueprint grid (tileable: cell 60 px, every 4th line brighter, + marks on the major crossings)
    gw, gh, cell = 1200, 2400, 60
    g = Image.new('RGBA', (gw, gh), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for i in range(0, gw + 1, cell):
        d.line([(i, 0), (i, gh)], fill=SKY + ((58,) if (i // cell) % 4 == 0 else (24,)), width=2 if (i // cell) % 4 == 0 else 1)
    for j in range(0, gh + 1, cell):
        d.line([(0, j), (gw, j)], fill=SKY + ((58,) if (j // cell) % 4 == 0 else (24,)), width=2 if (j // cell) % 4 == 0 else 1)
    for i in range(0, gw + 1, cell * 4):
        for j in range(0, gh + 1, cell * 4):
            d.line([(i - 9, j), (i + 9, j)], fill=SKY + (150,), width=2); d.line([(i, j - 9), (i, j + 9)], fill=SKY + (150,), width=2)
    save(g, 'grid.png')
    # vignette
    v = radial_arr(1080, 1920, [(0, (0, 0, 0, 0)), (0.62, (0, 0, 0, 0)), (1, (0, 0, 0, 200))], rx=0.62, ry=0.62)
    save(arr2img(v), 'vig.png')
    # band frame: glowing hairlines top + bottom, corner brackets, small blueprint ticks
    fw, fh = BW, BH + 40
    f = Image.new('RGBA', (fw, fh), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
    for y in (20, 20 + BH):
        d.line([(0, y), (fw, y)], fill=MINT + (230,), width=3)
    for (x0, y0, sx, sy) in ((26, 34, 1, 1), (fw - 26, 34, -1, 1), (26, 6 + BH, 1, -1), (fw - 26, 6 + BH, -1, -1)):
        d.line([(x0, y0), (x0 + 60 * sx, y0)], fill=WH + (235,), width=5); d.line([(x0, y0), (x0, y0 + 60 * sy)], fill=WH + (235,), width=5)
    for x in range(120, fw - 100, 40):
        d.line([(x, 20 - (9 if x % 200 == 0 else 5)), (x, 20)], fill=MINT + (170,), width=2)
    f = glow(f, 6, 1.4); save(f, 'band_frame.png')
    # inner shade of the band: darker edges so any picture sits in the navy stage
    sh = radial_arr(BW, BH, [(0, (0, 0, 0, 0)), (0.7, (0, 0, 0, 30)), (1, (2, 6, 16, 150))], rx=0.72, ry=0.78)
    e = lin(BW, BH, [(0, (2, 6, 16, 120)), (0.12, (2, 6, 16, 0)), (0.88, (2, 6, 16, 0)), (1, (2, 6, 16, 120))], ang=90)
    s_ = arr2img(sh); s_.alpha_composite(arr2img(e)); save(s_, 'band_shade.png')
    # plain dark band panel (scenes with graphics only)
    p = arr2img(lin(BW, BH, [(0, (9, 24, 52)), (1, (5, 13, 30))], ang=90))
    d = ImageDraw.Draw(p)
    for i in range(0, BW, 40): d.line([(i, 0), (i, BH)], fill=SKY + (20,))
    for j in range(0, BH, 40): d.line([(0, j), (BW, j)], fill=SKY + (20,))
    p.alpha_composite(arr2img(radial_arr(BW, BH, [(0, NAVY2 + (120,)), (1, NAVY2 + (0,))], rx=0.6)))
    save(p, 'b_panel.png')
    # soft light dot (glows / bokeh accents), white ring (sound waves / pulses), glow line
    save(arr2img(radial_arr(256, 256, [(0, (255, 255, 255, 255)), (0.35, (255, 255, 255, 90)), (1, (255, 255, 255, 0))])), 'glow.png')
    rr = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); ImageDraw.Draw(rr).ellipse([16, 16, 496, 496], outline=(255, 255, 255, 255), width=10)
    save(glow(rr, 8, 1.3), 'ring.png')


# ---------------------------------------------------------------- band pictures (official oppo.com images)
def cover(im, box, out=(int(BW * KB), int(BH * KB))):
    """crop box (x0, y0, x1, y1) of the source, resized to the band texture size"""
    return im.crop(box).resize(out, Image.LANCZOS)


def band_pictures():
    o = lambda f: Image.open(WEB + f).convert('RGB')
    R = BW / float(BH)
    def box(cx, cy, w, src):           # band-ratio box of width w centred at (cx, cy), kept inside the source
        h = w / R; W_, H_ = src.size
        x0 = min(max(cx - w / 2, 0), W_ - w); y0 = min(max(cy - h / 2, 0), H_ - h)
        return (int(x0), int(y0), int(x0 + w), int(y0 + h))
    kv = o('module-kv-bg-2560.jpg')                                  # logo at x 2640-2900, y 620-760: kept out
    cover(kv, (600, 1008, 2600, 2600)).save(T + 'b_kamera.jpg', quality=93)
    cover(kv, box(1450, 1800, 1150, kv)).save(T + 'b_kamera_dekat.jpg', quality=93)
    cover(kv, (0, 0, 2896, 2306)).save(T + 'b_kv_penuh.jpg', quality=93)    # with the logo (scene 15+)
    bat = o('module-experience-battery-bg-1920.jpg')
    cover(bat, box(1500, 980, 1780, bat)).save(T + 'b_cas.jpg', quality=93)
    cover(bat, box(1640, 1150, 1100, bat)).save(T + 'b_cas_dekat.jpg', quality=93)
    vol = o('module-experience-volume-bg-1920.jpg')
    cover(vol, box(1000, 760, 1750, vol)).save(T + 'b_volume.jpg', quality=93)
    cover(vol, box(700, 900, 1100, vol)).save(T + 'b_volume_dekat.jpg', quality=93)
    ram = o('module-experience-ram-bg-2560.jpg')
    cover(ram, box(900, 640, 1600, ram)).save(T + 'b_chip.jpg', quality=93)
    c1 = o('module-design-colors-1-1920.jpg'); c2 = o('module-design-colors-2-1920.jpg')
    cover(c1, box(1250, 780, 1700, c1)).save(T + 'b_hijau.jpg', quality=93)          # green, logo out of frame
    cover(c2, box(1150, 780, 1700, c2)).save(T + 'b_hitam.jpg', quality=93)          # black
    # half-band (540 x 860) versions for the colour split + VS cards
    hw, hh = int(540 * KB), int(860 * KB)
    def half(src, cx, cy, w):
        h = w * hh / float(hw); W_, H_ = src.size
        x0 = min(max(cx - w / 2, 0), W_ - w); y0 = min(max(cy - h / 2, 0), H_ - h)
        return src.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((hw, hh), Image.LANCZOS)
    half(c1, 1330, 700, 900).save(T + 'h_hijau.jpg', quality=93)
    half(c2, 1230, 700, 900).save(T + 'h_hitam.jpg', quality=93)
    qt = o('module-quality-test-bg-1920.jpg')
    cover(qt, box(1150, 900, 1800, qt)).save(T + 'b_batu.jpg', quality=93)
    # blurred dark backdrop for price scenes
    bb = cover(c1, box(1300, 740, 1800, c1)).filter(ImageFilter.GaussianBlur(22))
    ImageEnhance.Brightness(bb).enhance(0.45).save(T + 'b_harga.jpg', quality=92)


# ---------------------------------------------------------------- phone front (official frame + drawn screens)
def phone_front():
    fr = Image.open(WEB + 'module-experience-view-bg-mobile-1920.png').convert('RGBA').rotate(-90, expand=True)   # notch on top
    W_, H_ = fr.size                                   # 1212 x 2624; screen x 66..1155, y 138..2509
    sx0, sy0, sx1, sy1 = 60, 130, 1160, 2516
    mt = Image.open(WEB + 'module-experience-view-bg-2560.jpg').convert('RGB')   # 5120 x 2400 dusk mountains
    sw, shh = sx1 - sx0, sy1 - sy0; cw = int(2400 * sw / float(shh))
    wall = mt.crop((2320 - cw // 2, 0, 2320 + cw // 2, 2400)).resize((sw, shh), Image.LANCZOS).convert('RGBA')
    def screen(lock):
        sc = wall.copy()
        top = arr2img(lin(sw, shh, [(0, (0, 0, 0, 120)), (0.35, (0, 0, 0, 0)), (0.8, (0, 0, 0, 0)), (1, (0, 0, 0, 110))], ang=90)); sc.alpha_composite(top)
        d = ImageDraw.Draw(sc)
        d.text((60, 40), '02:14', font=F('poppins_sb', 40), fill=WH + (235,))
        bx = sw - 150; d.rounded_rectangle([bx, 50, bx + 70, 82], 8, outline=WH + (235,), width=4); d.rectangle([bx + 74, 60, bx + 80, 72], fill=WH + (235,))
        d.rectangle([bx + 8, 58, bx + 8 + int(54 * 0.98), 74], fill=MINT + (255,))
        d.text((bx - 92, 38), '98%', font=F('poppins_sb', 36), fill=WH + (235,))
        if lock:
            t = '02:14'; f = F('poppins_m', 300); tw = text_size(t, f)
            d.text(((sw - tw) / 2, 260), t, font=f, fill=WH + (245,))
            s = 'Selasa, 8 Desember'; f2 = F('poppins_m', 62); d.text(((sw - text_size(s, f2)) / 2, 620), s, font=f2, fill=WH + (225,))
            s = 'Mengisi daya  •  98%'; f3 = F('poppins_m', 50)
            d.text(((sw - text_size(s, f3)) / 2, shh - 260), s, font=f3, fill=WH + (215,))
        else:
            for i in range(4):                        # simple dock icons (rounded squares)
                x = 140 + i * 240; y = shh - 330
                d.rounded_rectangle([x, y, x + 170, y + 170], 46, fill=(255, 255, 255, 70), outline=(255, 255, 255, 120), width=3)
        im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); im.alpha_composite(sc, (sx0, sy0)); im.alpha_composite(fr)
        g = ImageDraw.Draw(im)                        # thin glass highlight
        hl = arr2img(lin(W_, H_, [(0, (255, 255, 255, 34)), (0.35, (255, 255, 255, 0)), (1, (255, 255, 255, 0))], ang=60))
        im = Image.composite(over(im, hl), im, im.getchannel('A').point(lambda v: 255 if v > 0 else 0))
        return im.resize((W_ * 2 // 3, H_ * 2 // 3), Image.LANCZOS)
    save(screen(True), 'hp_depan_kunci.png'); save(screen(False), 'hp_depan.png')


# ---------------------------------------------------------------- small helpers
def pill(txt, col, fg=INK, size=46, padx=34, h=None, icon=None, font='poppins_xb', outline=None, glowc=None, up=False):
    f = F(font, size); h = h or int(size * 1.75); tw = text_size(txt, f) + (int(size * 0.95) if up else 0)
    iw = int(h * 0.92) if icon else 0
    w = int(tw + 2 * padx + iw)
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    m = rrmask(w, h, h // 2)
    sh = Image.new('L', im.size, 0); sh.paste(m.point(lambda v: v * 0.6), (30, 40)); sh = sh.filter(ImageFilter.GaussianBlur(12))
    s_ = fill(im.size, (0, 0, 0)); s_.putalpha(sh); im.alpha_composite(s_)
    top = tuple(min(255, int(c * 1.12 + 18)) for c in col); bot = tuple(int(c * 0.82) for c in col)
    body = arr2img(lin(w, h, [(0, top), (1, bot)], ang=90)); body.putalpha(m); im.alpha_composite(body, (30, 30))
    gl = arr2img(lin(w, h // 2, [(0, (255, 255, 255, 90)), (1, (255, 255, 255, 0))], ang=90))
    gm = rrmask(w - 12, h // 2, h // 3); gl = gl.resize((w - 12, h // 2)); gl.putalpha(ImageChops.multiply(gl.getchannel('A'), gm))
    im.alpha_composite(gl, (36, 33))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 30, 30 + w - 1, 30 + h - 1], h // 2, outline=outline or (255, 255, 255, 110), width=2)
    if icon:
        e = Image.open(EMO + icon + '_3d.png').convert('RGBA').resize((int(h * 0.78), int(h * 0.78)), Image.LANCZOS)
        im.alpha_composite(e, (30 + padx // 2 + 4, 30 + int(h * 0.11)))
    asc, desc = f.getmetrics()
    d.text((30 + padx + iw, 30 + (h - (asc + desc)) / 2 + 3), txt, font=f, fill=tuple(fg) + (255,))
    if up:
        ax = 30 + padx + iw + text_size(txt, f) + size * 0.25; ay = 30 + h / 2; a_ = size * 0.36
        d.polygon([(ax, ay + a_ * 0.75), (ax + a_ * 1.3, ay + a_ * 0.75), (ax + a_ * 0.65, ay - a_ * 0.85)], fill=(20, 120, 80, 255))
    if glowc: im = glow(im, 14, 1.0)
    return im


def card(w, h, r=40, top=(20, 44, 90), bot=(8, 20, 46), border=MINT, a=240, bw=3):
    im = Image.new('RGBA', (w + 80, h + 80), (0, 0, 0, 0))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([40, 52, 40 + w, 52 + h], r, fill=170)
    s_ = fill(im.size, (0, 0, 0)); s_.putalpha(m.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(s_)
    b = arr2img(lin(w, h, [(0, top + (a,)), (1, bot + (a,))], ang=90)); b.putalpha(ImageChops.multiply(b.getchannel('A'), rrmask(w, h, r)))
    im.alpha_composite(b, (40, 40))
    hl = arr2img(lin(w, h, [(0, (255, 255, 255, 40)), (0.3, (255, 255, 255, 0)), (1, (255, 255, 255, 0))], ang=90))
    hl.putalpha(ImageChops.multiply(hl.getchannel('A'), rrmask(w, h, r))); im.alpha_composite(hl, (40, 40))
    ImageDraw.Draw(im).rounded_rectangle([40, 40, 40 + w - 1, 40 + h - 1], r, outline=tuple(border) + (230,), width=bw)
    return im


def ctext(d, cx, y, s, f, col, stroke=0, sf=INK, tracking=0):
    tw = text_size(s, f, tracking); draw_text(d, (cx - tw / 2, y), s, f, tuple(col) + ((255,) if len(col) == 3 else ()), tracking,
                                              **({'stroke_width': stroke, 'stroke_fill': sf} if stroke else {}))


def emo(stem, size):
    return Image.open(EMO + stem + '_3d.png').convert('RGBA').resize((size, size), Image.LANCZOS)


def ghost(txt, name, size=330):
    f = F('poppins_bl', size); tw = text_size(txt, f); asc, desc = f.getmetrics()
    im = Image.new('RGBA', (int(tw) + 60, asc + desc + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((30, 10), txt, font=f, fill=(150, 195, 255, 46), stroke_width=3, stroke_fill=(170, 210, 255, 150))
    if im.width > 1060: im = im.resize((1060, int(im.height * 1060.0 / im.width)), Image.LANCZOS)
    save(im, name)


# ---------------------------------------------------------------- scene graphics
def chips():
    save(pill('#1  NGECAS', MINT, icon='high_voltage', size=44), 'chip_1.png')
    save(pill('#2  SUARA', MINT, icon='speaker_high_volume', size=44), 'chip_2.png')
    save(pill('#3  BATERAI', MINT, icon='battery', size=44), 'chip_3.png')
    save(pill('TAPI... MINUSNYA', RED, fg=WH, icon='warning', size=44), 'chip_minus.png')
    save(pill('HARGANYA', YEL, icon='money_bag', size=44), 'chip_harga.png')
    save(pill('JAWABANNYA', SKY, fg=INK, icon='face_with_monocle', size=44), 'chip_jawab.png')
    save(pill('KESIMPULAN', YEL, icon='sparkles', size=44), 'chip_simpul.png')
    f = F('poppins_m', 30); t = '*klaim pabrikan'
    im = Image.new('RGBA', (int(text_size(t, f)) + 30, 56), (0, 0, 0, 0)); ImageDraw.Draw(im).text((15, 8), t, font=f, fill=(225, 235, 255, 200))
    save(im, 'catatan_klaim.png')
    for t, n in (('KENAPA?', 'gh_kenapa.png'), ('13 MP', 'gh_13mp.png'), ('50 MP', 'gh_50mp.png'), ('33W', 'gh_33w.png'),
                 ('3 JAM', 'gh_3jam.png'), ('STEREO', 'gh_stereo.png'), ('85 dB', 'gh_85db.png'), ('5000', 'gh_5000.png'),
                 ('-2%', 'gh_2persen.png'), ('G35', 'gh_g35.png'), ('Rp2,4 JT', 'gh_harga.png'), ('-300K', 'gh_300k.png'),
                 ('A57', 'gh_a57.png'), ('VS', 'gh_vs.png')):
        ghost(t, n)


def badges():
    # 13 MP red badge (camera weakness) + red lens ring
    w, h = 380, 200; im = card(w, h, r=34, top=(255, 96, 112), bot=(196, 30, 52), border=(255, 210, 215), bw=3); d = ImageDraw.Draw(im)
    ctext(d, 40 + w / 2, 40 + 18, 'KAMERA UTAMA', F('poppins_sb', 30), (255, 230, 233))
    ctext(d, 40 + w / 2, 40 + 50, '13 MP', F('poppins_bl', 112), WH)
    save(im, 'badge_13mp.png')
    rr = Image.new('RGBA', (520, 520), (0, 0, 0, 0)); ImageDraw.Draw(rr).ellipse([30, 30, 490, 490], outline=RED + (255,), width=14)
    save(glow(rr, 14, 1.6), 'ring_merah.png')
    # VS cards (scene 3): our 13 MP vs rivals 50 MP
    kam = Image.open(T + 'b_kamera_dekat.jpg').convert('RGBA')
    for side in ('kiri', 'kanan'):
        w, h = 470, 640
        im = card(w, h, r=42, border=RED if side == 'kiri' else YEL, bw=4); d = ImageDraw.Draw(im)
        ph = (430, 300)
        if side == 'kiri':
            p = ImageOps.fit(kam, ph, Image.LANCZOS, centering=(0.45, 0.45))
            p = ImageEnhance.Color(p).enhance(0.55)
        else:
            p = arr2img(lin(ph[0], ph[1], [(0, (40, 52, 80)), (1, (18, 24, 44))], ang=90))
            e = emo('camera_with_flash', 240); p.alpha_composite(e, ((ph[0] - 240) // 2, (ph[1] - 240) // 2 + 6))
        p.putalpha(rrmask(ph[0], ph[1], 26)); im.alpha_composite(p, (40 + 20, 40 + 20))
        ctext(d, 40 + w / 2, 40 + 345, 'HP INI' if side == 'kiri' else 'SAINGANNYA', F('poppins_xb', 46), (215, 228, 255))
        ctext(d, 40 + w / 2, 40 + 395, '13 MP' if side == 'kiri' else '50 MP', F('poppins_bl', 140), RED if side == 'kiri' else YEL)
        ctext(d, 40 + w / 2, 40 + 575, 'kamera utama' if side == 'kiri' else 'Realme C35  •  Redmi 10C', F('poppins_m', 30), (190, 205, 235))
        save(im, 'vs_%s.png' % side)
    save(pill('VS', WH, fg=INK, size=60, padx=30, font='poppins_bl'), 'vs_bulat.png')
    # money flow (scene 4): three target cards
    for k, (stem, t) in enumerate((('high_voltage', 'NGECAS'), ('speaker_high_volume', 'SUARA'), ('battery', 'BATERAI'))):
        w, h = 270, 300; im = card(w, h, r=36, border=MINT, bw=3); d = ImageDraw.Draw(im)
        im.alpha_composite(emo(stem, 170), (40 + (w - 170) // 2, 40 + 22))
        ctext(d, 40 + w / 2, 40 + 210, t, F('poppins_xb', 44), WH)
        save(im, 'tuju_%d.png' % k)
    w, h = 320, 340; im = card(w, h, r=36, top=(60, 30, 40), bot=(30, 12, 20), border=RED, bw=3); d = ImageDraw.Draw(im)
    im.alpha_composite(emo('camera', 210), (40 + (w - 210) // 2, 40 + 20))
    ctext(d, 40 + w / 2, 40 + 250, 'KAMERA', F('poppins_xb', 48), WH)
    save(im, 'asal_kamera.png')
    # 33 W badge
    f33 = F('poppins_bl', 170); w, h = int(text_size('33W', f33)) + 270, 270
    im = card(w, h, r=46, top=(40, 70, 120), bot=(12, 26, 60), border=YEL, bw=4); d = ImageDraw.Draw(im)
    im.alpha_composite(emo('high_voltage', 190), (40 + 22, 40 + 40))
    d.text((40 + 220, 40 + 6), '33W', font=F('poppins_bl', 170), fill=YEL + (255,), stroke_width=3, stroke_fill=(120, 80, 0))
    d.text((40 + 226, 40 + 196), 'FAST CHARGING', font=F('poppins_sb', 38), fill=(220, 232, 255, 255))
    save(im, 'badge_33w.png')
    # timer card + play card (scene 6) - numbers are live Text+ on top
    w, h = 440, 220; im = card(w, h, r=40); d = ImageDraw.Draw(im)
    im.alpha_composite(emo('stopwatch', 130), (40 + 18, 40 + 44)); d.text((40 + 160, 40 + 22), 'NGECAS', font=F('poppins_sb', 34), fill=(190, 214, 255, 255))
    save(im, 'kartu_timer.png')
    w, h = 520, 220; im = card(w, h, r=40, border=RED); d = ImageDraw.Draw(im)
    im.alpha_composite(emo('play_button', 130), (40 + 18, 40 + 44)); d.text((40 + 160, 40 + 22), 'NONTON VIDEO', font=F('poppins_sb', 34), fill=(190, 214, 255, 255))
    save(im, 'kartu_video.png')
    # stereo label
    save(pill('2 SPEAKER  •  STEREO', MINT, size=46, icon='speaker_high_volume'), 'label_stereo.png')
    # dB gauge (scene 8): 180 deg arc 0..100 dB, ticks, coloured zones; needle separate
    S = 2; R0 = 330; gw = 2 * R0 + 140; gh = R0 + 150
    g = Image.new('RGBA', (gw * S, gh * S), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    cx, cy = gw * S / 2, (R0 + 70) * S
    for i in range(0, 101):
        a = math.radians(180 - i * 1.8); t = i / 100.0
        col = tuple(int(v) for v in ramp(np.array([t]), [(0, MINT), (0.6, YEL), (0.85, (255, 140, 60)), (1, RED)])[0][:3])
        r1 = R0 * S; r0 = (R0 - (44 if i % 10 == 0 else 26)) * S
        d.line([(cx + r0 * math.cos(a), cy - r0 * math.sin(a)), (cx + r1 * math.cos(a), cy - r1 * math.sin(a))], fill=col + (255,), width=(7 if i % 10 == 0 else 4) * S)
        if i % 20 == 0:
            rl = (R0 - 92) * S; s = str(i); f = F('poppins_sb', 38 * S)
            d.text((cx + rl * math.cos(a) - text_size(s, f) / 2, cy - rl * math.sin(a) - 26 * S), s, font=f, fill=(210, 225, 255, 255))
    d.arc([cx - (R0 + 20) * S, cy - (R0 + 20) * S, cx + (R0 + 20) * S, cy + (R0 + 20) * S], 180, 360, fill=(150, 190, 255, 120), width=3 * S)
    g = g.resize((gw, gh), Image.LANCZOS); bgc = card(gw - 20, gh - 10, r=48)
    bgc.alpha_composite(g, (30, 40)); save(bgc, 'gauge_db.png')
    L_ = R0 - 40; nd = Image.new('RGBA', (2 * L_, 2 * L_), (0, 0, 0, 0)); d = ImageDraw.Draw(nd)     # square: rotation never clips
    d.polygon([(L_, L_ - 12), (2 * L_ - 4, L_), (L_, L_ + 12)], fill=WH + (255,)); d.ellipse([L_ - 28, L_ - 28, L_ + 28, L_ + 28], fill=RED + (255,), outline=WH + (255,), width=5)
    save(glow(nd, 6, 1.0), 'jarum.png')
    # battery (scene 9): shell + fill strip (wiped in), size 760 x 300
    bw_, bh_ = 760, 300; sh = Image.new('RGBA', (bw_ + 120, bh_ + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rounded_rectangle([40, 40, 40 + bw_, 40 + bh_], 56, outline=WH + (255,), width=14)
    d.rounded_rectangle([40 + bw_ + 10, 40 + bh_ * 0.32, 40 + bw_ + 48, 40 + bh_ * 0.68], 14, fill=WH + (255,))
    save(glow(sh, 10, 1.2), 'baterai_cangkang.png')
    fw_, fh_ = bw_ - 64, bh_ - 64
    fl = arr2img(lin(fw_, fh_, [(0, (150, 255, 210)), (0.5, MINT), (1, (30, 170, 120))], ang=90)); fl.putalpha(rrmask(fw_, fh_, 30))
    d = ImageDraw.Draw(fl)
    for x in range(0, fw_, 46): d.line([(x, 0), (x - 60, fh_)], fill=(255, 255, 255, 40), width=14)
    fl.putalpha(rrmask(fw_, fh_, 30)); save(fl, 'baterai_isi.png')
    # night battery pill (scene 10) - numbers live
    w, h = 420, 170; im = card(w, h, r=40, top=(24, 36, 80), bot=(10, 16, 40)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40 + 30, 40 + 52, 40 + 140, 40 + 112], 12, outline=WH + (255,), width=6)
    d.rectangle([40 + 144, 40 + 70, 40 + 152, 40 + 94], fill=WH + (255,)); d.rectangle([40 + 40, 40 + 62, 40 + 130, 40 + 102], fill=MINT + (255,))
    save(im, 'kartu_baterai.png')
    # minus tags (scene 11)
    for n, (t1, t2) in {'g35': ('HELIO G35', 'chip kelas pemula'), 'hd': ('LAYAR HD+', '720p  •  60 Hz')}.items():
        f1 = F('poppins_bl', 92); w = int(max(text_size(t1, f1), 380)) + 90; h = 210
        im = card(w, h, r=34, top=(255, 96, 112), bot=(170, 24, 44), border=(255, 210, 215)); d = ImageDraw.Draw(im)
        ctext(d, 40 + w / 2, 40 + 16, t1, f1, WH); ctext(d, 40 + w / 2, 40 + 136, t2, F('poppins_sb', 38), (255, 225, 228))
        save(im, 'tag_%s.png' % n)
    # game ban (scene 12)
    im = Image.new('RGBA', (560, 560), (0, 0, 0, 0)); im.alpha_composite(emo('video_game', 360), (100, 100))
    rg = Image.new('RGBA', (560 * 2, 560 * 2), (0, 0, 0, 0)); dr = ImageDraw.Draw(rg)
    dr.ellipse([60, 60, 1060, 1060], outline=RED + (255,), width=84)
    c_ = 560; r_ = 470; a_ = math.radians(45)
    dr.line([(c_ - r_ * math.cos(a_), c_ - r_ * math.sin(a_)), (c_ + r_ * math.cos(a_), c_ + r_ * math.sin(a_))], fill=RED + (255,), width=84)
    rg = rg.resize((560, 560), Image.LANCZOS); im.alpha_composite(shadow(rg.getchannel('A'), 8, (0, 6), 0.6)); im.alpha_composite(rg)
    save(im, 'game_dilarang.png')
    lr = Image.new('RGBA', (560, 560), (0, 0, 0, 0)); lr.alpha_composite(shadow(rg.getchannel('A'), 8, (0, 6), 0.6)); lr.alpha_composite(rg)
    save(lr, 'larangan.png')
    save(pill('BUKAN BUAT GAME BERAT', RED, fg=WH, size=46), 'label_game.png')


def price_tags():
    def ticket(w, h, top, bot, hole=True):
        im = Image.new('RGBA', (w + 100, h + 100), (0, 0, 0, 0))
        m = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(m)
        dm.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=255)
        dm.polygon([(0, h * 0.5 - 60), (60, h * 0.5), (0, h * 0.5 + 60)], fill=0)       # notch on the left
        if hole: dm.ellipse([60, h / 2 - 24, 108, h / 2 + 24], fill=0)
        sh = Image.new('L', im.size, 0); sh.paste(m.point(lambda v: int(v * 0.65)), (50, 66)); sh = sh.filter(ImageFilter.GaussianBlur(18))
        s_ = fill(im.size, (0, 0, 0)); s_.putalpha(sh); im.alpha_composite(s_)
        b = arr2img(lin(w, h, [(0, top), (1, bot)], ang=90)); b.putalpha(m); im.alpha_composite(b, (50, 50))
        hl = arr2img(lin(w, h, [(0, (255, 255, 255, 70)), (0.35, (255, 255, 255, 0)), (1, (255, 255, 255, 0))], ang=90))
        hl.putalpha(ImageChops.multiply(hl.getchannel('A'), m)); im.alpha_composite(hl, (50, 50))
        d = ImageDraw.Draw(im)
        for y in range(50 + 24, 50 + h - 24, 18): d.line([(50 + 150, y), (50 + 150, y + 9)], fill=(0, 0, 0, 70), width=3)   # perforation
        if hole: d.ellipse([50 + 60, 50 + h / 2 - 24, 50 + 108, 50 + h / 2 + 24], outline=(255, 255, 255, 160), width=3)
        return im, d
    # main tag: release price
    fp = F('poppins_bl', 142); w, h = int(text_size('Rp2.399.000', fp)) + 250, 400; im, d = ticket(w, h, (255, 252, 240), (238, 230, 205))
    d.rounded_rectangle([50 + 190, 50 + 36, 50 + 520, 50 + 92], 28, fill=INK + (255,))
    d.text((50 + 214, 50 + 41), 'HARGA RILIS', font=F('poppins_xb', 38), fill=YEL + (255,))
    d.text((50 + 186, 50 + 98), 'Rp2.399.000', font=F('poppins_bl', 142), fill=INK + (255,))
    d.text((50 + 194, 50 + 300), '4/64 GB  •  JULI 2022  •  RESMI INDONESIA', font=F('poppins_sb', 30), fill=(70, 80, 100, 255))
    e = emo('money_bag', 150); im.alpha_composite(e.rotate(-12, expand=True, resample=Image.BICUBIC), (50 + w - 150, 2))
    save(im, 'tag_harga.png')
    # big brother tag (old price) + strike line
    fk = F('poppins_bl', 112); w, h = int(text_size('Rp2.699.000', fk)) + 240, 300; im, d = ticket(w, h, (205, 212, 228), (160, 170, 192))
    d.text((50 + 186, 50 + 34), 'GENERASI SEBELUMNYA', font=F('poppins_xb', 32), fill=(60, 70, 92, 255))
    d.text((50 + 182, 50 + 76), 'Rp2.699.000', font=F('poppins_bl', 112), fill=(52, 60, 80, 255))
    d.text((50 + 190, 50 + 226), 'harga rilis 2022', font=F('poppins_m', 28), fill=(70, 80, 100, 255))
    save(im, 'tag_kakak.png')
    sw_ = int(text_size('Rp2.699.000', fk)) + 40; st = Image.new('RGBA', (sw_, 60), (0, 0, 0, 0)); ImageDraw.Draw(st).rounded_rectangle([0, 18, sw_ - 1, 42], 12, fill=RED + (255,)); save(glow(st, 6, 1.0), 'coret.png')
    # savings stamp
    fs_ = F('poppins_bl', 100); sw2 = int(text_size('Rp300 RIBU', fs_)) + 110
    s = Image.new('RGBA', (sw2, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle([20, 20, sw2 - 20, 280], 40, fill=(30, 150, 100, 235), outline=WH + (255,), width=8)
    d.rounded_rectangle([40, 40, sw2 - 40, 260], 30, outline=(255, 255, 255, 140), width=3)
    ctext(d, sw2 / 2, 52, 'LEBIH MURAH', F('poppins_xb', 46), (220, 255, 238)); ctext(d, sw2 / 2, 104, 'Rp300 RIBU', fs_, WH)
    s = s.rotate(8, expand=True, resample=Image.BICUBIC); save(glow(s, 8, 0.9), 'cap_hemat.png')


def reveal_and_cta():
    # white "OPPO A57" title from the official RGBA wordmark (black) + glow
    t = Image.open(WEB + 'module-kv-project-name-2560.png').convert('RGBA')
    a = t.getchannel('A'); wt = fill(t.size, WH); wt.putalpha(a)
    bb = a.getbbox(); wt = wt.crop(bb); wt = wt.resize((760, int(wt.height * 760.0 / wt.width)), Image.LANCZOS)
    wt = pad(wt, 60); sh = shadow(wt.getchannel('A'), 18, (0, 10), 0.7); gl = wt.filter(ImageFilter.GaussianBlur(26))
    gl.putalpha(gl.getchannel('A').point(lambda v: int(v * 0.55)))
    save(over(sh, gl, wt), 'judul_oppo_a57.png')
    # colour names (scene 16)
    save(pill('GLOWING GREEN', (120, 220, 190), size=40), 'warna_hijau.png')
    save(pill('GLOWING BLACK', (60, 66, 80), fg=WH, size=40), 'warna_hitam.png')
    # sacrifice + level up chips (scene 16)
    im = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); im.alpha_composite(emo('camera', 300), (30, 30))
    x = emo('cross_mark', 230); im.alpha_composite(x, (120, 110)); save(im, 'kamera_dikorbankan.png')
    for n, (t, ic) in {'ngecas': ('NGECAS', 'high_voltage'), 'suara': ('SUARA', 'speaker_high_volume'), 'baterai': ('BATERAI', 'battery')}.items():
        im = pill(t, MINT, size=50, icon=ic, up=True); save(im, 'naik_%s.png' % n)
    save(pill('NAIK KELAS!', YEL, size=64, icon='sparkles', font='poppins_bl'), 'naik_kelas.png')
    # VS choice cards (scene 17)
    foto = Image.open(WEB + 'module-photography-photo-1-right-bg-1920.jpg').convert('RGBA')
    cas = Image.open(T + 'b_cas_dekat.jpg').convert('RGBA')
    for n, src, t, ic, col in (('foto', foto, 'FOTO TAJAM', 'camera_with_flash', SKY), ('cas', cas, 'NGECAS KILAT', 'high_voltage', MINT)):
        w, h = 470, 700; im = card(w, h, r=42, border=col, bw=5); d = ImageDraw.Draw(im)
        p = ImageOps.fit(src, (430, 500), Image.LANCZOS, centering=(0.5, 0.35)); p.putalpha(rrmask(430, 500, 28)); im.alpha_composite(p, (60, 60))
        im.alpha_composite(emo(ic, 130), (40 + w - 150, 40 + 400))
        ctext(d, 40 + w / 2, 40 + 566, t, F('poppins_bl', 54), col)
        save(im, 'pilih_%s.png' % n)
    save(pill('COBA KOMEN', YEL, size=62, icon='speech_balloon', font='poppins_bl'), 'tombol_komen.png')


def emojis():
    for f in os.listdir(EMO):
        if f.endswith('.png'): shutil.copy(EMO + f, T + 'em_' + f.replace('_3d_default.png', '.png').replace('_3d.png', '.png'))


def captions():
    out = {}
    for k, items in CAPS.items():
        for j, it in enumerate(items):
            acc = it[2] if len(it) > 2 else CAP_ACC.get(k, 'mint')
            cap_png(k, j, it[1], acc); out['%d_%d' % (k, j)] = it[1]
    return out


if __name__ == '__main__':
    stage(); band_pictures(); phone_front(); chips(); badges(); price_tags(); reveal_and_cta(); emojis(); n = captions()
    print('captions', len(n), 'textures', len(os.listdir(T)))
