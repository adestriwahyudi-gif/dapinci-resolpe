# prep_revisi_pixel.py - textures added for adez's revision (2026-12-06): front screens for the slow turns (lock screen,
# AI assistant screen) and the colour-name chips of the scene 13 lineup. Own drawings (no brand logos on screens).
#   python prep_revisi_pixel.py   -> 04_Edit/tex
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from tx import *
import prep_pixel as pp
import prep_aset_pixel as pa

SW, SH = pp.SW, pp.SH
WARNA = {'canyon': ('Canyon', (240, 152, 124)), 'olive': ('Olive', (150, 166, 118)), 'fog': ('Fog', (204, 214, 226)),
         'obsidian': ('Obsidian', (38, 38, 42))}


def lock_screen(wp=None, fn='scr_kunci.png'):
    """Pixel-style lock screen: big two-line clock, date + weather, lock icon, fingerprint, shortcuts (own design)"""
    im = wp or pp.wallpaper(); d = ImageDraw.Draw(im)
    pp.status(d)
    cx = SW / 2
    d.rounded_rectangle([cx - 20, 150, cx + 20, 184], 6, fill=(255, 255, 255, 230))            # lock body
    d.arc([cx - 14, 128, cx + 14, 162], 180, 360, fill=(255, 255, 255, 230), width=6)           # shackle
    f = F('poppins_m', 330)
    d.text((cx, 480), '10', font=f, fill=(255, 244, 238), anchor='mm')
    d.text((cx, 790), '39', font=f, fill=(255, 226, 214), anchor='mm')
    d.text((cx, 1010), 'Sab, 6 Des  ·  28°C', font=F('poppins_m', 44), fill=(255, 255, 255), anchor='mm')
    # one notification pill
    card = pa.glass_card(700, 130, 65, tint=(40, 22, 26), alpha=150)
    im.alpha_composite(card, (int(cx - 380), 1130))
    d = ImageDraw.Draw(im)
    d.ellipse([cx - 320, 1182, cx - 250, 1252], fill=(255, 95, 162))
    d.text((cx - 220, 1200), 'Pacar', font=F('poppins_sb', 38), fill=(255, 255, 255), anchor='lm')
    d.text((cx - 220, 1244), 'Udah sampai rumah?', font=F('poppins_r', 30), fill=(235, 225, 228), anchor='lm')
    # fingerprint icon
    fy = SH - 330
    for r in (22, 40, 58):
        d.arc([cx - r, fy - r, cx + r, fy + r], 200, 520 - 20, fill=(255, 255, 255, 210), width=6)
    # shortcuts
    for x, kind in ((120, 'cam'), (SW - 120, 'torch')):
        d.ellipse([x - 62, SH - 222, x + 62, SH - 98], fill=(0, 0, 0, 90))
        if kind == 'cam':
            d.rounded_rectangle([x - 30, SH - 182, x + 30, SH - 138], 8, outline=(255, 255, 255), width=5)
            d.ellipse([x - 12, SH - 172, x + 12, SH - 148], outline=(255, 255, 255), width=5)
        else:
            d.polygon([(x - 16, SH - 186), (x + 16, SH - 186), (x + 8, SH - 166), (x - 8, SH - 166)], fill=(255, 255, 255))
            d.rectangle([x - 8, SH - 166, x + 8, SH - 136], fill=(255, 255, 255))
    save(pp.rounded(im), fn)


def assistant_screen(fn='scr_asisten.png'):
    """AI assistant screen (generic sparkle icon, not a brand logo): greeting, suggestion chips, prompt bar"""
    a = lin(SW, SH, [(0, (14, 16, 34)), (0.55, (26, 20, 52)), (1, (40, 22, 48))], ang=100); im = arr2img(a)
    for (x, y, r, col, al) in ((200, 1500, 520, (90, 120, 255), 90), (760, 1750, 480, (255, 110, 170), 80)):
        b = Image.new('L', (SW, SH), 0); ImageDraw.Draw(b).ellipse([x - r, y - r, x + r, y + r], fill=al)
        k = fill((SW, SH), col); k.putalpha(b.filter(ImageFilter.GaussianBlur(140))); im = Image.alpha_composite(im, k)
    d = ImageDraw.Draw(im); pp.status(d)
    st = pa.icon_star4(250); im.alpha_composite(st, (int(SW / 2 - 125), 360))
    d = ImageDraw.Draw(im)
    d.text((SW / 2, 720), 'Halo, ada yang', font=F('poppins_sb', 70), fill=(255, 255, 255), anchor='mm')
    d.text((SW / 2, 812), 'bisa dibantu?', font=F('poppins_sb', 70), fill=(200, 190, 255), anchor='mm')
    y = 980
    for t in ('Ringkas pesan masuk', 'Terjemahkan menu ini', 'Atur alarm jam 5 pagi'):
        f = F('poppins_m', 38); w = int(text_size(t, f)) + 90
        c = pa.glass_card(w, 100, 50, tint=(46, 40, 80), alpha=170); im.alpha_composite(c, (int(SW / 2 - w / 2 - 30), y - 30))
        ImageDraw.Draw(im).text((SW / 2, y + 50), t, font=f, fill=(236, 232, 255), anchor='mm'); y += 150
    bar = pa.glass_card(SW - 120, 140, 70, tint=(36, 32, 60), alpha=200); im.alpha_composite(bar, (30, SH - 290))
    d = ImageDraw.Draw(im)
    d.text((120, SH - 190), 'Tanya apa saja', font=F('poppins_r', 40), fill=(180, 176, 210), anchor='lm')
    mx = SW - 130
    d.rounded_rectangle([mx - 14, SH - 226, mx + 14, SH - 176], 14, fill=(220, 214, 255))
    d.arc([mx - 26, SH - 210, mx + 26, SH - 164], 0, 180, fill=(220, 214, 255), width=5)
    save(pp.rounded(im), fn)


def colour_chip(key, fn=None):
    name, col = WARNA[key]
    f = F('poppins_sb', 40); tw = int(text_size(name, f)); h = 86; w = tw + 130
    im = pa.glass_card(w, h, h // 2, tint=(24, 22, 26), alpha=200)
    d = ImageDraw.Draw(im); cx, cy = 30 + 52, 30 + h / 2
    d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=col + (255,), outline=(255, 255, 255, 170), width=3)
    d.ellipse([cx - 13, cy - 15, cx - 3, cy - 5], fill=(255, 255, 255, 110))
    d.text((30 + 92, cy + 1), name, font=f, fill=(255, 255, 255), anchor='lm')
    save(im, fn or 'chip_warna_%s.png' % key)


if __name__ == '__main__':
    lock_screen()
    assistant_screen()
    for k in WARNA: colour_chip(k)
    pa.big_number('5', 'angka_5_redup.png', 1100, cols=((178, 122, 108), (104, 58, 50)))   # muted: sits behind the phone over the bokeh plate
    print('ok')
