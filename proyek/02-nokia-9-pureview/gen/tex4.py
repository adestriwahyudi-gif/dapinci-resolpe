# tex4.py - textures for scenes 4-14
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance, ImageChops
import numpy as np
O = '/mnt/project-files/nokia9/tes/tex/'
U = '/mnt/user-data/uploads/Video Kerja/Nokia 9 Pure View/aset/'
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def font(s): return ImageFont.truetype(FB, s)
def chip(text, name, fg=(20, 24, 40), bg=(255, 255, 255), fs=54, pad=(34, 18), outline=None, radius=None):
    f = font(fs); b = f.getbbox(text); tw, th = b[2] - b[0], b[3] - b[1]
    W, H = tw + 2 * pad[0], th + 2 * pad[1]; M = 24
    im = Image.new('RGBA', (W + 2 * M, H + 2 * M), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((M + 4, M + 8, M + W + 4, M + H + 8), radius or H // 2, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((M, M, M + W, M + H), radius or H // 2, fill=bg, outline=outline, width=6 if outline else 0)
    d.text((M + W / 2, M + H / 2), text, font=f, fill=fg, anchor='mm'); im.save(O + name); return im.size
def card(im, name, size=(600, 800), border=24):
    w, h = size; im = ImageOps.fit(im.convert('RGB'), (w - 2 * border, h - 2 * border), Image.LANCZOS)
    c = Image.new('RGB', size, (250, 250, 248)); c.paste(im, (border, border)); c.save(O + name)
def ringpng(name, col, S=256, w=22):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((w, w, S - w, S - w), outline=col + (255,), width=w)
    g = im.filter(ImageFilter.GaussianBlur(10)); Image.alpha_composite(g, im).save(O + name)
# ---- s4
card(ImageOps.grayscale(Image.open(U + 'foto_contoh/nokia9_press_hmd_03.jpg')).point(lambda v: v), 'deer_card.png')
ringpng('ring_red.png', (235, 40, 50)); ringpng('ring_white.png', (245, 245, 245))
chip('3 SENSOR MONOKROM ASLI', 'chip_mono.png')
# ---- s5 portrait: crop around the man, two focus variants
P = Image.open(U + 'foto_contoh/foto_potret_fishmonger_cc0.jpg').convert('RGB')
W0, H0 = P.size; cw = int(H0 * 0.75); cx = int(0.36 * W0); P = P.crop((cx - cw // 2, 0, cx + cw // 2, H0)).resize((552, 752), Image.LANCZOS)
P.save('/tmp/claude-0/-home-user/bc4551ae-3634-5e64-8014-74d4a6919243/scratchpad/fish_crop.jpg')
m = Image.new('L', P.size, 0); ImageDraw.Draw(m).ellipse((150, 120, 400, 420), fill=255); m = m.filter(ImageFilter.GaussianBlur(40))
bl = P.filter(ImageFilter.GaussianBlur(9))
card(Image.composite(bl, P, m), 'fish_bg.png', border=24)      # face blurry, background sharp
card(Image.composite(P, bl, m), 'fish_face.png', border=24)    # face sharp, background blurry
im = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im); Y = (255, 196, 0, 255)
d.ellipse((50, 50, 170, 170), outline=Y, width=10)
for a in [(110, 10, 110, 70), (110, 150, 110, 210), (10, 110, 70, 110), (150, 110, 210, 110)]: d.line(a, fill=Y, width=10)
Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(6)), im).save(O + 'crosshair.png')
im = Image.new('RGBA', (640, 40), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((10, 12, 630, 28), 8, fill=(255, 255, 255, 120)); im.save(O + 'slider_track.png')
im = Image.new('RGBA', (80, 80), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((8, 8, 72, 72), fill=(255, 196, 0, 255), outline=(255, 255, 255, 255), width=5); im.save(O + 'slider_knob.png')
chip('GOKIL!', 'chip_gokil.png', fg=(20, 20, 30), bg=(255, 196, 0), fs=64)
chip('ATUR FOKUS SETELAH JEPRET', 'chip_fokus.png', fs=50)
# ---- s6
S6 = Image.open(U + 'foto_contoh/foto_cipratan_air_cc0.jpg').convert('RGB'); S6 = ImageOps.fit(S6, (1600, 1100), Image.LANCZOS)
ImageEnhance.Brightness(S6).enhance(0.75).save(O + 'splash.png')
chip('6" QHD+ OLED', 'chip_oled.png', fs=58)
chip('IP67', 'chip_ip67.png', fg=(255, 255, 255), bg=(30, 140, 255), fs=64)
chip('WIRELESS CHARGING', 'chip_wc.png', fg=(20, 20, 30), bg=(255, 196, 0), fs=54)
im = Image.new('RGBA', (400, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for k, r in enumerate([60, 120, 180]): d.arc((200 - r, 240 - r, 200 + r, 240 + r), 210, 330, fill=(255, 196, 0, 255 - 50 * k), width=16)
Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(5)), im).save(O + 'arcs.png')
# ---- s7
w = np.asarray(Image.open(O + 'wall.png').convert('RGB')).astype(float); lum = w.mean(2, keepdims=True)
Image.fromarray(np.clip(lum * np.array([1.9, 0.35, 0.4]) + w * 0.15, 0, 255).astype(np.uint8)).save(O + 'wall_red.png')
D = ImageOps.fit(Image.open(U + 'foto_contoh/foto_anjing_lari.jpg').convert('RGB'), (752, 552), Image.LANCZOS)
acc = np.zeros((552, 752, 3))
for k in range(9): acc += np.asarray(ImageChops.offset(D, -14 * k, 0)).astype(float)
gh = Image.fromarray((acc / 9).astype(np.uint8)).filter(ImageFilter.BoxBlur(2))
card(gh, 'dog_ghost.png', size=(800, 600))
im = Image.new('RGBA', (520, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((30, 30, 490, 490), outline=(255, 255, 255, 40), width=34)
d.arc((30, 30, 490, 490), -90, 200, fill=(240, 50, 60, 255), width=34); Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(8)), im).save(O + 'ring_count.png')
chip('FOTO ULANG', 'stamp_ulang.png', fg=(240, 40, 50), bg=(20, 10, 14), fs=88, outline=(240, 40, 50), radius=16)
# ---- s8
im = Image.new('RGBA', (170, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.line((25, 25, 145, 145), fill=(240, 40, 50, 255), width=30); d.line((145, 25, 25, 145), fill=(240, 40, 50, 255), width=30)
Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(6)), im).save(O + 'x_red.png')
chip('ZOOM OPTIK', 'chip_zoom.png', fs=62); chip('LENSA ULTRAWIDE', 'chip_uw.png', fs=62)
# ---- s9
Q = Image.open(U + 'foto_contoh/foto_malam_quebec_cc0.jpg').convert('RGB')
card(Q, 'night_a.png', size=(800, 560)); card(ImageEnhance.Color(ImageEnhance.Brightness(Q).enhance(1.04)).enhance(0.95), 'night_b.png', size=(800, 560))
chip('HP MISTERIUS · 5 KAMERA', 'chip_misterius.png', fs=46); chip('HP 1 KAMERA', 'chip_1kam.png', fs=46)
im = Image.new('RGBA', (160, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 20, 150, 48), 8, fill=(255, 196, 0, 255)); d.rounded_rectangle((10, 72, 150, 100), 8, fill=(255, 196, 0, 255)); im.save(O + 'equals.png')
# ---- s10
im = Image.new('RGBA', (460, 920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 450, 910), 60, fill=(28, 34, 52, 255), outline=(120, 135, 170, 255), width=8)
d.rounded_rectangle((32, 40, 428, 880), 44, fill=(8, 10, 18, 255)); im.save(O + 'phone_front.png')
fp = Image.open(U + 'ikon/ikon_lucide_fingerprint.png').convert('RGBA'); a = fp.getchannel('A')
red = Image.new('RGBA', fp.size, (240, 50, 60, 0)); red.putalpha(a); g = red.filter(ImageFilter.GaussianBlur(14))
Image.alpha_composite(g, red).resize((300, 300), Image.LANCZOS).save(O + 'fingerprint_red.png')
chip('COBA LAGI', 'chip_coba.png', fg=(255, 255, 255), bg=(235, 45, 55), fs=50)
im = Image.new('RGBA', (700, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, 680, 680), 40, fill=(52, 56, 66, 255), outline=(110, 116, 130, 255), width=10)
d.rounded_rectangle((70, 70, 630, 630), 24, outline=(80, 86, 100, 255), width=4)
d.text((350, 300), 'SNAPDRAGON', font=font(78), fill=(240, 240, 245), anchor='mm'); d.text((350, 420), '845', font=font(130), fill=(255, 196, 0), anchor='mm')
im.save(O + 'chip_top.png')
chip('CHIP 2018, SAAT ITU SUDAH ADA 855', 'chip_855.png', fs=40)
# ---- s11
im = Image.new('RGBA', (640, 280), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((6, 6, 634, 274), 18, fill=(52, 170, 95, 255), outline=(200, 255, 210, 255), width=6)
d.rounded_rectangle((40, 40, 600, 240), 12, outline=(160, 235, 180, 255), width=4); d.ellipse((250, 70, 390, 210), outline=(200, 255, 210, 255), width=6)
d.text((320, 140), 'Rp', font=font(70), fill=(235, 255, 240), anchor='mm'); im.save(O + 'banknote.png')
# ---- s12
R = Image.open(U + 'produk/nokia9_press_hmd_02.png'); R = R.crop(R.getchannel('A').getbbox()); R.resize((900, int(900 * R.height / R.width)), Image.LANCZOS).save(O + 'hero_real.png')
H1 = Image.open(U + 'produk/nokia9_press_hmd_01.png'); H1 = H1.crop(H1.getchannel('A').getbbox()); H1.thumbnail((1200, 1200)); H1.save(O + 'hero_duo.png')
N = Image.open(U + 'logo/logo_nokia_wordmark.png'); N = N.crop(N.getchannel('A').getbbox()); wN = Image.new('RGBA', N.size, (255, 255, 255, 0)); wN.putalpha(N.getchannel('A')); wN.thumbnail((760, 300)); wN.save(O + 'nokia_white.png')
Hm = Image.open(U + 'logo/logo_hmd_global.png'); Hm = Hm.crop(Hm.getchannel('A').getbbox()); Hm.thumbnail((520, 300)); Hm.save(O + 'hmd_logo.png')
Z = Image.open(U + 'logo/logo_zeiss.png'); Z = Z.crop(Z.getchannel('A').getbbox()); Z.thumbnail((300, 300)); Z.save(O + 'zeiss_logo.png')
card(Image.open(U + 'referensi/wm_light_L16_dllu.jpg').convert('RGB'), 'light_card.png', size=(420, 300), border=14)
chip('HP PERTAMA 5 KAMERA BELAKANG', 'chip_pertama.png', fg=(20, 20, 30), bg=(255, 196, 0), fs=46)
# ---- s13
for nm, col in [('bar_bg.png', (40, 48, 72)), ('bar_green.png', (90, 230, 130)), ('bar_orange.png', (255, 170, 40))]:
    im = Image.new('RGBA', (800, 70), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, 799, 69), 34, fill=col + (255,)); im.save(O + nm)
# ---- s14
chip('CHIP BARU', 'chip_baru.png', fg=(255, 255, 255), bg=(20, 22, 34), fs=50, outline=(255, 196, 0), radius=20)
chip('MAU!', 'btn_mau.png', fg=(15, 60, 30), bg=(110, 235, 140), fs=70, pad=(56, 22))
chip('NGGAK', 'btn_nggak.png', fg=(255, 255, 255), bg=(240, 70, 80), fs=70, pad=(56, 22))
im = Image.new('RGBA', (620, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((10, 10, 610, 160), 40, fill=(255, 255, 255, 255)); d.polygon([(70, 150), (130, 150), (60, 220)], fill=(255, 255, 255, 255))
d.text((310, 85), 'Tulis di komentar', font=font(52), fill=(20, 24, 40), anchor='mm'); im.save(O + 'bubble.png')
print('ok')
