# prep.py - every 2D texture for Video 1 "Minimal Phone" in the "Halaman E-Ink" style (paper, ink, one orange accent).
# python prep.py [section ...]   sections: base screens icons s01 ... s16 caps   (no argument = all)
# All graphics are drawn here (line icons, receipts, stamps...). Photos/frames come from prep_foto.py.
import math, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
from tx import *

INK = (22, 22, 22); PAPER = (238, 235, 227); GREY = (138, 136, 131); LGREY = (200, 197, 189); ORANGE = (229, 83, 26)
EP = (214, 212, 204)                      # e-paper white
SW, SH = 829, 1106                        # screen texture size
X2 = 2


def A(c, a=255): return tuple(c) + (a,)


def paper_arr(w, h, seed=0, base=PAPER, fiber=True):
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w, 4), np.float32); a[..., :3] = base; a[..., 3] = 255
    n = rng.normal(0, 1, (h // 4 + 1, w // 4 + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 20) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) - 128
    a[..., :3] += n[..., None] * 0.18
    a[..., :3] += rng.normal(0, 2.2, (h, w))[..., None]
    if fiber:
        im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
        for _ in range(int(w * h / 9000)):
            x, y = rng.uniform(0, w), rng.uniform(0, h); L = rng.uniform(8, 40); ang = rng.uniform(0, math.pi)
            d.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))], fill=int(rng.uniform(20, 60)), width=1)
        f = np.asarray(im.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0
        a[..., :3] -= f[..., None] * 18
    return a


# ======================================================================================= base
def base():
    a = paper_arr(1080, 1920, 1)
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    r = np.hypot((xx - 540) / 540, (yy - 900) / 1100)
    a[..., :3] *= (1 - 0.10 * np.clip(r - 0.55, 0, 1))[..., None]
    arr2img(a).save(T + 'paper.png')
    arr2img(paper_arr(2048, 2048, 2)).save(T + 'paper3d.png')
    # grid + crop marks overlay
    g = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for k in range(1, 12):
        x = 60 + k * (960 / 12.0); d.line([(x, 0), (x, 1920)], fill=A(INK, 9), width=1)
    for y in range(0, 1920, 80): d.line([(0, y), (1080, y)], fill=A(INK, 6), width=1)
    for (x, y, sx, sy) in ((60, 150, 1, 1), (1020, 150, -1, 1), (60, 1800, 1, -1), (1020, 1800, -1, -1)):
        d.line([(x - 30 * sx, y), (x + 40 * sx, y)], fill=A(INK, 120), width=2); d.line([(x, y - 30 * sy), (x, y + 40 * sy)], fill=A(INK, 120), width=2)
    g.save(T + 'grid.png')
    # phone shadow (soft silhouette)
    m = rrmask(1000, 1823, 101); sh = Image.new('L', (1400, 2223), 0); sh.paste(m, (200, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(48)).point(lambda v: int(v * 0.55))
    out = Image.new('RGBA', sh.size, A((30, 26, 20))); out.putalpha(sh); out.save(T + 'mp_shadow.png')
    # e-ink refresh noise frame (partial refresh look)
    rng = np.random.default_rng(5)
    nz = (rng.random((240, 135)) > 0.5).astype(np.uint8) * 255
    Image.fromarray(nz).resize((1080, 1920), Image.NEAREST).convert('RGBA').save(T + 'refresh_noise.png')
    # page shading for the 3D page turn (darker towards the spine)
    pg = arr2img(lin(1080, 1920, [(0, (0, 0, 0, 70)), (0.08, (0, 0, 0, 0)), (1, (0, 0, 0, 0))], ang=0)); pg.save(T + 'page_shade.png')


HDR = {1: 'LAYAR', 2: 'LAYAR', 3: 'KEYBOARD', 4: 'MATA', 5: 'APLIKASI', 6: 'TAMPILAN', 7: 'BATERAI', 8: 'FISIK', 9: 'ULASAN',
       10: 'KEKURANGAN', 11: 'BATERAI', 12: 'KAMERA', 13: 'HARGA', 14: 'NAMA', 15: 'VERSI 2', 16: 'PENDAPAT'}


def headers():
    for n, lab in HDR.items():
        im = Image.new('RGBA', (960, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        f = F('swiss_b', 30); fi = F('georgia_i', 32)
        d.text((0, 12), 'hal.', font=fi, fill=A(GREY)); d.text((62, 10), '%02d' % n, font=F('swiss_b', 34), fill=A(INK))
        d.text((112, 14), '/ 16', font=F('swiss', 28), fill=A(GREY))
        tw = d.textlength(lab, font=f); x = 960 - tw
        d.rectangle([x - 34, 22, x - 16, 40], fill=A(ORANGE)); d.text((x, 12), lab, font=f, fill=A(INK))
        d.line([(0, 64), (960, 64)], fill=A(INK, 200), width=2)
        im.save(T + 'hdr_%02d.png' % n)


# ======================================================================================= screens
def scr_base():
    a = paper_arr(SW, SH, 7, base=EP, fiber=False); return arr2img(a)


def status(d, t='10:39'):
    d.text((26, 14), t, font=F('swiss_b', 30), fill=A(INK))
    # battery + signal glyphs
    d.rectangle([SW - 86, 22, SW - 40, 44], outline=A(INK), width=3); d.rectangle([SW - 40, 28, SW - 35, 38], fill=A(INK))
    d.rectangle([SW - 82, 26, SW - 56, 40], fill=A(INK))
    for k in range(4): d.rectangle([SW - 150 + k * 12, 44 - 6 - k * 5, SW - 142 + k * 12, 44], fill=A(INK))


def screens():
    scr_base().save(T + 'scr_blank.png')
    # home: text-only launcher
    im = scr_base(); d = ImageDraw.Draw(im); status(d)
    d.text((SW / 2 - d.textlength('10:39', font=F('swiss_b', 120)) / 2, 110), '10:39', font=F('swiss_b', 120), fill=A(INK))
    s2 = 'Kamis, 4 Desember'; d.text((SW / 2 - d.textlength(s2, font=F('swiss', 34)) / 2, 250), s2, font=F('swiss', 34), fill=A(INK))
    items = ['Telepon', 'Pesan', 'Kamera', 'Peta', 'Musik', 'Catatan', 'Buku', 'Pengaturan']
    for i, t in enumerate(items):
        f = F('swiss', 46); d.text((SW / 2 - d.textlength(t, font=f) / 2, 360 + i * 82), t, font=f, fill=A(INK))
    im.save(T + 'scr_home.png')
    # book page
    im = scr_base(); d = ImageDraw.Draw(im)
    d.text((60, 50), 'BAB 3', font=F('swiss_b', 26), fill=A(GREY))
    d.text((60, 90), 'Hari Tanpa Notifikasi', font=F('georgia_b', 44), fill=A(INK))
    txt = ('Pagi itu ia meninggalkan ponselnya di meja. Tidak ada getar, tidak ada lampu berkedip, tidak ada '
           'daftar pesan yang menuntut dibalas. Ia membuka buku yang sudah lama tertunda dan membaca dua puluh '
           'halaman tanpa terputus. Rasanya seperti menemukan kembali waktu yang selama ini hilang di antara '
           'layar yang terang dan notifikasi yang tidak pernah selesai. Siang harinya ia berjalan ke taman, '
           'memperhatikan daun yang jatuh, dan menyadari betapa sunyi itu menyenangkan.')
    f = F('georgia', 34); y = 170; line = ''
    for w in txt.split():
        if d.textlength(line + ' ' + w, font=f) > SW - 120:
            d.text((60, y), line.strip(), font=f, fill=A(INK)); y += 52; line = w
        else: line += ' ' + w
    d.text((60, y), line.strip(), font=f, fill=A(INK))
    d.text((SW / 2 - 20, SH - 70), '47', font=F('georgia_i', 30), fill=A(GREY))
    im.save(T + 'scr_book.png')
    # typing states
    full = 'halo, lagi apa?|aku lagi jarang|main HP nih :)'
    for k in range(6):
        im = scr_base(); d = ImageDraw.Draw(im); status(d)
        d.text((40, 90), 'Pesan baru', font=F('swiss_b', 40), fill=A(INK)); d.line([(40, 150), (SW - 40, 150)], fill=A(INK), width=2)
        n = int(len(full.replace('|', '')) * k / 5.0); s, out = 0, []
        for ln in full.split('|'):
            take = max(0, min(len(ln), n - s)); out.append(ln[:take]); s += len(ln)
        y = 190
        for ln in out:
            d.text((40, y), ln, font=F('swiss', 48), fill=A(INK)); y += 66
        if k < 5:
            li = max([i for i, ln in enumerate(out) if ln] or [0])
            lx = 40 + d.textlength(out[li], font=F('swiss', 48)); ly = 190 + li * 66
            d.rectangle([lx + 4, ly + 6, lx + 9, ly + 58], fill=A(INK))
        d.rounded_rectangle([SW - 220, SH - 120, SW - 40, SH - 50], 30, outline=A(INK), width=3)
        d.text((SW - 182, SH - 108), 'KIRIM', font=F('swiss_b', 34), fill=A(INK))
        im.save(T + 'scr_type_%d.png' % k)
    # install states
    apps = ['Pesan', 'Peta', 'Musik', 'Bank', 'Ojek', 'Kamera']
    for k in range(5):
        im = scr_base(); d = ImageDraw.Draw(im); status(d)
        d.text((40, 90), 'Toko aplikasi', font=F('swiss_b', 42), fill=A(INK)); d.line([(40, 150), (SW - 40, 150)], fill=A(INK), width=2)
        for i, a_ in enumerate(apps):
            y = 190 + i * 140
            d.rounded_rectangle([40, y, 140, y + 100], 22, outline=A(INK), width=4)
            d.text((170, y + 8), a_, font=F('swiss_b', 40), fill=A(INK))
            p = min(1.0, max(0.0, k / 4.0 * 1.6 - i * 0.12))
            d.rectangle([170, y + 66, SW - 60, y + 80], outline=A(INK), width=2); d.rectangle([170, y + 66, 170 + (SW - 230) * p, y + 80], fill=A(INK))
            if p >= 1: d.text((SW - 200, y + 8), 'Terpasang', font=F('swiss', 28), fill=A(INK))
        im.save(T + 'scr_inst_%d.png' % k)
    # colourful icon grid (a "normal" phone) - the only colour before scene 15
    im = Image.new('RGBA', (SW, SH), A((24, 26, 38))); d = ImageDraw.Draw(im)
    rng = random.Random(3); cols = [(255, 64, 90), (255, 160, 0), (40, 200, 120), (40, 140, 255), (170, 80, 255), (255, 90, 200), (0, 200, 220), (255, 210, 40)]
    for r in range(6):
        for c_ in range(4):
            x, y = 50 + c_ * 190, 120 + r * 160; col = cols[(r * 4 + c_) % len(cols)]
            g = arr2img(lin(130, 130, [(0, tuple(min(255, v + 50) for v in col)), (1, col)], ang=60)); g.putalpha(rrmask(130, 130, 34))
            im.alpha_composite(g, (x, y))
            if rng.random() < 0.35: d.ellipse([x + 104, y - 14, x + 140, y + 22], fill=A((255, 40, 40))); d.text((x + 114, y - 12), str(rng.randint(1, 9)), font=F('swiss_b', 26), fill=A((255, 255, 255)))
    im.save(T + 'scr_icons.png')
    # ghosting: current text + faint leftovers of earlier screens
    im = scr_base()
    for src, a_, dx in (('scr_book.png', 0.22, 0), ('scr_icons.png', 0.10, 0), ('scr_inst_2.png', 0.16, 0)):
        g = Image.open(T + src).convert('L').convert('RGB')
        g = Image.blend(Image.new('RGB', g.size, EP), g, a_)
        im = Image.blend(im.convert('RGB'), g, 0.5).convert('RGBA')
    d = ImageDraw.Draw(im); status(d)
    home = Image.open(T + 'scr_home.png').convert('RGBA'); im = Image.blend(im, home, 0.55)
    im.save(T + 'scr_ghost.png')
    # video player (YouTube-like player WITHOUT any logo) for scene 11
    im = scr_base(); d = ImageDraw.Draw(im); status(d)
    v = Image.open(T + 'scr_vid_04.png').resize((SW - 60, int((SW - 60) * 0.62)))
    im.paste(v, (30, 120)); y = 120 + v.size[1] + 20
    d.rectangle([30, y, SW - 30, y + 10], outline=A(INK), width=2); d.rectangle([30, y, 30 + (SW - 60) * 0.35, y + 10], fill=A(INK))
    d.text((30, y + 30), 'Video panjang - 3:00:00', font=F('swiss_b', 38), fill=A(INK))
    for i in range(4):
        yy = y + 110 + i * 120; d.rectangle([30, yy, 230, yy + 100], fill=A(LGREY)); d.rectangle([250, yy + 10, SW - 60, yy + 30], fill=A(LGREY)); d.rectangle([250, yy + 50, SW - 200, yy + 66], fill=A(LGREY))
    im.save(T + 'scr_player.png')
    # AMOLED wallpaper for version 2
    a = radial_arr(SW, SH, [(0, (255, 120, 60)), (0.35, (230, 40, 140)), (0.7, (70, 40, 200)), (1, (10, 10, 40))], cx=0.3, cy=0.35, rx=0.9)
    b = radial_arr(SW, SH, [(0, (0, 230, 200, 200)), (1, (0, 0, 0, 0))], cx=0.85, cy=0.85, rx=0.6)
    im = arr2img(a); im.alpha_composite(arr2img(b)); d = ImageDraw.Draw(im)
    d.text((SW / 2 - d.textlength('10:39', font=F('swiss_b', 130)) / 2, 160), '10:39', font=F('swiss_b', 130), fill=(255, 255, 255, 255))
    for i in range(3):
        for c_ in range(4):
            x, y = 70 + c_ * 180, 640 + i * 150; col = cols[(i * 4 + c_ + 2) % len(cols)]
            g = arr2img(lin(110, 110, [(0, tuple(min(255, v + 60) for v in col)), (1, col)], ang=60)); g.putalpha(rrmask(110, 110, 30)); im.alpha_composite(g, (x, y))
    im.save(T + 'scr_amoled.png')


# ======================================================================================= icons (ink line art)
def ic(sz=360):
    return Image.new('RGBA', (sz * X2, sz * X2), (0, 0, 0, 0))


def fin(im, name, shadow_=False):
    im = im.resize((im.size[0] // X2, im.size[1] // X2), Image.LANCZOS)
    im.save(T + name); return im


def icons():
    s = X2; W8 = 12 * s; C = A(INK); O = A(ORANGE)
    # eye
    im = ic(); d = ImageDraw.Draw(im); w, h = im.size
    d.arc([40 * s, 90 * s, 320 * s, 330 * s], 200, 340, fill=C, width=W8); d.arc([40 * s, 30 * s, 320 * s, 270 * s], 20, 160, fill=C, width=W8)
    d.ellipse([130 * s, 130 * s, 230 * s, 230 * s], outline=C, width=W8); d.ellipse([162 * s, 162 * s, 198 * s, 198 * s], fill=C)
    fin(im, 'ic_eye.png')
    # sun
    im = ic(); d = ImageDraw.Draw(im)
    d.ellipse([110 * s, 110 * s, 250 * s, 250 * s], outline=C, width=W8)
    for k in range(10):
        a = k * math.pi / 5; r0, r1 = 105, 160
        d.line([(180 * s + r0 * s * math.cos(a), 180 * s + r0 * s * math.sin(a)), (180 * s + r1 * s * math.cos(a), 180 * s + r1 * s * math.sin(a))], fill=C, width=W8)
    fin(im, 'ic_sun.png')
    # clock (face only; hands are animated in Fusion: ic_hand_h / ic_hand_m)
    im = ic(); d = ImageDraw.Draw(im)
    d.ellipse([40 * s, 40 * s, 320 * s, 320 * s], outline=C, width=W8)
    for k in range(12):
        a = k * math.pi / 6; r0 = 112 if k % 3 else 100
        d.line([(180 * s + r0 * s * math.cos(a), 180 * s + r0 * s * math.sin(a)), (180 * s + 124 * s * math.cos(a), 180 * s + 124 * s * math.sin(a))], fill=C, width=6 * s)
    d.ellipse([168 * s, 168 * s, 192 * s, 192 * s], fill=C)
    fin(im, 'ic_clock.png')
    for nm, L, wd in (('ic_hand_m.png', 105, 10), ('ic_hand_h.png', 70, 14)):
        im = ic(); d = ImageDraw.Draw(im); d.line([(180 * s, 180 * s), (180 * s, (180 - L) * s)], fill=C, width=wd * s)
        d.ellipse([(180 - wd / 2) * s, (180 - L - wd / 2) * s, (180 + wd / 2) * s, (180 - L + wd / 2) * s], fill=C); fin(im, nm)
    # orange cross
    im = ic(); d = ImageDraw.Draw(im)
    d.line([(70 * s, 70 * s), (290 * s, 290 * s)], fill=O, width=26 * s); d.line([(290 * s, 70 * s), (70 * s, 290 * s)], fill=O, width=26 * s)
    fin(im, 'ic_cross.png')
    # check mark
    im = ic(); d = ImageDraw.Draw(im); d.line([(70 * s, 190 * s), (150 * s, 270 * s), (300 * s, 90 * s)], fill=O, width=26 * s, joint='curve'); fin(im, 'ic_check.png')
    # hourglass
    im = ic(); d = ImageDraw.Draw(im)
    d.line([(90 * s, 50 * s), (270 * s, 50 * s)], fill=C, width=W8); d.line([(90 * s, 310 * s), (270 * s, 310 * s)], fill=C, width=W8)
    d.line([(110 * s, 50 * s), (110 * s, 90 * s), (180 * s, 180 * s), (110 * s, 270 * s), (110 * s, 310 * s)], fill=C, width=W8, joint='curve')
    d.line([(250 * s, 50 * s), (250 * s, 90 * s), (180 * s, 180 * s), (250 * s, 270 * s), (250 * s, 310 * s)], fill=C, width=W8, joint='curve')
    d.polygon([(130 * s, 300 * s), (230 * s, 300 * s), (180 * s, 240 * s)], fill=O)
    fin(im, 'ic_hourglass.png')
    # play button (generic circle, no logo)
    im = ic(); d = ImageDraw.Draw(im)
    d.ellipse([40 * s, 40 * s, 320 * s, 320 * s], outline=C, width=W8); d.polygon([(145 * s, 110 * s), (145 * s, 250 * s), (255 * s, 180 * s)], fill=C)
    fin(im, 'ic_play.png')
    # shopping bag (app store, no logo): trapezoid bag + thin handle
    im = ic(); d = ImageDraw.Draw(im)
    d.polygon([(80 * s, 130 * s), (280 * s, 130 * s), (300 * s, 320 * s), (60 * s, 320 * s)], outline=C, width=W8)
    d.arc([130 * s, 60 * s, 230 * s, 200 * s], 180, 360, fill=C, width=10 * s)
    d.polygon([(160 * s, 185 * s), (160 * s, 275 * s), (230 * s, 230 * s)], fill=O)
    fin(im, 'ic_bag.png')
    # fingerprint (concentric loops, each broken by a small gap)
    im = ic(); d = ImageDraw.Draw(im)
    for k, r in enumerate((22, 46, 70, 94, 118, 142)):
        rx, ry = r * 0.82, r
        g0 = (35 + k * 57) % 360
        d.arc([(180 - rx) * s, (190 - ry) * s, (180 + rx) * s, (190 + ry) * s], g0 + 28, g0 + 360 - 10, fill=C, width=10 * s)
    d.ellipse([174 * s, 184 * s, 186 * s, 196 * s], fill=O)
    fin(im, 'ic_finger.png')
    # headphone plug (3.5 mm)
    im = Image.new('RGBA', (300 * s, 900 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([100 * s, 380 * s, 200 * s, 700 * s], 26 * s, fill=C)
    d.rectangle([128 * s, 120 * s, 172 * s, 380 * s], fill=A((120, 120, 118)))
    for y in (180, 250, 320): d.rectangle([128 * s, y * s, 172 * s, (y + 10) * s], fill=C)
    d.ellipse([128 * s, 96 * s, 172 * s, 140 * s], fill=A((120, 120, 118)))
    d.line([(150 * s, 700 * s), (150 * s, 880 * s)], fill=C, width=16 * s)
    fin(im, 'ic_plug.png')
    # balance scale
    im = Image.new('RGBA', (620 * s, 520 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(310 * s, 80 * s), (310 * s, 470 * s)], fill=C, width=W8); d.line([(200 * s, 470 * s), (420 * s, 470 * s)], fill=C, width=W8)
    d.line([(90 * s, 120 * s), (530 * s, 120 * s)], fill=C, width=W8); d.ellipse([292 * s, 62 * s, 328 * s, 98 * s], fill=O)
    for x in (110, 510):
        d.line([(x * s, 120 * s), ((x - 70) * s, 300 * s)], fill=C, width=6 * s); d.line([(x * s, 120 * s), ((x + 70) * s, 300 * s)], fill=C, width=6 * s)
        d.arc([(x - 95) * s, 240 * s, (x + 95) * s, 360 * s], 0, 180, fill=C, width=W8)
    fin(im, 'ic_scale.png')
    # battery outline + dither fill (fill is clipped in Fusion)
    im = Image.new('RGBA', (360 * s, 640 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30 * s, 60 * s, 330 * s, 620 * s], 36 * s, outline=C, width=14 * s); d.rounded_rectangle([120 * s, 20 * s, 240 * s, 64 * s], 12 * s, fill=C)
    fin(im, 'ic_bat.png')
    pat = Image.new('RGBA', (240, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(pat)
    for y in range(0, 520, 8):
        for x in range(0, 240, 8):
            if (x // 8 + y // 8) % 2 == 0: d.rectangle([x, y, x + 5, y + 5], fill=C)
    d.rectangle([0, 0, 239, 519], outline=C, width=6); pat.save(T + 'bat_fill.png')
    # calendar pages
    for i, (dname, num_) in enumerate((('SENIN', '1'), ('SELASA', '2'), ('RABU', '3'))):
        im = Image.new('RGBA', (420, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        pa = arr2img(paper_arr(420, 460, 10 + i, base=(246, 244, 238), fiber=False)); pa.putalpha(rrmask(420, 460, 18)); im.alpha_composite(pa)
        d.rounded_rectangle([0, 0, 419, 110], 18, fill=A(ORANGE if i == 2 else INK)); d.rectangle([0, 80, 419, 110], fill=A(ORANGE if i == 2 else INK))
        for x in (110, 310): d.ellipse([x - 16, 30, x + 16, 62], fill=A(PAPER))
        f = F('swiss_b', 50); d.text((210 - d.textlength(dname, font=f) / 2, 120 + 6), dname, font=f, fill=A(INK))
        f = F('swiss_b', 210); d.text((210 - d.textlength(num_, font=f) / 2, 170), num_, font=f, fill=A(INK))
        d.text((210 - d.textlength('hari ke-', font=F('georgia_i', 34)) / 2, 405), 'hari ke-', font=F('georgia_i', 34), fill=A(GREY))
        d.rounded_rectangle([0, 0, 419, 459], 18, outline=A(INK, 160), width=3)
        im.save(T + 'cal_%d.png' % i)


# ======================================================================================= scene graphics
def chip(text, size=44, fg=INK, bgc=None, border=INK, pad=(26, 14), font='swiss_b', r=None, dot=None):
    t = rich(text, font, size, color=fg, hi=ORANGE, maxw=2000)
    w, h = t.size[0] + 2 * pad[0] + (34 if dot else 0), t.size[1] + 2 * pad[1]
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rr = h // 2 if r is None else r
    if bgc: d.rounded_rectangle([6, 8, w + 6, h + 8], rr, fill=A((0, 0, 0), 40))
    if bgc or border:   # PIL draws with white ink when fill and outline are both None
        d.rounded_rectangle([4, 4, w + 4, h + 4], rr, fill=A(bgc) if bgc else None, outline=A(border) if border else None, width=4)
    x0 = 4 + pad[0]
    if dot: d.ellipse([x0, h / 2 - 8, x0 + 16, h / 2 + 8], fill=A(dot)); x0 += 34
    im.alpha_composite(t, (int(x0), int(4 + pad[1])))
    return im


def stamp(text, col=ORANGE, size=96, rot=-8):
    t = rich(text, 'swiss_k', size, color=col, maxw=3000)
    w, h = t.size[0] + 60, t.size[1] + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w - 5, h - 5], 18, outline=A(col), width=10); im.alpha_composite(t, (30, 20))
    # worn ink texture
    rng = np.random.default_rng(len(text)); a = np.asarray(im.getchannel('A'), np.float32)
    holes = rng.random(a.shape) < 0.10; a[holes] *= 0.35
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    return im


def big(text, size=230, col=INK, font='swiss_b', hi=ORANGE, tracking=-4):
    return rich(text, font, size, color=col, hi=hi, maxw=3000, tracking=tracking)


def s01():
    save(chip('≈ 6 fps', 40, bgc=(246, 244, 238), dot=ORANGE), 's01_fps.png')
    save(chip('HP biasa: 60 fps', 32, fg=GREY, border=GREY, bgc=(246, 244, 238)), 's01_fps60.png')


def s02():
    # diagonal measuring line for the 4.3" screen (drawn on the screen-size canvas; revealed by a wipe in Fusion)
    im = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(30, SH - 30), (SW - 30, 30)], fill=A(ORANGE), width=8)
    for (x, y) in ((30, SH - 30), (SW - 30, 30)):
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=A(ORANGE))
    im.save(T + 's02_diag.png')
    save(big('4,3', 220, col=INK), 's02_43.png')
    save(chip('inci', 40, fg=GREY, border=None), 's02_inci.png')
    # exploded layers (same size as the screen)
    g = arr2img(lin(SW, SH, [(0, (220, 236, 255, 70)), (0.5, (255, 255, 255, 25)), (1, (200, 220, 255, 60))], ang=60))
    d = ImageDraw.Draw(g); d.rectangle([0, 0, SW - 1, SH - 1], outline=A((90, 110, 140), 200), width=6)
    d.line([(60, SH * 0.25), (SW * 0.45, 60)], fill=(255, 255, 255, 170), width=18); d.line([(120, SH * 0.32), (SW * 0.55, 90)], fill=(255, 255, 255, 110), width=8)
    g.save(T + 's02_glass.png')
    im = Image.new('RGBA', (SW, SH), A(EP)); d = ImageDraw.Draw(im); rng = random.Random(4)
    for y in range(30, SH, 60):
        for x in range(30 + (y // 60 % 2) * 30, SW, 60):
            d.ellipse([x - 26, y - 26, x + 26, y + 26], outline=A(INK, 160), width=3)
            for k in range(7):
                a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 16); col = INK if rng.random() < 0.5 else (250, 250, 250)
                d.ellipse([x + r * math.cos(a) - 5, y + r * math.sin(a) - 5, x + r * math.cos(a) + 5, y + r * math.sin(a) + 5], fill=A(col))
    im.save(T + 's02_ink.png')
    im = Image.new('RGBA', (SW, SH), A((60, 70, 64))); d = ImageDraw.Draw(im)
    for k in range(0, SW, 40): d.line([(k, 0), (k, SH)], fill=A((90, 104, 96)), width=2)
    for k in range(0, SH, 40): d.line([(0, k), (SW, k)], fill=A((90, 104, 96)), width=2)
    for k in range(12):
        x = 60 + k * 60; d.rectangle([x, SH - 90, x + 30, SH - 40], fill=A((200, 170, 90)))
    im.save(T + 's02_panel.png')
    for nm, txt in (('s02_l1.png', 'kaca'), ('s02_l2.png', 'film *e-ink* (kapsul mikro)'), ('s02_l3.png', 'panel elektronik')):
        save(chip(txt, 38, bgc=PAPER), nm)
    # capsule close-up (2D inset): one microcapsule with black/white pigments
    im = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([10, 10, 410, 410], fill=A(EP), outline=A(INK), width=8)
    rng = random.Random(9)
    for k in range(60):
        top = k < 30; x = rng.uniform(80, 340); y = rng.uniform(60, 190) if top else rng.uniform(230, 360)
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=A((250, 250, 250) if top else INK), outline=A(INK, 120), width=2)
    save(im, 's02_capsule.png')
    # generic e-reader (line art + book page), no brand
    im = Image.new('RGBA', (560, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 550, 750], 40, fill=A((52, 52, 56)), outline=A(INK), width=6)
    pg = Image.open(T + 'scr_book.png').resize((460, 614)); im.paste(pg, (50, 50))
    save(im, 's02_ereader.png')
    save(chip('alat baca buku digital', 36, bgc=PAPER), 's02_ereader_lbl.png')


def s03():
    save(big('35', 260), 's03_35.png'); save(chip('TOMBOL', 44, bgc=PAPER), 's03_tombol.png')
    # old keyboard phone (generic line sketch)
    im = Image.new('RGBA', (440 * X2, 760 * X2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = X2; C = A(INK)
    d.rounded_rectangle([20 * s, 20 * s, 420 * s, 740 * s], 50 * s, outline=C, width=10 * s)
    d.rectangle([60 * s, 70 * s, 380 * s, 330 * s], outline=C, width=8 * s)
    d.line([(160 * s, 380 * s), (280 * s, 380 * s)], fill=C, width=8 * s); d.ellipse([196 * s, 356 * s, 244 * s, 404 * s], outline=C, width=8 * s)
    for r in range(4):
        for c_ in range(5):
            x, y = 60 + c_ * 66, 440 + r * 72
            d.rounded_rectangle([x * s, y * s, (x + 52) * s, (y + 52) * s], 14 * s, outline=C, width=6 * s)
    for k in range(3):
        d.line([(80 * s, (110 + k * 60) * s), ((300 - k * 50) * s, (110 + k * 60) * s)], fill=A(GREY), width=10 * s)
    fin(im, 's03_oldphone.png')
    save(chip('HP keyboard *zaman dulu*', 38, bgc=PAPER), 's03_old_lbl.png')
    # key highlight (orange outline that flashes on a pressed key)
    im = Image.new('RGBA', (100, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([4, 4, 95, 95], 18, outline=A(ORANGE), width=7)
    im.save(T + 's03_keyhl.png')
    for nm, wk in (('1', 1), ('15', 1.5), ('5', 5.0)):        # exact key sizes (front texture px x2)
        w, h = int((89.6 * wk - 10) * 2), 164
        im = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([4, 4, w + 11, h + 11], 22, outline=A(ORANGE), width=8)
        d.rounded_rectangle([12, 12, w + 3, h + 3], 16, fill=A(ORANGE, 60))
        im.save(T + 's03_keyhl_%s.png' % nm)


def s04():
    # blue light rays from a normal phone (fan of beams)
    im = Image.new('RGBA', (900, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(9):
        a = math.radians(-26 + k * 6.5); L = 820
        d.line([(30, 350), (30 + L * math.cos(a), 350 + L * math.sin(a))], fill=(60, 120, 255, 150), width=10)
    im = im.filter(ImageFilter.GaussianBlur(2)); im = glow(im, 10, 1.2); im.save(T + 's04_rays.png')
    # generic bright LCD phone (line art)
    im = Image.new('RGBA', (360, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, 354, 714], 46, fill=A((30, 30, 34)), outline=A(INK), width=6)
    g = arr2img(lin(300, 620, [(0, (150, 200, 255)), (1, (90, 140, 255))])); im.paste(g, (30, 50), rrmask(300, 620, 30))
    save(glow(pad(im, 60), 40, 0.9), 's04_lcd.png')
    # reflected light arrows (sun -> e-ink -> eye)
    im = Image.new('RGBA', (700, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(3):
        y = 60 + k * 50; d.line([(20, y), (330, 260 + k * 30)], fill=A(INK), width=6); d.line([(330, 260 + k * 30), (660, 60 + k * 50)], fill=A(INK), width=6)
    save(im, 's04_reflect.png')
    save(chip('memantulkan cahaya', 34, bgc=PAPER), 's04_lbl_e.png'); save(chip('cahaya biru', 34, fg=(40, 90, 230), border=(40, 90, 230), bgc=PAPER), 's04_lbl_b.png')
    save(chip('nyaman dibaca *lama*', 38, bgc=PAPER, dot=INK), 's04_lama.png'); save(chip('jelas di bawah *matahari*', 38, bgc=PAPER, dot=INK), 's04_terik.png')


def s05():
    save(chip('Android 14', 54, bgc=(246, 244, 238), dot=ORANGE), 's05_android.png')
    save(chip('Play Store', 54, bgc=(246, 244, 238), dot=ORANGE), 's05_store.png')
    apps = [('Pesan', 'chat'), ('Peta', 'pin'), ('Musik', 'note'), ('Kamera', 'cam'), ('Bank', 'card'), ('Ojek', 'bike')]
    for i, (nm, kind) in enumerate(apps):
        s = X2; im = Image.new('RGBA', (260 * s, 300 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); C = A(INK)
        pa = arr2img(paper_arr(260 * s, 260 * s, 20 + i, base=(247, 245, 240), fiber=False)); pa.putalpha(rrmask(260 * s, 260 * s, 50 * s))
        sh = shadow(rrmask(260 * s, 260 * s, 50 * s), 14 * s, (0, 10 * s), 0.35); im.alpha_composite(sh); im.alpha_composite(pa)
        d.rounded_rectangle([2 * s, 2 * s, 258 * s, 258 * s], 50 * s, outline=A(INK, 180), width=4 * s)
        cx, cy = 130 * s, 120 * s
        if kind == 'chat':
            d.rounded_rectangle([cx - 70 * s, cy - 50 * s, cx + 70 * s, cy + 40 * s], 24 * s, outline=C, width=10 * s); d.polygon([(cx - 30 * s, cy + 36 * s), (cx - 50 * s, cy + 70 * s), (cx, cy + 38 * s)], fill=C)
        elif kind == 'pin':
            d.ellipse([cx - 50 * s, cy - 70 * s, cx + 50 * s, cy + 30 * s], outline=C, width=10 * s); d.polygon([(cx - 40 * s, cy + 10 * s), (cx + 40 * s, cy + 10 * s), (cx, cy + 80 * s)], fill=C); d.ellipse([cx - 18 * s, cy - 38 * s, cx + 18 * s, cy - 2 * s], fill=A(ORANGE))
        elif kind == 'note':
            d.line([(cx - 20 * s, cy + 50 * s), (cx - 20 * s, cy - 60 * s), (cx + 50 * s, cy - 75 * s), (cx + 50 * s, cy + 35 * s)], fill=C, width=10 * s); d.ellipse([cx - 60 * s, cy + 30 * s, cx - 14 * s, cy + 70 * s], fill=C); d.ellipse([cx + 10 * s, cy + 15 * s, cx + 56 * s, cy + 55 * s], fill=C)
        elif kind == 'cam':
            d.rounded_rectangle([cx - 80 * s, cy - 45 * s, cx + 80 * s, cy + 60 * s], 18 * s, outline=C, width=10 * s); d.ellipse([cx - 35 * s, cy - 25 * s, cx + 35 * s, cy + 45 * s], outline=C, width=10 * s); d.rectangle([cx - 30 * s, cy - 66 * s, cx + 20 * s, cy - 45 * s], fill=C)
        elif kind == 'card':
            d.rounded_rectangle([cx - 85 * s, cy - 55 * s, cx + 85 * s, cy + 55 * s], 14 * s, outline=C, width=10 * s); d.rectangle([cx - 85 * s, cy - 25 * s, cx + 85 * s, cy - 5 * s], fill=C); d.rectangle([cx - 60 * s, cy + 20 * s, cx - 10 * s, cy + 32 * s], fill=A(ORANGE))
        else:
            for x in (cx - 50 * s, cx + 50 * s): d.ellipse([x - 30 * s, cy + 10 * s, x + 30 * s, cy + 70 * s], outline=C, width=9 * s)
            d.line([(cx - 50 * s, cy + 40 * s), (cx - 10 * s, cy - 20 * s), (cx + 30 * s, cy - 20 * s), (cx + 50 * s, cy + 40 * s)], fill=C, width=9 * s); d.line([(cx - 10 * s, cy - 20 * s), (cx - 25 * s, cy - 45 * s)], fill=C, width=9 * s)
        f = F('swiss_b', 34 * s); d.text((130 * s - d.textlength(nm, font=f) / 2, 262 * s), nm, font=f, fill=C)
        fin(im, 's05_app%d.png' % i)


def s06():
    # temptation meter (half dial) + needle
    s = X2; im = Image.new('RGBA', (520 * s, 330 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); C = A(INK)
    d.arc([20 * s, 30 * s, 500 * s, 510 * s], 180, 360, fill=C, width=12 * s)
    for k in range(11):
        a = math.radians(180 + k * 18); r0, r1 = 205, 232
        d.line([(260 * s + r0 * s * math.cos(a), 270 * s + r0 * s * math.sin(a)), (260 * s + r1 * s * math.cos(a), 270 * s + r1 * s * math.sin(a))], fill=C if k < 8 else A(ORANGE), width=8 * s)
    f = F('swiss_b', 30 * s); d.text((260 * s - d.textlength('GODAAN', font=f) / 2, 280 * s), 'GODAAN', font=f, fill=C)
    fin(im, 's06_meter.png')
    im = Image.new('RGBA', (520 * s, 330 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(260 * s, 270 * s), (260 * s, 80 * s)], fill=A(ORANGE), width=12 * s); d.ellipse([240 * s, 250 * s, 280 * s, 290 * s], fill=C)
    fin(im, 's06_needle.png')
    save(chip('*tanpa* ikon warna-warni', 38, bgc=PAPER), 's06_lbl.png')


def s06b():
    im = Image.new('RGBA', (460, 860), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = shadow(rrmask(460, 860, 60), 16, (0, 14), 0.35); im.alpha_composite(sh)
    d.rounded_rectangle([10, 10, 450, 850], 56, fill=A((28, 28, 32)))
    sc = Image.open(T + 'scr_icons.png').resize((400, 534)); m = rrmask(400, 534, 24)
    im.paste(sc, (30, 120), m); d.rounded_rectangle([190, 40, 270, 62], 11, fill=A((10, 10, 12)))
    d.rounded_rectangle([170, 790, 290, 800], 5, fill=A((90, 90, 96)))
    im.save(T + 's06_hpbiasa.png')
    save(chip('HP biasa', 36, bgc=PAPER), 's06_biasa_lbl.png')


def s07():
    save(big('3.000', 210), 's07_3000.png'); save(chip('mAh', 44, fg=GREY, border=None), 's07_mah.png')
    save(big('2-3 *hari*', 170), 's07_hari.png')


def s08():
    save(big('165 g', 190), 's08_165.png'); save(big('3,5 mm', 150), 's08_35.png')
    for i, t in enumerate(('*01*  berat 165 gram', '*02*  jack audio 3,5 mm', '*03*  sidik jari di tombol power')):
        save(chip(t, 40, bgc=(246, 244, 238), r=14), 's08_li%d.png' % i)
    im = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([10, 10, 290, 290], outline=A(ORANGE), width=10); im.save(T + 's08_ring.png')


def s09():
    # quote card (book page) - text typed in steps in Fusion by a mask
    W_, H_ = 900, 760
    im = Image.new('RGBA', (W_ + 40, H_ + 50), (0, 0, 0, 0))
    m = rrmask(W_, H_, 24)
    sh = Image.new('L', (W_ + 40, H_ + 50), 0); sh.paste(m, (20, 34)); sh = sh.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.35))
    sha = Image.new('RGBA', sh.size, A((0, 0, 0))); sha.putalpha(sh); im.alpha_composite(sha)
    pa = arr2img(paper_arr(W_, H_, 31, base=(249, 247, 242), fiber=True)); pa.putalpha(m); im.alpha_composite(pa, (20, 20))
    d = ImageDraw.Draw(im)
    d.text((60, -10), '“', font=F('georgia_b', 300), fill=A(ORANGE))
    q = rich('Pakai HP ini bikin saya *beneran pengin jarang main HP.*', 'georgia', 62, color=INK, hi=INK, hi_font='georgia_bi', maxw=760, align='left', lh=1.25)
    im.alpha_composite(q, (70, 230))
    d.line([(76, 620), (300, 620)], fill=A(INK), width=3)
    d.text((76, 640), 'Reviewer 9to5Google', font=F('swiss_b', 40), fill=A(INK))
    d.text((76, 692), '(diterjemahkan bebas)', font=F('georgia_i', 30), fill=A(GREY))
    im.save(T + 's09_quote.png')
    # screen-time bars (3 bars, Fusion scales them down)
    for i, (lab, h) in enumerate((('sebelum', 1.0), ('minggu 1', 0.62), ('minggu 2', 0.35))):
        im = Image.new('RGBA', (180, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        hh = int(420 * h); d.rectangle([30, 440 - hh, 150, 440], fill=A(ORANGE if i == 2 else INK))
        f = F('swiss_b', 28); d.text((90 - d.textlength(lab, font=f) / 2, 455), lab, font=f, fill=A(INK))
        im.save(T + 's09_bar%d.png' % i)
    save(chip('waktu main HP / hari', 34, bgc=PAPER), 's09_bars_lbl.png')


def s10():
    save(stamp('KURANGNYA:', size=120), 's10_kurang.png')
    save(chip('sering *berbayang*', 40, bgc=PAPER), 's10_ghost_lbl.png')
    save(chip('tombol khusus: *bersihkan layar*', 38, bgc=PAPER), 's10_btn_lbl.png')
    im = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([10, 10, 230, 230], outline=A(ORANGE), width=10); im.save(T + 's10_ring.png')


def s11():
    save(big('3 jam', 170), 's11_3jam.png'); save(big('-78%', 230, col=ORANGE), 's11_78.png')
    save(chip('tes Tom’s Guide', 36, bgc=PAPER), 's11_src.png')


def s12():
    s = X2; im = Image.new('RGBA', (600 * s, 380 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); C = A(INK)
    d.arc([30 * s, 40 * s, 570 * s, 580 * s], 180, 360, fill=C, width=14 * s)
    for k in range(21):
        a = math.radians(180 + k * 9); r0 = 228 if k % 5 else 210
        d.line([(300 * s + r0 * s * math.cos(a), 310 * s + r0 * s * math.sin(a)), (300 * s + 252 * s * math.cos(a), 310 * s + 252 * s * math.sin(a))], fill=C, width=6 * s)
    f = F('swiss_b', 30 * s); d.text((300 * s - d.textlength('SKOR PERFORMA', font=f) / 2, 330 * s), 'SKOR PERFORMA', font=f, fill=C)
    fin(im, 's12_gauge.png')
    im = Image.new('RGBA', (600 * s, 380 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(300 * s, 310 * s), (300 * s, 100 * s)], fill=A(ORANGE), width=12 * s); d.ellipse([280 * s, 290 * s, 320 * s, 330 * s], fill=C)
    fin(im, 's12_needle.png')
    save(stamp('MEMALUKAN', size=104, rot=6), 's12_malu.png')
    # photo frames (polaroid-like paper border)
    for nm, src in (('s12_foto_biru.png', 'foto_biru.png'), ('s12_foto_asli.png', 'foto_asli.png')):
        p = Image.open(T + src).convert('RGBA'); w, h = p.size
        im = Image.new('RGBA', (w + 80, h + 160), (0, 0, 0, 0)); pa = arr2img(paper_arr(w + 60, h + 140, 41, base=(250, 249, 245), fiber=False))
        sh = shadow(rrmask(w + 60, h + 140, 6), 14, (0, 12), 0.35); im.alpha_composite(sh.resize((w + 60, h + 140)), (10, 10)); im.alpha_composite(pa, (10, 10)); im.alpha_composite(p, (40, 40))
        d = ImageDraw.Draw(im); d.text((44, h + 70), '16MP  kamera belakang' if 'biru' in nm else 'warna asli', font=F('georgia_i', 34), fill=A(INK))
        im.save(T + nm)
    im = Image.new('RGBA', (460, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, col in enumerate(((120, 140, 230), (90, 120, 220), (150, 170, 240), (60, 90, 200))): d.rectangle([i * 115, 0, i * 115 + 105, 105], fill=A(col))
    im.save(T + 's12_swatch.png'); save(chip('cenderung *kebiruan*', 38, bgc=PAPER), 's12_biru_lbl.png')


def s13():
    # long receipt (printed upwards out of a slot in Fusion)
    W_, H_ = 620, 1180
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    pa = arr2img(paper_arr(W_, H_, 51, base=(250, 249, 244), fiber=False))
    zig = Image.new('L', (W_, H_), 255); dz = ImageDraw.Draw(zig)
    for x in range(0, W_, 30): dz.polygon([(x, H_), (x + 15, H_ - 18), (x + 30, H_)], fill=0)
    pa.putalpha(zig); im.alpha_composite(pa); d = ImageDraw.Draw(im); M = F('courier_b', 40); m = F('courier', 34)
    def ctr(y, t, f): d.text((W_ / 2 - d.textlength(t, font=f) / 2, y), t, font=f, fill=A(INK))
    ctr(50, 'STRUK BELANJA', F('courier_b', 46)); ctr(110, '--------------------------', m)
    d.text((40, 170), '1x HP layar e-ink', font=m, fill=A(INK)); d.text((40, 215), '   + keyboard QWERTY', font=m, fill=A(INK))
    d.text((40, 300), 'Harga', font=M, fill=A(INK)); t = '$499'; d.text((W_ - 40 - d.textlength(t, font=F('courier_b', 64)), 285), t, font=F('courier_b', 64), fill=A(INK))
    ctr(380, '--------------------------', m)
    d.text((40, 440), 'Kurs  ±Rp16.300/$', font=m, fill=A(GREY))
    ctr(520, '==========================', m)
    d.text((40, 590), 'SETARA', font=M, fill=A(INK))
    t = '±Rp8,1 jt'; d.text((W_ - 40 - d.textlength(t, font=F('courier_b', 64)), 575), t, font=F('courier_b', 64), fill=A(ORANGE))
    ctr(680, '==========================', m)
    for k in range(30):
        x = 80 + k * 15; d.rectangle([x, 760, x + (4 if k % 3 else 9), 880], fill=A(INK))
    ctr(910, 'terima kasih', F('georgia_i', 36))
    im.save(T + 's13_struk.png')
    im = Image.new('RGBA', (760, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 40, 759, 169], 30, fill=A((48, 48, 52))); d.rounded_rectangle([60, 70, 700, 100], 12, fill=A((10, 10, 10)))
    d.rounded_rectangle([0, 0, 759, 60], 26, fill=A((70, 70, 74)))
    im.save(T + 's13_printer.png')
    save(big('$499', 230), 's13_499.png'); save(big('±Rp8,1 *juta*', 120), 's13_rp.png')


def s13b():
    for nm, big_, small_ in (('s13_tag_a.png', '$499', 'harga resmi'), ('s13_tag_b.png', '±Rp8,1 jt', 'kurs ±Rp16.300')):
        W_, H_ = 520, 300; im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        m = Image.new('L', (W_, H_), 0); dm = ImageDraw.Draw(m)
        dm.polygon([(0, 150), (90, 10), (W_ - 10, 10), (W_ - 10, H_ - 10), (90, H_ - 10)], fill=255)
        dm.ellipse([60, 132, 96, 168], fill=0)
        pa = arr2img(paper_arr(W_, H_, 81 if nm.endswith('_a.png') else 82, base=(250, 248, 242), fiber=True)); pa.putalpha(m); im.alpha_composite(pa)
        d.line([(0, 150), (90, 10), (W_ - 10, 10), (W_ - 10, H_ - 10), (90, H_ - 10), (0, 150)], fill=A(INK), width=5)
        col = INK if nm.endswith('_a.png') else ORANGE
        f = F('swiss_b', 104 if nm.endswith('_a.png') else 60); tw = d.textlength(big_, font=f)
        d.text((305 - tw / 2, 70 if nm.endswith('_a.png') else 96), big_, font=f, fill=A(col))
        f2 = F('georgia_i', 34); d.text((300 - d.textlength(small_, font=f2) / 2, 210), small_, font=f2, fill=A(GREY))
        im.save(T + nm)


def s14():
    nm = Image.new('RGBA', (980, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(nm)
    for dx, dy in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
        x, y = 490 + dx * 34, 70 + dy * 34; d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=A(INK))
    t = rich('Minimal Phone', 'swiss_b', 150, color=INK, maxw=3000, tracking=-3); nm.alpha_composite(t, (490 - t.size[0] // 2, 150))
    nm.save(T + 's14_nama.png')
    # parcel label
    im = Image.new('RGBA', (560, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pa = arr2img(paper_arr(560, 360, 61, base=(250, 249, 245), fiber=False)); pa.putalpha(rrmask(560, 360, 12)); im.alpha_composite(pa)
    d.rounded_rectangle([0, 0, 559, 359], 12, outline=A(INK), width=4)
    d.text((30, 26), 'DIKIRIM MULAI', font=F('swiss_b', 38), fill=A(GREY))
    d.text((30, 80), 'Januari 2025', font=F('swiss_b', 84), fill=A(INK))
    for k in range(26):
        x = 34 + k * 19; d.rectangle([x, 230, x + (5 if k % 2 else 10), 320], fill=A(INK))
    im.save(T + 's14_label.png')


def s15():
    save(stamp('LUCUNYA...', col=INK, size=96, rot=-5), 's15_lucu.png')
    save(chip('Versi 2', 46, bgc=(246, 244, 238), dot=ORANGE), 's15_v2.png')
    t = rich('AMOLED', 'swiss_k', 190, color=(255, 255, 255), maxw=3000, tracking=-2)
    g = arr2img(lin(t.size[0], t.size[1], [(0, (255, 140, 40)), (0.5, (235, 40, 150)), (1, (70, 90, 255))], ang=0))
    g.putalpha(t.getchannel('A')); save(glow(pad(g, 40), 26, 0.8), 's15_amoled.png')
    # torn paper edge mask (white = paper kept), torn diagonally
    w, h = 1080, 1920; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); rng = random.Random(7)
    pts = [(0, 0), (w, 0)]; y = 0
    edge = [(w, 760)]
    for k in range(40):
        x = w - k * w / 39.0; edge.append((x, 760 + 300 * (k / 39.0) + rng.uniform(-26, 26)))
    pts += edge + [(0, 0)]
    d.polygon(pts, fill=255); m.save(T + 's15_tear_top.png')
    m2 = ImageChops.invert(m); m2.save(T + 's15_tear_bot.png')
    pap = Image.open(T + 'paper.png').convert('RGBA')
    for nm, mk in (('s15_paper_top.png', m), ('s15_paper_bot.png', m2)):
        q = pap.copy(); q.putalpha(mk); q.save(T + nm)
    a = radial_arr(1080, 1920, [(0, (255, 150, 60)), (0.3, (240, 50, 130)), (0.65, (90, 40, 210)), (1, (12, 10, 40))], cx=0.3, cy=0.42, rx=1.0)
    b = radial_arr(1080, 1920, [(0, (0, 230, 210, 210)), (1, (0, 0, 0, 0))], cx=0.85, cy=0.8, rx=0.7)
    im = arr2img(a); im.alpha_composite(arr2img(b)); im.save(T + 's15_bg.png')


def s16():
    for nm, txt in (('s16_a.png', 'SOLUSI|KECANDUAN'), ('s16_b.png', 'GIMMICK|MAHAL')):
        W_, H_ = 480, 420; im = Image.new('RGBA', (W_ + 30, H_ + 40), (0, 0, 0, 0))
        m = rrmask(W_, H_, 26); sh = Image.new('L', im.size, 0); sh.paste(m, (15, 30)); sh = sh.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.35))
        sa = Image.new('RGBA', im.size, A((0, 0, 0))); sa.putalpha(sh); im.alpha_composite(sa)
        pa = arr2img(paper_arr(W_, H_, 71 if nm.endswith('_a.png') else 72, base=(250, 248, 243), fiber=True)); pa.putalpha(m); im.alpha_composite(pa, (15, 15))
        d = ImageDraw.Draw(im); d.rounded_rectangle([15, 15, W_ + 14, H_ + 14], 26, outline=A(INK), width=5)
        d.rounded_rectangle([50, 50, 130, 130], 12, outline=A(INK), width=7)
        t = rich(txt, 'swiss_b', 58, color=INK, maxw=2000, align='left', lh=1.0); im.alpha_composite(t, (46, 175))
        im.save(T + nm)
    s = X2; im = Image.new('RGBA', (140 * s, 600 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(70 * s, 590 * s), (40 * s, 500 * s), (100 * s, 500 * s)], fill=A((230, 200, 150))); d.polygon([(70 * s, 590 * s), (60 * s, 560 * s), (80 * s, 560 * s)], fill=A(INK))
    d.rectangle([40 * s, 120 * s, 100 * s, 500 * s], fill=A(ORANGE)); d.rectangle([40 * s, 60 * s, 100 * s, 120 * s], fill=A((200, 200, 200))); d.rounded_rectangle([40 * s, 10 * s, 100 * s, 70 * s], 14 * s, fill=A((240, 120, 140)))
    fin(im, 's16_pensil.png')
    save(chip('tulis di *komentar*', 40, bgc=PAPER, dot=ORANGE), 's16_komen.png')
    save(big('?', 300, col=ORANGE), 's16_q.png')


# ======================================================================================= captions
CAPS = {
    1: ['Layar HP ini cuma *HITAM PUTIH*', 'nonton video gerakannya *PATAH-PATAH*'],
    2: ['Layar *4,3 inci*', 'jenis *KERTAS ELEKTRONIK*', 'kayak *alat baca buku digital*'],
    3: ['*Keyboard fisik*', 'ngetik kayak *HP keyboard zaman dulu*'],
    4: ['*Nggak* ngeluarin *cahaya biru*', '*nyaman* dibaca lama', 'tetap *jelas* di bawah matahari'],
    5: ['Tetap pakai *Android 14* & *Play Store*', 'aplikasi favorit *tetap bisa dipasang*'],
    6: ['Tampilan awal cuma *tulisan polos*', '*tanpa ikon* yang bikin pengin buka aplikasi'],
    7: ['Baterai cuma *3.000 mAh*', 'tapi tahan *2-3 hari*'],
    8: ['Berat cuma *165 gram*', 'ada *jack audio 3,5 mm*', '*sidik jari* di tombol power'],
    9: ['Kata reviewer *9to5Google*', 'bikin *pengin jarang main HP*'],
    10: ['tampilannya sering *berbayang*', 'harus pencet *tombol khusus*'],
    11: ['Nonton YouTube *3 jam*', 'baterai terkuras *78%*'],
    12: ['Skor performa *"memalukan"*', 'foto *16MP* cenderung *kebiruan*'],
    13: ['Harganya *499 dolar*', 'setara *±Rp8,1 juta*'],
    14: ['Namanya *Minimal Phone*', 'mulai dikirim *Januari 2025*'],
    15: ['versi keduanya malah ganti ke *layar AMOLED*'],
    16: ['Menurut kalian?', 'solusi kecanduan gawai atau *gimmick mahal?*'],
}


def caps():
    for n, lst in CAPS.items():
        for k, t in enumerate(lst, 1):
            im = rich(t, 'swiss_b', 74, color=INK, hi=ORANGE, maxw=880, align='left', lh=1.1)
            # paper-coloured plate behind the text keeps it readable over the phone / drawings
            w, h = im.size; pl = Image.new('RGBA', (w + 56, h + 36), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
            d.rectangle([0, 0, w + 55, h + 35], fill=A((242, 240, 233), 236)); d.rectangle([0, 0, 9, h + 35], fill=A(ORANGE))
            pl.alpha_composite(im, (34, 18)); pl.save(T + 'a%02d_cap%d.png' % (n, k))
            a = pl.getchannel('A'); inv = ImageOps.invert(pl.convert('L')).convert('RGBA'); inv.putalpha(a)
            inv.save(T + 'a%02d_cap%d_inv.png' % (n, k))


def extra():
    save(chip('16MP', 46, bgc=(246, 244, 238), dot=ORANGE), 's12_16mp.png')
    Image.new('RGBA', (SW, SH), A((26, 26, 26))).save(T + 'scr_black.png')
    pat = Image.new('RGBA', (252, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(pat)
    for y in range(0, 512, 8):
        for x in range(0, 252, 8):
            if (x // 8 + y // 8) % 2 == 0: d.rectangle([x, y, x + 5, y + 5], fill=A(INK))
    pat.save(T + 'bat_fill2.png')
    # x-ray versions for the dark phone back: paper-white outline, orange dither fill
    b = Image.open(T + 'ic_bat.png'); a = b.getchannel('A'); w_ = Image.new('RGBA', b.size, A(EP)); w_.putalpha(a); w_.save(T + 'ic_bat_w.png')
    a = pat.getchannel('A'); o_ = Image.new('RGBA', pat.size, A(ORANGE)); o_.putalpha(a); o_.save(T + 'bat_fill2_o.png')
    for k in range(10):
        im = Image.open(T + 'pack_%02d.png' % k).convert('RGB')
        ImageOps.fit(im, (SW, SH), Image.NEAREST).save(T + 'scr_pack_%02d.png' % k)


SECTIONS = {'extra': extra, 'base': base, 'headers': headers, 'screens': screens, 'icons': icons, 's01': s01, 's02': s02, 's03': s03, 's04': s04,
            's05': s05, 's06': s06, 's06b': s06b, 's07': s07, 's08': s08, 's09': s09, 's10': s10, 's11': s11, 's12': s12, 's13': s13, 's13b': s13b,
            's14': s14, 's15': s15, 's16': s16, 'caps': caps}

if __name__ == '__main__':
    todo = sys.argv[1:] or list(SECTIONS)
    for k in todo:
        SECTIONS[k](); print('ok', k)
