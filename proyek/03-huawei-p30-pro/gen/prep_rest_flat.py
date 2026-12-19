# prep_rest.py - textures for adegan 4-16 (one run makes everything; all graphics are drawn here, photos are CC0/PD)
import math, shutil, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from gfx import *

A = R + 'aset/'
WHITE = (255, 255, 255); DARK = (20, 22, 30); GREEN = (40, 190, 90); GREY = (150, 155, 165)


def save(im, name):
    im.save(T + name); return im


def shadowed(im, blur=14, off=(6, 14), alpha=150, pad=40):
    W_, H_ = im.size
    out = Image.new('RGBA', (W_ + 2 * pad, H_ + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: v * alpha // 255)
    sh.paste((0, 0, 0, 255), (pad + off[0], pad + off[1]), a)
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(blur)))
    out.alpha_composite(im, (pad, pad))
    return out


def chip(text, name, size=64, fg=DARK, bg=WHITE, icon=None, padx=55, h=None):
    f = font(size); d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    tw = int(d0.textlength(text, font=f)); h = h or int(size * 2.0)
    iw = int(h * 0.75) if icon else 0
    w = tw + 2 * padx + iw
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg + (255,))
    if icon: icon(d, padx * 0.6, h, fg)
    d.text((padx + iw + tw / 2, h / 2 + 3), text, font=f, fill=fg + (255,), anchor='mm')
    return save(shadowed(im), name)


def check_icon(d, x, h, col):
    s = h * 0.5; y = h / 2
    d.line([(x + s * 0.15, y), (x + s * 0.45, y + s * 0.3), (x + s * 1.0, y - s * 0.35)], fill=(40, 170, 80, 255), width=int(h * 0.11), joint='curve')


def bigtext(text, name, size=200, col=WHITE, stroke=0, stroke_col=(0, 0, 0), glow=None):
    f = font(size); d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    b = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = b[2] - b[0] + 80, b[3] - b[1] + 80
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((40 - b[0], 40 - b[1]), text, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=stroke_col + (255,))
    if glow:
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(g).text((40 - b[0], 40 - b[1]), text, font=f, fill=glow + (255,), stroke_width=stroke + 8, stroke_fill=glow + (255,))
        im = Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)), im)
    return save(shadowed(im, pad=30), name)


def hue_wall(src, name, target_hue, val=1.0, sat=1.0):
    w = cv2.imread(src, cv2.IMREAD_UNCHANGED); bgr = w[..., :3]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    dh = target_hue - float(np.median(hsv[..., 0][hsv[..., 1] > 60]))       # move the violet wall to the wanted hue
    hsv[..., 0] = (hsv[..., 0] + dh) % 180; hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * val, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    cv2.imwrite(T + name, out if w.shape[2] == 3 else np.dstack([out, w[..., 3]]))


# ---------- stage moods ----------
hue_wall(T + 'wall_hw.png', 'wall_red.png', 178, val=0.9, sat=1.1)     # violet -> deep red (tense, from "Tapi")
hue_wall(T + 'wall_hw.png', 'wall_bright.png', 104, val=1.6, sat=0.95)  # brighter cyan-blue (reveal + CTA)

# ---------- phones ----------
crys = Image.open(T + 'phone_back_crystal.png').convert('RGBA')
anon = Image.open(T + 'phone_back_anon.png').convert('RGBA')
g = np.array(anon).astype(np.float32); Y = (0.3 * g[..., 0] + 0.59 * g[..., 1] + 0.11 * g[..., 2]) * 1.25
g[..., 0] = Y * 0.95; g[..., 1] = Y * 0.97; g[..., 2] = Y * 1.02
save(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGBA'), 'phone_back_grey.png')      # generic "other phone"
save(crys.resize((188, 400), Image.LANCZOS), 'thumb_crystal.png')
save(Image.open(T + 'phone_back_grey.png').resize((188, 400), Image.LANCZOS), 'thumb_grey.png')
# revealed phone: crystal colour + real markings (vertical HUAWEI wordmark bottom-left, LEICA under the camera)
rv = crys.copy(); d = ImageDraw.Draw(rv)
wm = Image.open(A + 'logo/huawei_wordmark_2019_pd.png').convert('RGBA')
wa = np.array(wm); wa[..., :3] = (45, 55, 90); wa[..., 3] = (wa[..., 3] * 0.85).astype(np.uint8)
wm = Image.fromarray(wa, 'RGBA').resize((400, 69), Image.LANCZOS).rotate(90, expand=True)   # reads bottom -> top
rv.alpha_composite(wm, (115, 1500))
lt = Image.new('RGBA', (260, 50), (0, 0, 0, 0)); ImageDraw.Draw(lt).text((130, 25), 'LEICA', font=font(34), fill=(45, 55, 90, 215), anchor='mm')
rv.alpha_composite(lt.rotate(90, expand=True), (318, 340))                                 # vertical, right of the camera module
save(rv, 'phone_back_reveal.png')

# ---------- generic graphics ----------
def bar(name, col, w=150, h=700):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 24, fill=col + (255,))
    hl = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(hl).rounded_rectangle([10, 10, w * 0.35, h - 10], 14, fill=(255, 255, 255, 60))
    return save(Image.alpha_composite(im, hl), name)


bar('bar_y.png', YEL); bar('bar_g.png', GREY)
radial('glow_warm.png', 256, (255, 210, 120), alpha=1.0, power=1.3)
radial('particle.png', 64, (255, 240, 190), alpha=1.0, power=1.6)
ring('ring_w.png', 512, width=0.05, color=(170, 230, 255))

# ---------- adegan 4: zoom 5x vs 2x ----------
br = Image.open(A + 'foto_contoh/malam_jembatan_plaatansaari_estormiz_cc0.jpg').convert('RGB')
cx, cy, S0 = 1700, 1150, 2160
save(br.crop((cx - S0 // 2, cy - S0 // 2, cx + S0 // 2, cy + S0 // 2)), 'a04_photo.png')
fr = Image.new('RGBA', (600, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
d.rounded_rectangle([0, 0, 599, 599], 36, outline=(255, 255, 255, 255), width=30)
save(shadowed(fr), 'a04_frame.png')
chip('ZOOM OPTIK', 'a04_chip_optik.png', 60, icon=check_icon)
bigtext('5x', 'a04_5x.png', 170, YEL, 6, (0, 0, 0)); bigtext('2x', 'a04_2x.png', 170, (210, 215, 225), 6, (0, 0, 0))
chip('HP misterius', 'a04_lbl_hero.png', 44); chip('HP mahal lain 2019', 'a04_lbl_other.png', 44)
caption([('zoom', 0), ('5 kali', 1)], 'a04_cap1.png'); caption([('tanpa pecah', 1)], 'a04_cap2.png')
caption([('waktu HP mahal lain', 0)], 'a04_cap3.png'); caption([('rata-rata cuma', 0), ('2 kali', 1)], 'a04_cap4.png')

# ---------- adegan 5: 40 MP + RYYB sensor ----------
def grid(name, pattern):
    cols = {'R': (220, 60, 60), 'G': (60, 190, 90), 'B': (60, 100, 230), 'Y': (240, 205, 50)}
    n, c_ = 6, 92; S = n * c_ + 40
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S - 1, S - 1], 30, fill=(28, 30, 40, 255), outline=(230, 180, 60, 255), width=8)
    for i in range(n):
        for j in range(n):
            k = pattern[(j % 2) * 2 + (i % 2)]
            x0, y0 = 20 + i * c_, 20 + j * c_
            d.rounded_rectangle([x0 + 5, y0 + 5, x0 + c_ - 5, y0 + c_ - 5], 12, fill=cols[k] + (255,))
            d.text((x0 + c_ / 2, y0 + c_ / 2 + 2), k, font=font(40), fill=(255, 255, 255, 230), anchor='mm')
    return save(shadowed(im), name)


grid('a05_rggb.png', 'RGGB'); grid('a05_ryyb.png', 'RYYB')
chip('RGGB  (umum)', 'a05_lbl_rggb.png', 50, fg=WHITE, bg=(70, 75, 90)); chip('RYYB  (beda sendiri)', 'a05_lbl_ryyb.png', 50, fg=DARK, bg=YEL)
chip('cahaya masuk', 'a05_lbl_light.png', 44)
caption([('kamera utamanya', 0)], 'a05_cap1.png'); caption([('40 MP', 1)], 'a05_cap2.png')
caption([('sensornya', 0), ('beda sendiri', 1)], 'a05_cap3.png'); caption([('nangkep cahaya', 0), ('lebih banyak', 1)], 'a05_cap4.png')

# ---------- adegan 6: dark -> bright real night photo ----------
ph = Image.open(A + 'foto_contoh/malam_repolantie_oulu_estormiz_cc0.jpg').convert('RGB').resize((900, 1200), Image.LANCZOS)
def framed(im, name):
    w, h = im.size; out = Image.new('RGBA', (w + 40, h + 40), (255, 255, 255, 255)); out.paste(im, (20, 20)); return save(out, name)
framed(ph, 'a06_bright.png')
a = np.array(ph).astype(np.float32) / 255
dk = np.clip((a ** 2.2) * 0.28, 0, 1); dk[..., 2] = np.clip(dk[..., 2] * 1.15, 0, 1)          # how a normal phone would see it (illustration)
framed(Image.fromarray((dk * 255).astype(np.uint8)), 'a06_dark.png')
sw = np.zeros((1240, 90, 4), np.float32); x = np.arange(90) - 44.5
sw[..., 0] = 255; sw[..., 1] = 245; sw[..., 2] = 210; sw[..., 3] = (np.exp(-(x / 6) ** 2) + 0.4 * np.exp(-(x / 22) ** 2)).clip(0, 1)[None, :] * 255
save(Image.fromarray(sw.astype(np.uint8), 'RGBA'), 'a06_sweep.png')
cr = Image.new('RGBA', (900, 70), (0, 0, 0, 0)); ImageDraw.Draw(cr).text((450, 35), 'Foto asli dari HP ini · Estormiz (CC0)', font=font(30), fill=(255, 255, 255, 230), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 200))
save(cr, 'a06_credit.png')
caption([('hasilnya?', 1)], 'a06_cap1.png'); caption([('foto di tempat', 0), ('gelap', 1)], 'a06_cap2.png')
caption([('bisa kelihatan', 0), ('terang', 1)], 'a06_cap3.png'); caption([('kayak', 0), ('sore hari', 1)], 'a06_cap4.png')

# ---------- adegan 7: battery ----------
bo = Image.new('RGBA', (820, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(bo)
d.rounded_rectangle([10, 10, 760, 390], 60, outline=(255, 255, 255, 255), width=22)
d.rounded_rectangle([766, 140, 812, 260], 18, fill=(255, 255, 255, 255))
save(shadowed(bo), 'a07_batt.png')
fl = np.zeros((300, 680, 4), np.float32); t_ = np.linspace(0, 1, 680)[None, :]
fl[..., 0] = 120 + 120 * t_; fl[..., 1] = 225 - 10 * t_; fl[..., 2] = 80; fl[..., 3] = 255
fi = Image.fromarray(fl.astype(np.uint8), 'RGBA'); m = Image.new('L', (680, 300), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 679, 299], 36, fill=255); fi.putalpha(m)
save(fi, 'a07_fill.png')
bolt = Image.new('RGBA', (300, 420), (0, 0, 0, 0)); ImageDraw.Draw(bolt).polygon([(190, 0), (40, 240), (140, 240), (100, 420), (270, 160), (165, 160)], fill=YEL + (255,))
save(shadowed(bolt), 'a07_bolt.png')
ck = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(ck)
d.ellipse([10, 10, 290, 290], outline=(255, 255, 255, 255), width=18)
for k in range(12): a_ = k * math.pi / 6; d.line([(150 + 105 * math.cos(a_), 150 + 105 * math.sin(a_)), (150 + 122 * math.cos(a_), 150 + 122 * math.sin(a_))], fill=(255, 255, 255, 255), width=8)
d.line([(150, 150), (215, 185)], fill=(255, 255, 255, 255), width=16); d.ellipse([136, 136, 164, 164], fill=YEL + (255,))
save(shadowed(ck), 'a07_clock.png')
hd = Image.new('RGBA', (380, 380), (0, 0, 0, 0)); ImageDraw.Draw(hd).line([(190, 190), (190, 100)], fill=YEL + (255,), width=14)   # minute hand, spins in Fusion (same canvas as clock)
save(hd, 'a07_hand.png')
caption([('baterainya', 0), ('4.200 mAh', 1)], 'a07_cap1.png'); caption([('cas', 0), ('40 watt', 1)], 'a07_cap2.png')
caption([('30 menit', 1)], 'a07_cap3.png'); caption([('langsung terisi', 0), ('70 persen', 1)], 'a07_cap4.png')

# ---------- adegan 8: reverse wireless charging ----------
chip('REVERSE WIRELESS CHARGING', 'a08_chip.png', 46)
caption([('bahkan bisa', 0), ('ngecas HP lain', 1)], 'a08_cap1.png'); caption([('cuma dengan', 0), ('ditempel', 1), ('di punggungnya', 0)], 'a08_cap2.png', size=76)

# ---------- adegan 9: TAPI, Full HD+ 60 Hz vs 120 Hz ----------
bigtext('TAPI...', 'a09_tapi.png', 230, WHITE, 8, (120, 0, 0), glow=(220, 30, 30))
chip('FULL HD+', 'a09_chip_fhd.png', 64, fg=WHITE, bg=(200, 35, 40)); chip('60 Hz', 'a09_chip_60.png', 64, fg=WHITE, bg=(200, 35, 40))
sf = Image.new('RGBA', (440, 880), (0, 0, 0, 0)); d = ImageDraw.Draw(sf)
d.rounded_rectangle([0, 0, 439, 879], 60, fill=(15, 15, 20, 255)); d.rounded_rectangle([18, 18, 421, 861], 44, fill=(0, 0, 0, 0))
save(shadowed(sf), 'a09_screen.png')
li = Image.new('RGBA', (404, 2600), (245, 246, 250, 255)); d = ImageDraw.Draw(li)
for k in range(26):
    y = k * 100; cc = [(255, 120, 90), (90, 160, 255), (120, 210, 120), (250, 190, 70)][k % 4]
    d.ellipse([24, y + 22, 80, y + 78], fill=cc + (255,)); d.rounded_rectangle([100, y + 28, 360, y + 46], 8, fill=(60, 64, 80, 255))
    d.rounded_rectangle([100, y + 58, 290, y + 72], 7, fill=(170, 175, 190, 255)); d.line([(20, y + 99), (384, y + 99)], fill=(220, 222, 230, 255), width=2)
save(li, 'a09_list.png')
chip('60 Hz · HP ini', 'a09_lbl_60.png', 44, fg=WHITE, bg=(200, 35, 40)); chip('120 Hz · HP sekarang', 'a09_lbl_120.png', 44, fg=DARK, bg=YEL)
caption([('layarnya masih', 0)], 'a09_cap1.png'); caption([('Full HD dan', 0), ('60 Hz', 1)], 'a09_cap2.png')
caption([('belum yang', 0), ('mulus', 1), ('kayak HP sekarang', 0)], 'a09_cap3.png')

# ---------- adegan 10: no headphone jack, NM card ----------
jk = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(jk)
d.rounded_rectangle([150, 20, 210, 120], 10, fill=(200, 205, 215, 255)); d.rectangle([164, 120, 196, 300], fill=(225, 228, 235, 255))
for yy in (170, 220, 260): d.rectangle([164, yy, 196, yy + 8], fill=(60, 60, 70, 255))
d.ellipse([162, 290, 198, 330], fill=(225, 228, 235, 255)); d.ellipse([60, 10, 300, 350], outline=(255, 255, 255, 255), width=14)
save(shadowed(jk), 'a10_jack.png')
xx = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(xx)
d.line([(60, 60), (300, 300)], fill=(230, 40, 45, 255), width=36); d.line([(300, 60), (60, 300)], fill=(230, 40, 45, 255), width=36)
save(shadowed(xx), 'a10_cross.png')
def card(name, w, h, label, cut, col):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (w - cut, 0), (w, cut), (w, h), (0, h)], fill=col + (255,))
    for k in range(6 if w > 300 else 4): d.rounded_rectangle([20 + k * (w - 40) / (6 if w > 300 else 4), 18, 20 + k * (w - 40) / (6 if w > 300 else 4) + (w - 80) / (8 if w > 300 else 6), 90], 6, fill=(230, 190, 80, 255))
    d.text((w / 2, h * 0.62), label, font=font(int(h * 0.16)), fill=(255, 255, 255, 255), anchor='mm')
    return save(shadowed(im), name)
card('a10_microsd.png', 440, 600, 'microSD', 90, (50, 55, 70)); card('a10_nm.png', 352, 480, 'NM', 70, (40, 60, 120))   # real sizes 15x11 vs 12.3x8.8 mm
chip('microSD biasa', 'a10_lbl_sd.png', 42); chip('NM Card', 'a10_lbl_nm.png', 42)
chip('KARTU KHUSUS', 'a10_chip.png', 60, fg=WHITE, bg=(200, 35, 40))
caption([('lubang headset', 0), ('nggak ada', 1)], 'a10_cap1.png'); caption([('dan memori tambahannya', 0)], 'a10_cap2.png')
caption([('pakai', 0), ('kartu khusus', 1)], 'a10_cap3.png')

# ---------- adegan 11: update ladder stops at 10 ----------
for v in range(9, 15):
    st = Image.new('RGBA', (300, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    col = YEL if v <= 10 else (110, 120, 140)
    d.rounded_rectangle([0, 0, 299, 149], 24, fill=col + (255,)); d.text((150, 78), str(v), font=font(96), fill=DARK + (255,), anchor='mm')
    save(shadowed(st), 'a11_step%d.png' % v)
sp = Image.new('RGBA', (560, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
d.rounded_rectangle([8, 8, 552, 222], 26, outline=(230, 40, 45, 255), width=14); d.text((280, 118), 'MENTOK', font=font(110), fill=(230, 40, 45, 255), anchor='mm')
save(sp.rotate(-12, expand=True, resample=Image.BICUBIC), 'a11_stamp.png')
chip('ANDROID', 'a11_lbl.png', 50, fg=WHITE, bg=(60, 160, 90))
caption([('update sistemnya juga', 0)], 'a11_cap1.png'); caption([('cuma sampai', 0), ('Android 10', 1)], 'a11_cap2.png')
caption([('ketinggalan jauh', 1), ('sekarang', 0)], 'a11_cap3.png')

# ---------- adegan 12: price ----------
def tag(name, col, txtcol):
    im = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 150), (110, 0), (899, 0), (899, 299), (110, 299)], fill=col + (255,)); d.ellipse([70, 125, 120, 175], fill=(0, 0, 0, 0))
    return save(shadowed(im), name)
tag('a12_tag.png', WHITE, DARK); tag('a12_tag2.png', YEL, DARK)
sl = Image.new('RGBA', (900, 120), (0, 0, 0, 0)); ImageDraw.Draw(sl).line([(20, 100), (880, 20)], fill=(230, 40, 45, 255), width=26)
save(sl, 'a12_slash.png')
bigtext('Rp3 jutaan', 'a12_3jt.png', 120, DARK)
chip('HARGA RILIS 2019', 'a12_chip_2019.png', 48); chip('BEKAS', 'a12_chip_bekas.png', 56, fg=WHITE, bg=(200, 35, 40))
caption([('dulu harganya', 0)], 'a12_cap1.png'); caption([('Rp12.999.000', 1)], 'a12_cap2.png')
caption([('sekarang bekasnya', 0)], 'a12_cap3.png'); caption([('sekitar', 0), ('Rp3 jutaan', 1)], 'a12_cap4.png')

# ---------- adegan 13: reveal ----------
bigtext('P30 PRO', 'a13_p30pro.png', 300, (235, 245, 255), 0, glow=(120, 190, 255))
wmw = Image.open(A + 'logo/huawei_wordmark_2019_pd.png').convert('RGBA'); a = np.array(wmw); a[..., :3] = 255
save(Image.fromarray(a, 'RGBA').resize((700, 120), Image.LANCZOS), 'a13_huawei.png')
caption([('kenalin,', 0)], 'a13_cap1.png'); caption([('Huawei', 0), ('P30 Pro', 1)], 'a13_cap2.png')

# ---------- adegan 14: Indonesia April 2019, Leica ----------
def flag_icon(d, x, h, col):
    s = h * 0.5; y0 = h / 2 - s * 0.35
    d.rectangle([x, y0, x + s * 1.1, y0 + s * 0.35], fill=(220, 30, 40, 255)); d.rectangle([x, y0 + s * 0.35, x + s * 1.1, y0 + s * 0.7], fill=(255, 255, 255, 255), outline=(120, 120, 120, 255), width=3)
chip('MASUK INDONESIA', 'a14_chip_indo.png', 60, icon=flag_icon)
calb = Image.open(T + 'a02_cal2019.png').convert('RGBA'); d = ImageDraw.Draw(calb)
red = tuple(int(v) for v in np.array(calb)[220, 60][:3])  # scene 2's calendar: swap the header word TAHUN -> APRIL
d.rectangle([150, 95, 650, 215], fill=red + (255,))
d.text((400, 150), 'APRIL', font=font(96), fill=(255, 255, 255, 255), anchor='mm')
save(calb, 'a14_cal_april.png')
co = Image.new('RGBA', (900, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(co); d.rounded_rectangle([0, 0, 899, 419], 50, fill=(255, 255, 255, 255))
wm2 = Image.open(A + 'logo/huawei_wordmark_2019_pd.png').convert('RGBA'); a = np.array(wm2); a[..., :3] = (205, 20, 40); co.alpha_composite(Image.fromarray(a, 'RGBA').resize((360, 62), Image.LANCZOS), (50, 180))
d.text((470, 210), '×', font=font(80), fill=(60, 60, 70, 255), anchor='mm')
lc = Image.open(A + 'logo/leica_logo_pd.png').convert('RGBA').resize((300, 300), Image.LANCZOS); co.alpha_composite(lc, (560, 60))
save(shadowed(co), 'a14_collab.png')
caption([('masuk', 0), ('Indonesia', 1)], 'a14_cap1.png'); caption([('April 2019', 1)], 'a14_cap2.png')
caption([('kameranya hasil kerja bareng', 0), ('Leica', 1)], 'a14_cap3.png')

# ---------- adegan 15: king -> trade ban ----------
cw = Image.new('RGBA', (520, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(cw)
d.polygon([(20, 340), (40, 90), (150, 220), (260, 30), (370, 220), (480, 90), (500, 340)], fill=(250, 200, 50, 255), outline=(200, 140, 20, 255))
d.rectangle([20, 300, 500, 360], fill=(235, 175, 35, 255))
for x0 in (40, 260, 480): d.ellipse([x0 - 26, (90 if x0 != 260 else 30) - 26, x0 + 26, (90 if x0 != 260 else 30) + 26], fill=(255, 235, 140, 255))
for x0 in (130, 260, 390): d.ellipse([x0 - 20, 310, x0 + 20, 350], fill=(220, 40, 60, 255))
save(shadowed(cw), 'a15_crown.png')
chip('RAJA FOTO MALAM', 'a15_chip1.png', 56, fg=DARK, bg=YEL); chip('RAJA ZOOM', 'a15_chip2.png', 56, fg=DARK, bg=YEL)
stp = Image.new('RGBA', (1000, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(stp)
d.rounded_rectangle([8, 8, 992, 322], 30, outline=(230, 40, 45, 255), width=16)
d.text((500, 115), 'LARANGAN DAGANG', font=font(80), fill=(230, 40, 45, 255), anchor='mm'); d.text((500, 225), 'AMERIKA', font=font(80), fill=(230, 40, 45, 255), anchor='mm')
save(stp.rotate(-10, expand=True, resample=Image.BICUBIC), 'a15_stamp.png')
caption([('sempat jadi', 0), ('raja foto malam', 1)], 'a15_cap1.png'); caption([('dan', 0), ('zoom', 1)], 'a15_cap2.png')
caption([('sebelum nasib Huawei berubah', 0)], 'a15_cap3.png'); caption([('karena', 0), ('larangan dagang', 1), ('Amerika', 0)], 'a15_cap4.png')

# ---------- adegan 16: CTA ----------
chip('Rp3 jutaan', 'a16_chip_price.png', 64, fg=DARK, bg=YEL)
chip('BERANI', 'a16_btn_yes.png', 70, fg=WHITE, bg=GREEN, padx=80); chip('NGGAK', 'a16_btn_no.png', 70, fg=WHITE, bg=(220, 45, 50), padx=80)
bb = Image.new('RGBA', (760, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(bb)
d.rounded_rectangle([0, 0, 759, 210], 50, fill=(255, 255, 255, 255)); d.polygon([(120, 200), (110, 258), (190, 205)], fill=(255, 255, 255, 255))
d.ellipse([40, 55, 140, 155], fill=(220, 45, 50, 255)); d.text((90, 105), '1', font=font(56), fill=(255, 255, 255, 255), anchor='mm')
d.text((450, 105), 'Tulis di komentar!', font=font(56), fill=DARK + (255,), anchor='mm')
save(shadowed(bb), 'a16_bubble.png')
caption([('kalau nemu unit', 0), ('mulus', 1)], 'a16_cap1.png'); caption([('di harga segitu,', 0)], 'a16_cap2.png')
caption([('kalian', 0), ('berani ambil', 1)], 'a16_cap3.png'); caption([('buat', 0), ('ponsel kedua?', 1)], 'a16_cap4.png')
caption([('tulis di komentar!', 1)], 'a16_cap5.png')
# meters (horizontal level bars, filled by sliding inside a clip canvas)
for nm_, col in (('meter_bg.png', (35, 38, 50)), ('meter_y.png', YEL), ('meter_g.png', (150, 155, 165))):
    im = Image.new('RGBA', (440, 60), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, 439, 59], 30, fill=col + (255,)); save(im, nm_)
chip('40 WATT', 'a07_chip_40w.png', 56, fg=DARK, bg=YEL)
print('done')
