# prep_x.py - every 2D texture for the Xiaomi 17T Pro short (photos are CC0 / PD, all graphics drawn here).
# Run: python prep_x.py            (everything)   or   python prep_x.py walls s01 s05 ...   (selected sections)
# Canvas notes for the scene comps are in the comments ("-> WxH").
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
from gfx import T, font, caption, ring, radial, YEL, RED
import gfx2 as G
import gfx3 as X
from gfx2 import SS, WHITE, DARK, GREEN, REDC, INK, lt, dk, vgrad, rrmask, masked, paint, scaleL, inner, edge, body, finish, press_text

A = 'D:/Video Kerja/Xiaomi 17T Pro/03_Aset/'
SP = 'C:/Users/NAMA/AppData/Local/Temp/scratchpad/'
VIO = (124, 78, 210); CYAN = (60, 200, 230); ORANGE = (255, 120, 20); NAVY = (40, 70, 160)
PAPER_W = [(0, (255, 255, 255)), (0.5, (247, 245, 240)), (1, (226, 222, 212))]
PAPER_Y = [(0, (255, 232, 110)), (0.5, (255, 204, 40)), (1, (238, 172, 12))]

CAPS = {  # scene -> list of caption parts [(text, keyword)]
    1: [[('Chipnya', 0), ('SAMA', 1)], [('kayak HP seharga', 0)], [('hampir', 0), ('Rp15 JUTA', 1)]],
    2: [[('tapi', 0), ('HP INI', 1)], [('Rp3 juta', 0), ('LEBIH MURAH', 1)]],
    3: [[('Ada HP yang', 0), ('CHIPNYA', 1)], [('DIMENSITY 9500', 1)]],
    4: [[('SAMA', 1), ('kayak HP lain', 0)], [('harganya hampir', 0), ('Rp15 JUTA', 1)]],
    5: [[('Baterainya', 0), ('7.000 mAh', 1)], [('jenis', 0), ('SILIKON-KARBON', 1)]],
    6: [[('tapi tebal HP-nya', 0)], [('cuma', 0), ('8,25 mm', 1)]],
    7: [[('Dipakai normal bisa tahan', 0)], [('sampai', 0), ('2 HARI', 1)], [('baru perlu', 0), ('DICAS', 1), ('lagi', 0)]],
    8: [[('Cas', 0), ('100 WATT', 1)], [('15 menit dapat', 0), ('35%', 1)], [('45 menit langsung', 0), ('PENUH', 1)]],
    9: [[('Kamera zoom-nya', 0), ('50 MP', 1)], [('pakai lensa', 0), ('PERISKOP', 1)]],
    10: [[('zoom', 0), ('5 KALI', 1)], [('tanpa', 0), ('PECAH', 1)]],
    11: [[('Zoom', 0), ('10 KALI', 1)], [('hasilnya masih', 0), ('BAGUS', 1)], [('bisa ditarik sampai', 0), ('120 KALI', 1)], [('pakai', 0), ('AI', 1)]],
    12: [[('Kamera utamanya', 0), ('50 MP', 1)], [('dengan', 0), ('SENSOR BESAR', 1)], [('bisa rekam video sampai', 0), ('8K', 1)]],
    14: [[('kamera', 0), ('SUDUT LEBAR', 1)], [('cuma', 0), ('12 MP', 1)], [('PALING LEMAH', 1)], [('dibanding dua kamera lainnya', 0)]],
    15: [[('Colokannya masih', 0), ('USB 2.0', 1)], [('mindahin video besar', 0)], [('ke laptop', 0), ('LEBIH LAMA', 1)]],
    16: [[('Speakernya cuma enak di', 0), ('VOLUME SEDANG', 1)], [('bobotnya lumayan', 0), ('BERAT', 1)], [('219 GRAM', 1)]],
    17: [[('Harganya', 0)], [('Rp11.999.000', 1)], [('untuk', 0), ('256 GB', 1)]],
    18: [[('dan', 0), ('Rp12.999.000', 1)], [('untuk', 0), ('512 GB', 1)]],
    19: [[('Kenalin,', 0)]],
    20: [[('versi', 0), ('PALING TINGGI', 1)], [('dari seri', 0), ('17T', 1)]],
    21: [[('Diluncurkan di', 0), ('JAKARTA', 1)], [('2 JUNI 2026', 1)]],
    22: [[('lensanya dikerjakan bareng', 0), ('LEICA', 1)], [('merek kamera', 0), ('LEGENDARIS', 1)], [('dari', 0), ('JERMAN', 1)]],
    23: [[('Pantes banyak yang', 0), ('BURU-BURU', 1)], [('pengin', 0), ('BELI', 1)], [('soalnya...', 1)]],
}


def save(im, name): im.save(T + name); return im


def hue_wall(name, target_hue, val=1.0, sat=1.0):
    w = cv2.imread(T + 'wall_hw.png'); hsv = cv2.cvtColor(w, cv2.COLOR_BGR2HSV).astype(np.float32)
    dh = target_hue - float(np.median(hsv[..., 0][hsv[..., 1] > 60]))
    hsv[..., 0] = (hsv[..., 0] + dh) % 180; hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * val, 0, 255)
    cv2.imwrite(T + name, cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR))


def lin_mask(w, h, pts, width):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).line(pts, fill=255, width=int(width), joint='curve'); return m


def logo_white():
    """rasterised 'Xiaomi 17T Pro / CO-ENGINEERED WITH Leica' logo (PD SVG via headless Chrome) -> black ink turned white"""
    im = Image.open(SP + 'logo_raw.png').convert('RGBA').crop((20, 20, 2420, 429))
    a = np.array(im).astype(np.float32); lum = a[..., :3].mean(-1)
    red = (a[..., 0] > 150) & (a[..., 1] < 90)
    dark = (lum < 110) & ~red
    a[dark, :3] = 255
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    save(out.resize((1200, 205), Image.LANCZOS), 'logo_x17tpro.png')                                # -> 1200x205
    wm = out.crop((0, 0, 1210, 200)); bb = wm.getchannel('A').getbbox(); wm = wm.crop(bb)
    save(wm, 'wordmark_xiaomi_w.png')
    wk = np.array(wm).astype(np.float32); wk[..., :3] = (24, 26, 34); save(Image.fromarray(wk.astype(np.uint8), 'RGBA'), 'wordmark_xiaomi_k.png')


# ------------------------------------------------------------------ sections
def walls():
    hue_wall('wall_ind.png', 128, val=0.85, sat=1.05)     # indigo mystery (scenes 2-12)
    hue_wall('wall_red.png', 178, val=0.9, sat=1.1)       # tense red (13-16)
    hue_wall('wall_navy.png', 112, val=0.62, sat=0.9)     # dark navy (17-18 price)
    hue_wall('wall_bright.png', 104, val=1.6, sat=0.95)   # bright cyan-blue (reveal + CTA)
    radial('glow_white.png', 512, (255, 255, 255), 1.0, 2.2)
    radial('glow_red.png', 512, (255, 60, 60), 1.0, 2.0)
    G.badge_disc(300, out='badge_red.png')
    X.rays(1024, (190, 150, 255), out='rays_violet.png')                                           # -> 1024
    X.rays(1024, (255, 214, 120), out='rays_gold.png')
    ring('ring_v.png', 512, color=(190, 140, 255))
    logo_white()


def captions():
    for n, lst in CAPS.items():
        for k, parts in enumerate(lst, 1):
            caption(parts, 'a%02d_cap%d.png' % (n, k))


def s01():
    X.soc_chip('', '', out='chip_blank.png', mystery=True)                                         # -> 560x560
    X.soc_chip('DIMENSITY', '9500', out='chip_d9500.png')
    X.priced_tag('± Rp15 JUTA', 'HP FLAGSHIP LAIN', 'Chip sama: Dimensity 9500', PAPER_W, DARK, out='tag_15jt.png', size=86)   # -> 980x380
    g = Image.open(T + 'phone_back_grey.png'); save(g.resize((300, 628), Image.LANCZOS), 'thumb_grey.png')
    a = Image.open(T + 'phone_back_anon.png'); save(a.resize((300, 628), Image.LANCZOS), 'thumb_anon.png')


def s02():
    X.pill('Rp3 JUTA', 96, WHITE, GREEN, icon='down', disc=dk(GREEN, 0.3), ink=WHITE, out='a02_hemat.png')
    X.pill('lebih murah', 54, DARK, WHITE, icon='tag', out='a02_murah.png')


def s03():
    X.pill('Fabrikasi 3 nm', 58, DARK, WHITE, icon='chip', out='a03_3nm.png')


def s04():
    G.grad_text('=', 300, YEL, stroke=6, stroke_col=(120, 80, 0), glow=(255, 190, 40), out='a04_eq.png')
    X.pill('HP INI', 50, WHITE, VIO, icon='phone', out='a04_lbl_ini.png')
    X.pill('HP LAIN', 50, DARK, WHITE, icon='phone', out='a04_lbl_lain.png')


def s05():
    """x-ray phone 1000x2093 (same outline as the phone texture) + glowing battery cell fill 820x1180"""
    from prep_phone_x import rr, CR, ISL, LENS
    w, h = 1000 * SS, 2093 * SS; u = SS
    line = Image.new('L', (w, h), 0); d = ImageDraw.Draw(line)
    d.rounded_rectangle([4 * u, 4 * u, w - 4 * u, h - 4 * u], 132 * u, outline=255, width=6 * u)
    d.rounded_rectangle([ISL[0] * u, ISL[1] * u, ISL[2] * u, ISL[3] * u], 150 * u, outline=255, width=4 * u)
    for (lx, ly) in LENS: d.ellipse([(lx - 112) * u, (ly - 112) * u, (lx + 112) * u, (ly + 112) * u], outline=255, width=3 * u)
    d.rounded_rectangle([60 * u, 690 * u, 940 * u, 740 * u], 10 * u, outline=255, width=3 * u)               # board edge
    for (x0, y0, x1, y1) in [(700, 120, 900, 300), (720, 360, 900, 470), (120, 700, 300, 730), (700, 520, 880, 650)]:
        d.rectangle([x0 * u, y0 * u, x1 * u, y1 * u], outline=255, width=3 * u)
    d.rounded_rectangle([90 * u, 780 * u, 910 * u, 1960 * u], 40 * u, outline=255, width=7 * u)            # battery
    for yv in range(980, 1960, 196): d.line([(110 * u, yv * u), (890 * u, yv * u)], fill=150, width=2 * u)
    d.rounded_rectangle([420 * u, 2010 * u, 580 * u, 2060 * u], 20 * u, outline=255, width=4 * u)           # USB-C
    for k in range(10): d.ellipse([(150 + k * 22) * u, 2020 * u, (162 + k * 22) * u, 2032 * u], outline=255, width=2 * u)
    fillm = rr(w, h, [6 * u, 6 * u, w - 6 * u, h - 6 * u], 130 * u)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    im = paint(im, (14, 36, 70), scaleL(fillm, 0.62))
    im = paint(im, (90, 200, 255), scaleL(line.filter(ImageFilter.GaussianBlur(9 * u)), 0.8))
    im = paint(im, (200, 240, 255), line)
    yy = np.linspace(0, 1, h)[:, None]; scan = Image.fromarray((np.repeat((np.sin(yy * 900) * 0.5 + 0.5) ** 8 * 40, w, 1)).astype(np.uint8))
    im = paint(im, (120, 220, 255), ImageChops.multiply(scan, fillm))
    save(im.resize((1000, 2093), Image.LANCZOS), 'a05_xray.png')                                   # -> 1000x2093
    cw, ch = 808 * SS, 1168 * SS
    cm = rrmask(cw, ch, 34 * SS)
    cell = masked(vgrad(cw, ch, [(0, (170, 255, 210)), (0.5, (60, 230, 170)), (1, (20, 170, 120))]), cm)
    for yv in range(0, ch, 196 * SS): cell = paint(cell, (10, 90, 60), scaleL(lin_mask(cw, ch, [(20 * SS, yv), (cw - 20 * SS, yv)], 3 * SS), 0.7))
    cell = paint(cell, WHITE, scaleL(rrmask(cw, ch, 20 * SS, [30 * SS, 20 * SS, 180 * SS, ch - 20 * SS]).filter(ImageFilter.GaussianBlur(14 * SS)), 0.25))
    save(cell.resize((808, 1168), Image.LANCZOS), 'a05_cell.png')                                  # -> 808x1168 (battery inner box)
    X.pill('Silikon-Karbon', 58, WHITE, (30, 150, 120), icon='star', out='a05_sic.png')


def s06():
    """vernier caliper: fixed part (beam + left jaw, jaw inner edge at x=150) and moving jaw (inner edge at x=40)"""
    u = SS; met = [(0, (250, 252, 255)), (0.5, (196, 202, 214)), (1, (126, 132, 146))]
    w, h = 900 * u, 330 * u
    fm = Image.new('L', (w, h), 0); d = ImageDraw.Draw(fm)
    d.rounded_rectangle([60 * u, 20 * u, 880 * u, 92 * u], 14 * u, fill=255)                      # beam
    d.polygon([(60 * u, 20 * u), (150 * u, 20 * u), (150 * u, 310 * u), (120 * u, 310 * u), (60 * u, 150 * u)], fill=255)   # fixed jaw
    im = body(fm, met, (200, 206, 218), gloss=0.35, rim=0.7)
    dd = ImageDraw.Draw(im)
    for k in range(70):
        x = (170 + k * 10) * u; dd.line([(x, 24 * u), (x, (44 if k % 5 else 58) * u)], fill=(40, 44, 56, 230), width=2 * u)
        if k % 10 == 0: dd.text((x, 74 * u), str(k // 10), font=font(18 * u), fill=(40, 44, 56, 230), anchor='mm')
    G.finish(im, pad=40, out='a06_cal_fixed.png')                                                   # -> 980x410, jaw inner edge x=190 (pad incl.)
    w2 = 260 * u; mm = Image.new('L', (w2, h), 0); d2 = ImageDraw.Draw(mm)
    d2.rounded_rectangle([10 * u, 6 * u, 250 * u, 108 * u], 18 * u, fill=255)
    d2.polygon([(40 * u, 100 * u), (130 * u, 100 * u), (70 * u, 310 * u), (40 * u, 310 * u)], fill=255)
    im2 = body(mm, [(0, lt(YEL, 0.3)), (0.5, YEL), (1, dk(YEL, 0.3))], YEL, gloss=0.4, rim=0.7)
    ImageDraw.Draw(im2).rounded_rectangle([150 * u, 30 * u, 230 * u, 84 * u], 10 * u, fill=(30, 34, 44, 255))
    G.finish(im2, pad=40, glow=YEL, glow_a=60, out='a06_cal_move.png')                              # -> 340x410, jaw inner edge x=80
    X.pill('8,25 mm', 76, DARK, YEL, icon='star', disc=DARK, ink=YEL, out='a06_mm.png')


def s07():
    G.calendar('HARI', '1', out='a07_cal1.png', hdr=(110, 70, 200))                                # -> 800x900
    G.calendar('HARI', '2', out='a07_cal2.png', hdr=(110, 70, 200))
    X.icon('sun', 190, YEL, WHITE, glow=YEL, out='a07_sun.png')
    X.icon('moon', 190, (60, 70, 150), (240, 240, 255), glow=(120, 130, 255), out='a07_moon.png')
    X.icon('bolt', 170, GREEN, WHITE, glow=GREEN, out='a07_plug.png')
    G.battery_shell(out='bat_shell.png')                                                            # -> 900x480 (well 718x348 at 66,66)
    G.battery_fill(out='bat_fill.png')                                                              # -> 680x300
    f = np.array(Image.open(T + 'bat_fill.png')).astype(np.float32); r, g_, b = f[..., 0].copy(), f[..., 1].copy(), f[..., 2].copy()
    f[..., 0] = g_ * 1.05; f[..., 1] = r * 0.35; f[..., 2] = b * 0.6; save(Image.fromarray(f.clip(0, 255).astype(np.uint8), 'RGBA'), 'bat_fill_red.png')


def s08():
    G.bolt_icon(out='bolt.png')                                                                     # -> 380x500
    G.clock_icon(out='clock.png', hand_out='clock_hand.png')                                        # -> 380x380 both
    X.pill('100 W', 84, DARK, YEL, icon='bolt', disc=DARK, ink=YEL, out='a08_100w.png')
    X.pill('PENUH', 72, WHITE, GREEN, icon='check', disc=WHITE, ink=GREEN, out='a08_penuh.png')


def s09():
    X.pill('50 MP', 76, DARK, YEL, icon='cam', disc=DARK, ink=YEL, out='pill_50mp.png')
    u = SS; w, h = 900 * u, 460 * u
    im, m = X.card(900, 460, base=(20, 24, 40))
    d = ImageDraw.Draw(im)
    ImageDraw.Draw(im).text((450 * u, 52 * u), 'LENSA PERISKOP', font=font(34 * u), fill=(220, 224, 240, 255), anchor='mm')
    pr = Image.new('L', (w, h), 0); ImageDraw.Draw(pr).polygon([(90 * u, 150 * u), (250 * u, 150 * u), (250 * u, 310 * u)], fill=255)   # prism
    im.alpha_composite(body(pr, [(0, (200, 230, 255)), (1, (90, 140, 210))], (150, 190, 240), gloss=0.5, rim=0.8))
    for k, x in enumerate((330, 420, 500)):                                                         # lens group (side view)
        lm = Image.new('L', (w, h), 0); ImageDraw.Draw(lm).ellipse([(x - 22) * u, 160 * u, (x + 22) * u, 300 * u], fill=255)
        im.alpha_composite(body(lm, [(0, (210, 240, 255)), (1, (100, 160, 220))], (160, 200, 240), gloss=0.5, rim=0.8))
    sm_ = rrmask(w, h, 8 * u, [700 * u, 150 * u, 740 * u, 310 * u])
    im.alpha_composite(body(sm_, [(0, (120, 110, 200)), (1, (40, 30, 90))], (80, 70, 150), gloss=0.4, rim=0.8))
    path = [(170 * u, 80 * u), (170 * u, 230 * u), (700 * u, 230 * u)]
    gl = lin_mask(w, h, path, 10 * u); im = paint(im, YEL, scaleL(gl.filter(ImageFilter.GaussianBlur(8 * u)), 0.7)); im = paint(im, (255, 240, 160), lin_mask(w, h, path, 4 * u))
    for x0 in (600,):
        ImageDraw.Draw(im).polygon([((x0 + 26) * u, 230 * u), (x0 * u, 216 * u), (x0 * u, 244 * u)], fill=(255, 240, 160, 255))
    ImageDraw.Draw(im).polygon([(170 * u, 140 * u), (156 * u, 114 * u), (184 * u, 114 * u)], fill=(255, 240, 160, 255))
    for x, t in ((170, 'prisma'), (415, 'lensa'), (720, 'sensor')):
        ImageDraw.Draw(im).text((x * u, 372 * u), t, font=font(30 * u), fill=(180, 186, 210, 255), anchor='mm')
    ImageDraw.Draw(im).text((450 * u, 420 * u), 'cahaya dibelokkan 90°, lensa bisa disusun memanjang', font=font(22 * u), fill=(140, 146, 170, 255), anchor='mm')
    G.finish(im, out='a09_peri.png')                                                                # -> 980x540


_SKY_CLEAN = None


def sky_clean():
    """skyline photo with the bank logo on the tower (src 3496-3572 x 3490-3530) painted out"""
    global _SKY_CLEAN
    if _SKY_CLEAN is None:
        im = cv2.imread(SKY); m = np.zeros(im.shape[:2], np.uint8)
        m[3488:3532, 3494:3574] = 255
        sub = im[3400:3620, 3420:3660]; ms = m[3400:3620, 3420:3660]
        im[3400:3620, 3420:3660] = cv2.inpaint(sub, ms, 9, cv2.INPAINT_TELEA)
        _SKY_CLEAN = im
    return _SKY_CLEAN


def _photo_crop(src, cx, cy, wsrc, out, size=(900, 1600), pixel=None, ai=False):
    im = sky_clean(); hs = wsrc * size[1] / size[0]
    x0, y0 = cx - wsrc / 2, cy - hs / 2
    M = np.float32([[size[0] / wsrc, 0, -x0 * size[0] / wsrc], [0, size[1] / hs, -y0 * size[1] / hs]])
    interp = cv2.INTER_AREA if wsrc > size[0] else cv2.INTER_LANCZOS4
    r = cv2.warpAffine(im, M, size, flags=interp, borderMode=cv2.BORDER_REPLICATE)
    if pixel:
        sm_ = cv2.resize(r, (size[0] // pixel, size[1] // pixel), interpolation=cv2.INTER_AREA)
        r = cv2.resize(sm_, size, interpolation=cv2.INTER_NEAREST)
    elif ai:
        r = cv2.edgePreservingFilter(r, flags=1, sigma_s=40, sigma_r=0.25); r = cv2.detailEnhance(r, sigma_s=8, sigma_r=0.12)
        bl = cv2.GaussianBlur(r, (0, 0), 3); r = cv2.addWeighted(r, 1.6, bl, -0.6, 0)
    elif wsrc < size[0]:
        bl = cv2.GaussianBlur(r, (0, 0), 2.0); r = cv2.addWeighted(r, 1.7, bl, -0.7, 0)
    cv2.imwrite(T + out, r)


SKY = A + 'foto/skyline_golden_chuttersnap_cc0.jpg'
TGT = (3530.0, 3390.0)          # tower crown in the skyline photo (zoom target); z1 keeps it at Fusion y 0.357
TGT120 = (3530.0, 3366.0)       # crown top + crane (the 120x frame)


def s10():
    """viewfinder photos 900x1600: z1 (target at x 0.5, y 0.354 Fusion), z5/z10/z120 centred on the target"""
    im = sky_clean(); x0, y0, wz = 2330, 645, 2400; hz = wz * 16 / 9
    r = cv2.resize(im[int(y0):int(y0 + hz), x0:x0 + wz], (900, 1600), interpolation=cv2.INTER_AREA); cv2.imwrite(T + 'a10_z1.png', r)
    print('target fusion y', 1 - (TGT[1] - y0) / hz)
    _photo_crop(SKY, TGT[0], TGT[1], wz / 5, 'a10_z5.png')
    _photo_crop(SKY, TGT[0], TGT[1], wz / 10, 'a11_z10.png')
    # 120x: a 'digital' jump to the crown top: blocky mosaic first, the AI pass then shows the clean version
    _photo_crop(SKY, TGT120[0], TGT120[1], 200, 'a11_z120_pix.png', pixel=40)
    _photo_crop(SKY, TGT120[0], TGT120[1], 200, 'a11_z120_ai.png', ai=True)
    print('crown on z10 (fusion xy)', 0.5, 0.5 + (TGT[1] - TGT120[1]) / (wz / 10 * 16 / 9))
    # viewfinder bezel 960x1680 (screen 900x1600 hole) + UI overlay 900x1600
    u = SS; w, h = 960 * u, 1680 * u
    m = rrmask(w, h, 70 * u); hole = rrmask(w, h, 46 * u, [30 * u, 40 * u, 930 * u, 1640 * u]); fm = ImageChops.subtract(m, hole)
    bz = body(fm, [(0, (60, 62, 74)), (0.5, (24, 26, 32)), (1, (10, 10, 14))], (30, 32, 40), gloss=0.15, rim=0.8)
    G.finish(bz, pad=40, out='a10_bezel.png')                                                       # -> 1040x1760, hole centre = canvas centre
    w, h = 900 * u, 1600 * u; ui = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ui)
    d.rectangle([0, 0, w, 110 * u], fill=(0, 0, 0, 120)); d.rectangle([0, 1330 * u, w, h], fill=(0, 0, 0, 150))
    for k, t in enumerate(['0.6', '1x', '5x', '10x']):
        x = (300 + k * 100) * u; d.ellipse([x - 38 * u, 1220 * u, x + 38 * u, 1296 * u], fill=(0, 0, 0, 130))
        d.text((x, 1258 * u), t, font=font(26 * u), fill=(255, 255, 255, 220), anchor='mm')
    d.ellipse([400 * u, 1395 * u, 500 * u, 1495 * u], outline=(255, 255, 255, 255), width=8 * u)
    d.ellipse([414 * u, 1409 * u, 486 * u, 1481 * u], fill=(255, 255, 255, 255))
    for k, t in enumerate(['VIDEO', 'FOTO', 'PRO']):
        d.text(((330 + k * 120) * u, 1360 * u), t, font=font(24 * u), fill=YEL + (255,) if t == 'FOTO' else (255, 255, 255, 190), anchor='mm')
    d.ellipse([60 * u, 40 * u, 92 * u, 72 * u], outline=(255, 255, 255, 220), width=4 * u)
    d.text((840 * u, 56 * u), 'HDR', font=font(24 * u), fill=(255, 255, 255, 220), anchor='mm')
    save(ui.resize((900, 1600), Image.LANCZOS), 'a10_ui.png')
    fb = Image.new('RGBA', (220 * u, 220 * u), (0, 0, 0, 0)); d = ImageDraw.Draw(fb); L = 50 * u; t_ = 7 * u; e = 216 * u
    for (ax, ay, sx, sy) in ((4 * u, 4 * u, 1, 1), (e, 4 * u, -1, 1), (4 * u, e, 1, -1), (e, e, -1, -1)):
        d.line([(ax, ay), (ax + sx * L, ay)], fill=(255, 255, 255, 255), width=t_); d.line([(ax, ay), (ax, ay + sy * L)], fill=(255, 255, 255, 255), width=t_)
    save(fb.resize((220, 220), Image.LANCZOS), 'focus_w.png')
    a = np.array(Image.open(T + 'focus_w.png')).astype(np.float32); a[..., :3] = YEL; save(Image.fromarray(a.astype(np.uint8), 'RGBA'), 'focus_y.png')
    zp, zm = X.card(250, 104, base=(14, 14, 18), alpha=200, r=52); save(zp.resize((250, 104), Image.LANCZOS), 'zoom_pill.png')
    X.pill('TANPA PECAH', 58, WHITE, GREEN, icon='check', disc=WHITE, ink=GREEN, out='a10_tajam.png')


def s11():
    X.pill('MASIH BAGUS', 58, WHITE, GREEN, icon='check', disc=WHITE, ink=GREEN, out='a11_bagus.png')
    X.pill('AI', 84, WHITE, (124, 70, 255), icon='star', disc=WHITE, ink=(124, 70, 255), out='a11_ai.png')
    w, h = 900, 90; yy = np.linspace(-1, 1, h)[:, None]
    al = np.exp(-(yy / 0.12) ** 2) * 255 + np.exp(-(yy / 0.5) ** 2) * 70
    arr = np.dstack([np.full((h, w), 150.0), np.full((h, w), 120.0), np.full((h, w), 255.0), np.repeat(al, w, 1)])
    save(Image.fromarray(arr.clip(0, 255).astype(np.uint8), 'RGBA'), 'a11_scan.png')                  # -> 900x90
    g = Image.new('RGBA', (900, 1600), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for x in range(0, 900, 60): d.line([(x, 0), (x, 1600)], fill=(160, 120, 255, 70), width=2)
    for y in range(0, 1600, 60): d.line([(0, y), (900, y)], fill=(160, 120, 255, 70), width=2)
    save(g, 'a11_grid.png')


def s12():
    u = SS; w, h = 900 * u, 520 * u
    im, m = X.card(900, 520, base=(20, 22, 34))
    for (x0, y0, sw, sh_, lab, hi) in ((110, 110, 380, 285, 'Sensor besar', True), (600, 190, 190, 143, 'HP biasa', False)):
        sm_ = rrmask(w, h, 14 * u, [x0 * u, y0 * u, (x0 + sw) * u, (y0 + sh_) * u])
        xs = np.linspace(0, 1, w)[None, :]; ys = np.linspace(0, 1, h)[:, None]
        rb = np.dstack([90 + 80 * np.sin(xs * 9 + ys * 3), 70 + 60 * np.sin(xs * 7 - ys * 5 + 1), 160 + 70 * np.cos(xs * 5 + ys * 4), np.full((h, w), 255.0)])
        sen = masked(Image.fromarray(rb.clip(0, 255).astype(np.uint8), 'RGBA'), sm_)
        gm = Image.new('L', (w, h), 0); dg = ImageDraw.Draw(gm)
        for x in range(x0 * u, (x0 + sw) * u, 12 * u): dg.line([(x, y0 * u), (x, (y0 + sh_) * u)], fill=255, width=u)
        for y in range(y0 * u, (y0 + sh_) * u, 12 * u): dg.line([(x0 * u, y), ((x0 + sw) * u, y)], fill=255, width=u)
        sen = paint(sen, (10, 10, 30), scaleL(ImageChops.multiply(gm, sm_), 0.5))
        fr = ImageChops.subtract(rrmask(w, h, 20 * u, [(x0 - 14) * u, (y0 - 14) * u, (x0 + sw + 14) * u, (y0 + sh_ + 14) * u]), sm_)
        im.alpha_composite(body(fr, G.gold_stops() if hi else [(0, (200, 204, 214)), (1, (110, 114, 126))], (220, 180, 60) if hi else (160, 164, 174), gloss=0.4, rim=0.7))
        im.alpha_composite(sen)
        im = paint(im, WHITE, scaleL(rrmask(w, h, 10 * u, [(x0 + 10) * u, (y0 + 8) * u, (x0 + sw - 10) * u, int((y0 + sh_ * 0.35) * u)]).filter(ImageFilter.GaussianBlur(8 * u)), 0.18))
        ImageDraw.Draw(im).text(((x0 + sw / 2) * u, 460 * u), lab, font=font(36 * u), fill=YEL + (255,) if hi else (190, 196, 214, 255), anchor='mm')
    G.finish(im, out='a12_sensor.png')                                                              # -> 980x600
    X.pill('8K', 100, WHITE, (220, 40, 60), icon='cam', disc=WHITE, ink=(220, 40, 60), out='a12_8k.png')
    X.pill('REC', 52, WHITE, (34, 34, 44), icon='flag', out='a12_rec.png')   # 'flag' disc reads as a red/white dot


def s13():
    G.grad_text('TAPI...', 230, WHITE, stroke=10, stroke_col=(110, 0, 10), glow=(230, 30, 40), out='a13_tapi.png')


def s14():
    G.bar_col(YEL, out='bar_y.png'); G.bar_col((236, 50, 56), out='bar_r.png')                     # -> 150x700
    for nm, t in (('utama', 'Utama'), ('zoom', 'Zoom'), ('lebar', 'Sudut lebar')):
        X.pill(t, 40, DARK, WHITE, padx=34, out='a14_lbl_%s.png' % nm)
    G.rubber_stamp(['PALING', 'LEMAH'], 640, 320, 10, 104, out='a14_stamp.png')


def s15():
    u = SS; w, h = 900 * u, 420 * u
    m = rrmask(w, h, 60 * u)
    ys = np.linspace(0, 1, h)[:, None]; rng = np.random.default_rng(2); br = np.repeat(rng.normal(0, 1, (1, w)), h, 0) * 4
    base = 120 - 50 * ys + br
    alu = Image.fromarray(np.dstack([base * 0.95, base * 0.97, base * 1.04, np.full((h, w), 255.0)]).clip(0, 255).astype(np.uint8), 'RGBA')
    im = masked(alu, m); im = paint(im, WHITE, inner(m, (0, 4 * u), 3 * u, 140))
    slot = rrmask(w, h, 62 * u, [260 * u, 150 * u, 640 * u, 274 * u])
    rim_ = ImageChops.subtract(rrmask(w, h, 72 * u, [248 * u, 138 * u, 652 * u, 286 * u]), slot)
    im.alpha_composite(body(rim_, [(0, (240, 242, 248)), (1, (120, 124, 136))], (180, 184, 196), gloss=0.4, rim=0.8))
    im = paint(im, (4, 4, 6), slot); im = paint(im, (0, 0, 0), inner(slot, (0, 10 * u), 10 * u, 200))
    tg = rrmask(w, h, 12 * u, [312 * u, 196 * u, 588 * u, 228 * u]); im.alpha_composite(body(tg, [(0, (60, 60, 70)), (1, (20, 20, 26))], (40, 40, 48), gloss=0.2, rim=0.6))
    for k in range(12):
        x = (326 + k * 22) * u; cm = rrmask(w, h, 2 * u, [x, 200 * u, x + 12 * u, 212 * u]); im.alpha_composite(body(cm, G.gold_stops(), (230, 180, 60), gloss=0.5, rim=0.3))
    G.finish(im, out='a15_port.png')                                                                # -> 980x500
    X.pill('USB 2.0', 76, WHITE, REDC, icon='usb', disc=WHITE, ink=REDC, out='a15_usb2.png')
    X.pill('LEBIH LAMA', 60, WHITE, REDC, icon='hour', disc=WHITE, ink=REDC, out='a15_lama.png')
    X.icon('phone', 200, (90, 70, 180), WHITE, glow=(140, 110, 255), out='a15_phone.png')
    # laptop 520x360
    w, h = 520 * u, 360 * u; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sc = rrmask(w, h, 20 * u, [70 * u, 10 * u, 450 * u, 280 * u])
    im.alpha_composite(body(sc, [(0, (90, 94, 108)), (1, (40, 42, 52))], (60, 64, 76), gloss=0.2, rim=0.8))
    disp = rrmask(w, h, 8 * u, [88 * u, 28 * u, 432 * u, 262 * u])
    im.alpha_composite(masked(vgrad(w, h, [(0, (60, 90, 200)), (1, (20, 30, 80))]), disp))
    bs = Image.new('L', (w, h), 0); ImageDraw.Draw(bs).polygon([(40 * u, 290 * u), (480 * u, 290 * u), (510 * u, 340 * u), (10 * u, 340 * u)], fill=255)
    im.alpha_composite(body(bs, [(0, (230, 232, 240)), (1, (130, 134, 146))], (190, 194, 204), gloss=0.3, rim=0.8))
    G.finish(im, out='a15_laptop.png')                                                              # -> 600x440
    # video file icon 150x180
    w, h = 150 * u, 180 * u; fm = Image.new('L', (w, h), 0)
    ImageDraw.Draw(fm).polygon([(0, 0), (105 * u, 0), (150 * u, 45 * u), (150 * u, 180 * u - 1), (0, 180 * u - 1)], fill=255)
    im = body(fm, [(0, (255, 255, 255)), (1, (214, 218, 228))], (240, 242, 246), gloss=0.2, rim=0.5)
    ImageDraw.Draw(im).polygon([(55 * u, 70 * u), (55 * u, 130 * u), (105 * u, 100 * u)], fill=(124, 78, 210, 255))
    ImageDraw.Draw(im).text((75 * u, 160 * u), '8K', font=font(22 * u), fill=(40, 44, 56, 255), anchor='mm')
    G.finish(im, out='a15_file.png')                                                                # -> 230x260
    G.meter((90, 70, 200), out='meter_v.png', well=False); G.meter(None, out='meter_well.png', well=True)   # -> 440x60


def s16():
    X.icon('spk', 190, (90, 70, 180), WHITE, glow=(140, 110, 255), out='a16_spk.png')
    G.meter(None, out='a16_track.png', well=True)
    G.meter((120, 90, 230), out='a16_fill.png')
    u = SS; kn = Image.new('L', (96 * u, 96 * u), 0); ImageDraw.Draw(kn).ellipse([4 * u, 4 * u, 92 * u, 92 * u], fill=255)
    G.finish(body(kn, [(0, (255, 255, 255)), (1, (200, 204, 216))], (235, 238, 244), gloss=0.5, rim=0.5), pad=20, out='a16_knob.png')   # -> 136x136
    X.pill('ENAK', 56, WHITE, GREEN, icon='check', disc=WHITE, ink=GREEN, out='a16_ok.png')
    X.pill('PECAH', 56, WHITE, REDC, icon='cross', disc=WHITE, ink=REDC, out='a16_pecah.png')
    for nm, bad in (('a16_wave_ok.png', False), ('a16_wave_bad.png', True)):                        # sound arcs 400x400 (source at left centre)
        w = 400 * u; m = Image.new('L', (w, w), 0); d = ImageDraw.Draw(m)
        for k, r_ in enumerate((90, 160, 230, 300)):
            if not bad: d.arc([(40 - r_) * u, (200 - r_) * u, (40 + r_) * u, (200 + r_) * u], -40, 40, fill=255, width=14 * u)
            else:
                pts = []
                for a in np.linspace(-40, 40, 26):
                    rr_ = r_ + (18 if int((a + 40) / 3.2) % 2 else -18)
                    pts.append(((40 + rr_ * np.cos(np.radians(a))) * u, (200 + rr_ * np.sin(np.radians(a))) * u))
                d.line(pts, fill=255, width=12 * u, joint='curve')
        col = (120, 230, 150) if not bad else (255, 70, 70)
        im = Image.new('RGBA', (w, w), (0, 0, 0, 0)); im = paint(im, col, scaleL(m.filter(ImageFilter.GaussianBlur(10 * u)), 0.6)); im = paint(im, lt(col, 0.4), m)
        save(im.resize((400, 400), Image.LANCZOS), nm)
    # digital scale 760x330 (+pad 40): platform + body + LCD window (centre of the window at canvas (420, 300))
    w, h = 760 * u, 330 * u; im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    pl = rrmask(w, h, 24 * u, [0, 40 * u, w - 1, 110 * u])
    im.alpha_composite(body(pl, [(0, (250, 252, 255)), (1, (190, 196, 208))], (220, 224, 232), gloss=0.5, rim=0.6))
    bd = rrmask(w, h, 30 * u, [30 * u, 100 * u, w - 30 * u, 320 * u])
    im.alpha_composite(body(bd, [(0, (70, 74, 88)), (1, (24, 26, 32))], (44, 48, 58), gloss=0.2, rim=0.8))
    lcd = rrmask(w, h, 14 * u, [210 * u, 160 * u, 550 * u, 280 * u])
    im.alpha_composite(masked(vgrad(w, h, [(0, (120, 200, 170)), (1, (60, 140, 120))]), lcd)); im = paint(im, (0, 0, 0), inner(lcd, (0, 6 * u), 6 * u, 120))
    G.finish(im, out='a16_scale.png')                                                               # -> 840x410, LCD centre (420, 300)


def s17():
    G.hangtag(PAPER_Y, DARK, 'HARGA RESMI', 'Varian 256 GB', out='a17_tag.png')                    # -> 980x380, price text centre (598, 196)
    G.hangtag(PAPER_Y, DARK, 'HARGA RESMI', 'Varian 512 GB', out='a18_tag.png', seed=4)
    X.pill('256 GB', 72, WHITE, (60, 90, 220), icon='chip', disc=WHITE, ink=(60, 90, 220), out='a17_256.png')
    X.pill('512 GB', 72, WHITE, (124, 70, 220), icon='chip', disc=WHITE, ink=(124, 70, 220), out='a18_512.png')


def s20():
    G.grad_text('17T', 520, (255, 255, 255), stroke=0, out='a20_17t_big.png')
    u = SS
    for nm, t, hh, base in (('a20_step_17t.png', '17T', 220, (112, 122, 142)), ('a20_step_pro.png', '17T Pro', 360, YEL)):
        w, h = 380 * u, hh * u; th = 20 * u
        slab = rrmask(w, h, 26 * u, [0, th, w - 1, h - 1]); im = masked(vgrad(w, h, [(0, dk(base, 0.3)), (1, dk(base, 0.55))]), slab)
        face = rrmask(w, h, 26 * u, [0, 0, w - 1, h - 1 - th])
        im.alpha_composite(body(face, [(0, lt(base, 0.3)), (0.55, base), (1, dk(base, 0.12))], base, gloss=0.4, rim=0.6))
        press_text(im, (w / 2, 74 * u), t, 66 * u, DARK if base == YEL else (240, 242, 248))
        G.finish(im, glow=base if base == YEL else None, glow_a=80, out=nm)                         # -> 460 x (hh+80)
    G.crown(out='crown.png')                                                                        # -> 600x460
    X.pill('TERTINGGI', 58, DARK, YEL, icon='crown', disc=DARK, ink=YEL, out='a20_tinggi.png')


def s21():
    im = cv2.imread(A + 'foto/monas_ayusaraswati_cc0.jpg').astype(np.float32) / 255
    h0, w0 = im.shape[:2]; cw = int(h0 * 1080 / 1920); x0 = int(np.clip(1560 - cw / 2, 0, w0 - cw))
    im = im[:, x0:x0 + cw]
    im = np.clip((im - 0.35) * 1.45 + 0.42, 0, 1)                                                    # de-haze
    yy = np.linspace(0, 1, im.shape[0])[:, None, None]
    sky = np.array([0.95, 0.62, 0.30])[None, None, :] * (1 - yy) + np.array([0.75, 0.55, 0.42])[None, None, :] * yy   # warm sky (BGR)
    skym = np.clip((0.62 - yy) / 0.5, 0, 1) * (im.mean(-1, keepdims=True) > 0.55)
    im = im * (1 - 0.45 * skym) + sky * 0.45 * skym
    im[..., 2] = np.clip(im[..., 2] * 1.06, 0, 1); im[..., 0] *= 0.94                                 # warm
    out = cv2.resize((im * 255).astype(np.uint8), (1188, 2112), interpolation=cv2.INTER_AREA)
    cv2.imwrite(T + 'a21_monas.png', out)                                                           # -> 1188x2112 (10 % overscan)
    u = SS; w, h = 220 * u, 300 * u; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    d.ellipse([10 * u, 10 * u, 210 * u, 210 * u], fill=255); d.polygon([(30 * u, 160 * u), (190 * u, 160 * u), (110 * u, 296 * u)], fill=255)
    im2 = body(m, [(0, (255, 90, 90)), (0.5, (226, 34, 44)), (1, (150, 14, 24))], (220, 40, 45), gloss=0.4, rim=0.7)
    hm = Image.new('L', (w, h), 0); ImageDraw.Draw(hm).ellipse([68 * u, 68 * u, 152 * u, 152 * u], fill=255)
    im2.alpha_composite(body(hm, [(0, (255, 255, 255)), (1, (220, 224, 232))], WHITE, gloss=0.3, rim=0.5))
    G.finish(im2, out='a21_pin.png')                                                                # -> 300x380, tip at (150, 336)
    X.pill('JAKARTA', 66, DARK, WHITE, icon='pin', disc=REDC, ink=WHITE, out='a21_jkt.png')
    G.calendar('2 JUNI', '2026', out='a21_cal.png', hdr=(214, 34, 44))


def s22():
    G.collab_card(Image.open(T + 'wordmark_xiaomi_k.png'), Image.open(A + 'logo/leica_logo_pd.png').convert('RGBA'), out='a22_collab.png')  # -> 980x500
    X.pill_flag('JERMAN', 62, DARK, WHITE, out='a22_jerman.png')
    X.pill('LEGENDARIS', 62, DARK, YEL, icon='star', disc=DARK, ink=YEL, out='a22_legend.png')


def s23():
    u = SS
    for k, (sub, t) in enumerate((('Xiaomi 17T Pro · 512 GB · Jakarta', 'baru saja'), ('Xiaomi 17T Pro · 256 GB · Surabaya', '1 mnt'),
                                  ('Xiaomi 17T Pro · 512 GB · Bandung', '2 mnt')), 1):
        w, h = 880 * u, 190 * u; m = rrmask(w, h, 44 * u)
        im = body(m, [(0, (255, 255, 255)), (0.7, (246, 247, 251)), (1, (224, 228, 236))], (240, 242, 246), gloss=0.15, rim=0.3)
        im = G.icon_disc(im, 95 * u, 95 * u, 120 * u, 'bag', ORANGE, WHITE)
        press_text(im, (180 * u, 72 * u), 'Pesanan baru!', 46 * u, DARK, anchor='lm')
        ImageDraw.Draw(im).text((180 * u, 128 * u), sub, font=font(28 * u), fill=(110, 116, 130, 255), anchor='lm')
        ImageDraw.Draw(im).text((850 * u, 60 * u), t, font=font(24 * u), fill=(150, 156, 170, 255), anchor='rm')
        G.finish(im, out='a23_notif%d.png' % k)                                                     # -> 960x270
    X.icon('cart', 260, ORANGE, WHITE, glow=ORANGE, out='a23_cart.png')
    X.pill('STOK MENIPIS', 56, WHITE, REDC, icon='fire', disc=WHITE, ink=REDC, out='a23_stok.png')
    w, h = 420 * u, 260 * u; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(200 * u, 20 * u), (200 * u, 240 * u), (20 * u, 130 * u)], fill=255); d.polygon([(400 * u, 20 * u), (400 * u, 240 * u), (220 * u, 130 * u)], fill=255)
    G.finish(body(m, [(0, (255, 255, 255)), (1, (210, 214, 226))], WHITE, gloss=0.3, rim=0.4), glow=(255, 255, 255), glow_a=90, out='a23_rew.png')   # -> 500x340
    rng = np.random.default_rng(9); arr = np.zeros((1920, 1080, 4), np.float32)
    for k in range(70):
        y = rng.integers(0, 1920); hh = rng.integers(2, 14); arr[y:y + hh, :, :3] = 255; arr[y:y + hh, :, 3] = rng.uniform(40, 150)
    save(Image.fromarray(arr.astype(np.uint8), 'RGBA'), 'a23_vhs.png')


SECTIONS = dict(walls=walls, captions=captions, s01=s01, s02=s02, s03=s03, s04=s04, s05=s05, s06=s06, s07=s07, s08=s08, s09=s09,
                s10=s10, s11=s11, s12=s12, s13=s13, s14=s14, s15=s15, s16=s16, s17=s17, s20=s20, s21=s21, s22=s22, s23=s23)
if __name__ == '__main__':
    for k in (sys.argv[1:] or list(SECTIONS)):
        SECTIONS[k](); print('done', k, flush=True)
