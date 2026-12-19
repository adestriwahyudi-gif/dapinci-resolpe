# prep.py - every 2D texture for the funny POCO M3 Short ("Panggung Kuning-Hitam" style: dark stage, POCO yellow,
# one red accent for problems, white Poppins captions with a soft shadow, Fluent 3D emoji + licensed photos).
# python prep.py [section ...]   sections: base caps s01 ... s15 (none = all). Phone textures come from prep_hp.py.
# Writes tex/*.png and tex/layout_poco.json (pixel positions the scene scripts need, e.g. where the ticks go).
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps, ImageEnhance
from tx import *
import tx

if os.name != 'nt':   # container test run: same look with local fonts
    I = '/usr/share/fonts/opentype/inter/'
    tx.FONTS.update({'poppins': '/tmp/fonts/Poppins-Bold.ttf', 'segoe': I + 'Inter-Regular.otf', 'segoe_sb': I + 'Inter-SemiBold.otf',
                     'segoe_b': I + 'Inter-Bold.otf', 'segoe_bl': I + 'InterDisplay-Black.otf', 'segoe_l': I + 'Inter-Light.otf',
                     'bahn': I + 'Inter-SemiBold.otf', 'consolas_b': '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'})

W, H = 1080, 1920
YEL = (250, 206, 22); YEL_L = (255, 228, 92); YEL_D = (214, 160, 0); BLK = (14, 14, 16); INK = (24, 24, 27)
WHITE = (246, 244, 238); PAPER = (250, 248, 241); RED = (232, 49, 47); GREEN = (52, 199, 89); GREY = (150, 150, 154)
ASET = P_ROOT + '03_Aset/'
EMO = ASET + 'foto/emoji_fluent/'
OLAH = ASET + 'foto/olah/'
LOGO = ASET + 'logo/'
LAYOUT = {}


def A(c, a=255): return tuple(c[:3]) + (a,)


def canvas(w, h, col=(0, 0, 0, 0)): return Image.new('RGBA', (int(w), int(h)), col)


def txt(s, font, size, color=WHITE, var=None, tracking=0, stroke=0, stroke_fill=None):
    """single line of text, tight canvas (+6 px)"""
    f = F(font, size, var); asc, desc = f.getmetrics(); m = 6 + stroke
    im = canvas(int(text_size(s, f, tracking)) + 2 * m, asc + desc + 2 * m)
    kw = {'stroke_width': stroke, 'stroke_fill': A(stroke_fill or BLK)} if stroke else {}
    draw_text(ImageDraw.Draw(im), (m, m), s, f, A(color), tracking, **kw)
    return im.crop(im.getbbox()) if im.getbbox() else im


def with_shadow(im, blur=18, off=(0, 10), opacity=0.55, p=40, color=(0, 0, 0)):
    q = pad(im, p)
    return Image.alpha_composite(shadow(q.getchannel('A'), blur=blur, off=off, opacity=opacity, color=color), q)


def paste_c(dst, im, cx, cy):
    """alpha-composite im centred at (cx, cy)"""
    dst.alpha_composite(im, (int(round(cx - im.size[0] / 2.0)), int(round(cy - im.size[1] / 2.0))))


def rot(im, ang):
    return im.rotate(ang, Image.BICUBIC, expand=True)


def emoji(stem, size):
    im = Image.open(EMO + stem + '.png').convert('RGBA')
    return im.resize((int(size), int(size)), Image.LANCZOS)


def chip(text, size=40, fg=BLK, bg=YEL, padx=28, pady=14, font='bahn', var='Bold', r=None, border=None, tracking=2,
         icon=None, icon_size=None, gap=14, pr=0):
    t = txt(text, font, size, fg, var=var, tracking=tracking)
    ic = emoji(icon, icon_size or int(size * 1.5)) if isinstance(icon, str) else icon
    iw = (ic.size[0] + gap) if ic is not None else 0
    h = max(t.size[1], ic.size[1] if ic is not None else 0) + 2 * pady
    w = t.size[0] + iw + 2 * padx + pr
    im = canvas(w, h); d = ImageDraw.Draw(im); rr = h // 2 if r is None else r
    d.rounded_rectangle([0, 0, w - 1, h - 1], rr, fill=A(bg) if len(bg) == 3 else bg,
                        outline=A(border) if border else None, width=3 if border else 0)
    x = padx
    if ic is not None:
        im.alpha_composite(ic, (x, (h - ic.size[1]) // 2)); x += iw
    im.alpha_composite(t, (x, (h - t.size[1]) // 2))
    return im


def gloss(im, strength=0.22, top=0.5):
    """soft white highlight on the upper part of an RGBA shape (keeps alpha)"""
    w, h = im.size
    g = arr2img(lin(w, h, [(0, (255, 255, 255, int(255 * strength))), (top, (255, 255, 255, 0)), (1, (255, 255, 255, 0))]))
    g = masked(g, im.getchannel('A'))
    return Image.alpha_composite(im, g)


def sharpen(im, amount=1.4):
    return ImageEnhance.Sharpness(im).enhance(amount)


def up(im, k):
    return sharpen(im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS), 1.25)


def find_coeffs(dst, src):
    m = []
    for (x, y), (X, Y) in zip(dst, src):
        m.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); m.append([0, 0, 0, x, y, 1, -Y * x, -Y * y])
    return np.linalg.solve(np.array(m, float), np.array(src, float).reshape(8)).tolist()


def order_quad(pts):
    s = [p[0] + p[1] for p in pts]; d = [p[0] - p[1] for p in pts]
    return [pts[int(np.argmin(s))], pts[int(np.argmax(d))], pts[int(np.argmax(s))], pts[int(np.argmin(d))]]


def warp_into(base, scr, quad, r=18):
    """perspective-warp scr into quad (TL, TR, BR, BL) of base; rounded screen corners; glass sheen on top"""
    w, h = scr.size
    sc = scr.copy(); sc.putalpha(ImageChops.multiply(sc.getchannel('A'), rrmask(w, h, r)))
    co = find_coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)])
    wp = sc.transform(base.size, Image.PERSPECTIVE, co, Image.BICUBIC)
    sheen = arr2img(lin(w, h, [(0, (255, 255, 255, 0)), (0.42, (255, 255, 255, 0)), (0.5, (255, 255, 255, 34)),
                               (0.62, (255, 255, 255, 0)), (1, (255, 255, 255, 0))], ang=58))
    sheen.putalpha(ImageChops.multiply(sheen.getchannel('A'), rrmask(w, h, r)))
    out = Image.alpha_composite(base, wp)
    return Image.alpha_composite(out, sheen.transform(base.size, Image.PERSPECTIVE, co, Image.BICUBIC))


def inset_quad(q, k=9):
    (a, b, c, d) = q
    return [(a[0] + k, a[1] + k), (b[0] - k, b[1] + k), (c[0] - k, c[1] - k), (d[0] + k, d[1] - k)]


def caption(text, size=104, maxw=930, hi=YEL, color=WHITE):
    im = rich(text, 'poppins', size, color=color, hi=hi, maxw=maxw, align='center', lh=1.0, upper=True, stroke=3,
              stroke_fill=(16, 16, 18))
    return with_shadow(im, blur=16, off=(0, 9), opacity=0.75, p=40)


def halftone(w, h, pitch, rmax, color, cx, cy, radius, alpha=255):
    """halftone dot field fading out from (cx, cy) over radius (comic flavour)"""
    im = canvas(w, h); d = ImageDraw.Draw(im)
    for y in range(pitch // 2, h, pitch):
        for x in range(pitch // 2 + (pitch // 2 if (y // pitch) % 2 else 0), w, pitch):
            k = 1 - math.hypot(x - cx, y - cy) / radius
            if k <= 0: continue
            rr = rmax * k
            if rr < 0.6: continue
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=A(color, alpha))
    return im


# ======================================================================================= base
def base():
    # dark stage: warm-grey glow top centre, floor pool, faint yellow halftone in two corners
    a = radial_arr(W, H, [(0, (42, 41, 44)), (0.55, (20, 20, 22)), (1, (8, 8, 9))], cx=0.5, cy=0.36, rx=0.95)
    bg = arr2img(a)
    fl = arr2img(radial_arr(W, H, [(0, (255, 236, 170, 46)), (0.6, (255, 236, 170, 10)), (1, (255, 236, 170, 0))],
                            cx=0.5, cy=0.80, rx=0.62, ry=0.10))
    bg = Image.alpha_composite(bg, fl)
    bg = Image.alpha_composite(bg, halftone(W, H, 26, 6.5, YEL, 0, 0, 620, 40))
    bg = Image.alpha_composite(bg, halftone(W, H, 26, 6.5, YEL, W, H, 700, 34))
    save(bg.convert('RGB').convert('RGBA'), 'bg.png')
    # yellow stage (identity reveal / CTA cards)
    a = radial_arr(W, H, [(0, (255, 222, 70)), (0.6, (246, 196, 10)), (1, (214, 156, 0))], cx=0.5, cy=0.4, rx=0.9)
    yb = arr2img(a)
    yb = Image.alpha_composite(yb, halftone(W, H, 26, 7, BLK, 0, 0, 640, 26))
    yb = Image.alpha_composite(yb, halftone(W, H, 26, 7, BLK, W, H, 700, 22))
    save(yb, 'bg_kuning.png')
    # problem stage (scenes 10-12): same dark stage, red halftone instead of yellow
    a = radial_arr(W, H, [(0, (64, 30, 32)), (0.55, (30, 15, 16)), (1, (10, 6, 6))], cx=0.5, cy=0.36, rx=0.95)
    rb = Image.alpha_composite(arr2img(a), halftone(W, H, 26, 6.5, RED, 0, 0, 620, 60))
    rb = Image.alpha_composite(rb, halftone(W, H, 26, 6.5, RED, W, H, 700, 50))
    save(rb, 'bg_merah.png')
    # vignette, caption scrim, flash, spotlight cone, rim glow
    save(arr2img(radial_arr(W, H, [(0, (0, 0, 0, 0)), (0.62, (0, 0, 0, 0)), (1, (0, 0, 0, 170))], rx=0.78)), 'vig.png')
    s = np.zeros((H, W, 4), np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    s[..., 3] = np.clip(np.maximum((420 - yy) / 420.0, (yy - 1380) / 540.0), 0, 1) ** 1.6 * 150
    save(arr2img(s), 'scrim.png')
    save(fill((W, H), (255, 255, 255)), 'flash.png')
    cw, ch = 760, 1500
    yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
    half = 40 + (yy / ch) * (cw / 2.0 - 40)
    edge = np.clip(1 - np.abs(xx - cw / 2.0) / half, 0, 1) ** 0.9
    fall = np.clip(1 - yy / ch, 0, 1) ** 0.55 * np.clip(yy / 60.0, 0, 1)
    cone = np.zeros((ch, cw, 4), np.float32); cone[..., 0] = 255; cone[..., 1] = 246; cone[..., 2] = 214
    cone[..., 3] = edge * fall * 120
    save(arr2img(cone).filter(ImageFilter.GaussianBlur(6)), 'sorot.png')
    # requirement tracker (scenes 06-09): three pills, 0..3 ticked
    items = [('BATERAI', 'battery_3d'), ('SUARA', 'speaker_high_volume_3d'), ('REMOTE AC', 'snowflake_3d')]
    for n in range(4):
        pills = []
        for i, (lab_, ic) in enumerate(items):
            done = i < n
            p = chip(lab_, 30, fg=BLK if done else WHITE, bg=YEL if done else (36, 36, 40), pr=48 if done else 0,
                     padx=20, pady=12, icon=ic, icon_size=50, gap=10, border=None if done else (80, 80, 86))
            if done:
                ck = emoji('check_mark_button_3d', 50); q = canvas(p.size[0] + 26, p.size[1] + 16)
                q.alpha_composite(p, (0, 8)); q.alpha_composite(ck, (p.size[0] - 64, (q.size[1] - 50) // 2)); p = q
            else:
                q = canvas(p.size[0] + 26, p.size[1] + 16); q.alpha_composite(p, (0, 8)); p = q
            pills.append(p)
        wsum = sum(p.size[0] for p in pills) + 14 * 2; hh = max(p.size[1] for p in pills)
        im = canvas(wsum, hh); x = 0
        for p in pills:
            im.alpha_composite(p, (x, (hh - p.size[1]) // 2)); x += p.size[0] + 14
        save(with_shadow(im, blur=10, off=(0, 5), opacity=0.5, p=20), 'hud_%d.png' % n)
    save(with_shadow(chip('TAPI MASALAHNYA...', 34, fg=WHITE, bg=RED, padx=26, pady=12, icon='grimacing_face_3d',
                          icon_size=54), blur=10, off=(0, 5), opacity=0.5, p=20), 'hud_masalah.png')
    # every emoji the scenes use, at native 256 px
    for stem in ['battery_3d', 'low_battery_3d', 'speaker_high_volume_3d', 'muted_speaker_3d', 'thumbs_up_3d_default',
                 'video_game_3d', 'spider_web_3d', 'cricket_3d', 'money_with_wings_3d', 'purse_3d', '3rd_place_medal_3d',
                 'drum_3d', 'snowflake_3d', 'cold_face_3d', 'wind_face_3d', 'tear-off_calendar_3d', 'spiral_calendar_3d',
                 'electric_plug_3d', 'shower_3d', 'fork_and_knife_with_plate_3d', 'clapper_board_3d', 'popcorn_3d',
                 'sleeping_face_3d', 'zzz_3d', 'snail_3d', 'hourglass_not_done_3d', 'headstone_3d', 'wilted_flower_3d',
                 'check_mark_button_3d', 'cross_mark_3d', 'sparkles_3d', 'collision_3d', 'thinking_face_3d',
                 'grimacing_face_3d', 'red_question_mark_3d', 'fast_reverse_button_3d', 'repeat_button_3d', 'money_bag_3d',
                 'office_building_3d', 'alarm_clock_3d', 'label_3d', 'magnifying_glass_tilted_left_3d', 'trumpet_3d']:
        Image.open(EMO + stem + '.png').convert('RGBA').save(T + 'em_' + stem.replace('_3d', '').replace('_default', '') + '.png')
    # thumb covering a speaker: thumbs-up turned so the thumb lies flat pointing left
    th = emoji('thumbs_up_3d_default', 256)
    save(rot(th, 90), 'em_jempol_kiri.png'); save(rot(th, -90), 'em_jempol_kanan.png')


# ======================================================================================= captions
CAPS = {1: ['3 *SYARAT*', 'YANG KETIGA... *ANEH*'],
        2: ['BATERAI *AWET*', 'SUARA *KENCANG*', '*REMOTE AC?*'],
        3: ['HABIS SEBELUM|*MAKAN SIANG*'],
        4: ['*KETUTUP* JEMPOL'],
        5: ['*DOMPETKU*'],
        6: ['*6.000 mAh*'],
        7: ['PERINGKAT...', '*3*'],
        8: ['STEREO *BENERAN*'],
        9: ['INFRA MERAH =|*REMOTE AC*'],
        10: ['HAMPIR *6 TAHUN*'],
        11: ['HAMPIR *3 JAM*'],
        12: ['TAMAT DI|*ANDROID 12*'],
        13: ['HARGA *RILIS*'],
        14: ['DOMPET *SELAMAT*', 'AC KANTOR *NURUT*'],
        15: ['ULANGI DARI *AWAL*']}


def caps():
    for k, lst in CAPS.items():
        for j, t in enumerate(lst, 1):
            size = 150 if t in ('*3*',) else 104
            save(caption(t, size=size), 'a%02d_cap%d.png' % (k, j))


# ======================================================================================= s01-s02 checklist card
CW, CH = 800, 1000
ROWS_Y = [400, 610, 820]          # row centres on the card
BOX_X = 220                       # checkbox centre x on the card
TXT_X = 300                       # row text left edge


def tick(sz=150):
    im = canvas(sz, sz); d = ImageDraw.Draw(im)
    pts = [(sz * 0.12, sz * 0.55), (sz * 0.40, sz * 0.82), (sz * 0.90, sz * 0.14)]
    d.line(pts, fill=A(BLK), width=int(sz * 0.2), joint='curve')
    for p in (pts[0], pts[-1]):
        rr = sz * 0.1; d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=A(BLK))
    d.line(pts, fill=A(YEL), width=int(sz * 0.11), joint='curve')
    for p in (pts[0], pts[-1]):
        rr = sz * 0.055; d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=A(YEL))
    return im


def card_base(title=True):
    im = canvas(CW, CH); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CW - 1, CH - 1], 38, fill=A(PAPER))
    # notebook rules + red margin (one accent)
    for y in range(250, CH - 60, 70):
        d.line([(40, y), (CW - 40, y)], fill=(150, 190, 225, 90), width=2)
    d.line([(120, 200), (120, CH - 40)], fill=A(RED, 150), width=3)
    im = gloss(im, 0.10, 0.4)
    # clip at the top
    clip = canvas(300, 120); dc = ImageDraw.Draw(clip)
    dc.rounded_rectangle([0, 28, 299, 119], 22, fill=A((30, 30, 33)))
    dc.rounded_rectangle([70, 0, 229, 70], 26, fill=A((48, 48, 52)))
    dc.ellipse([128, 16, 172, 52], fill=A(PAPER))
    dc.rounded_rectangle([10, 34, 289, 52], 9, fill=(255, 255, 255, 40))
    im.alpha_composite(clip, (CW // 2 - 150, -10 if False else 0))
    if title:
        f = F('poppins', 66); a_ = txt('SYARAT CARI', 'poppins', 66, BLK); b_ = txt('HP', 'poppins', 66, BLK)
        gap = int(text_size(' ', f)) + 22; tw_ = a_.size[0] + gap + b_.size[0]; th_ = max(a_.size[1], b_.size[1])
        hl = canvas(tw_ + 40, th_ + 30); dh = ImageDraw.Draw(hl)
        x0 = 20 + a_.size[0] + gap
        dh.polygon([(x0 - 10, 16), (x0 + b_.size[0] + 16, 10), (x0 + b_.size[0] + 12, th_ + 20), (x0 - 14, th_ + 24)], fill=A(YEL, 235))
        hl.alpha_composite(a_, (20, 15 + th_ - a_.size[1])); hl.alpha_composite(b_, (x0, 15 + th_ - b_.size[1]))
        im.alpha_composite(hl, ((CW - hl.size[0]) // 2, 140))
    for i, y in enumerate(ROWS_Y):
        d = ImageDraw.Draw(im)
        d.ellipse([60, y - 32, 124, y + 32], fill=A(BLK))
        n = txt(str(i + 1), 'poppins', 40, WHITE); im.alpha_composite(n, (92 - n.size[0] // 2, y - n.size[1] // 2 - 1))
        d.rounded_rectangle([BOX_X - 46, y - 46, BOX_X + 46, y + 46], 16, outline=A(BLK), width=7, fill=A((255, 255, 255)))
    return im


def row_text(s, size=54):
    return rich(s, 'poppins', size, color=BLK, hi=RED, maxw=440, align='left', lh=0.98)


def s01():
    c = card_base()
    for y in ROWS_Y:
        q = txt('? ? ?', 'poppins', 58, (170, 170, 176)); c.alpha_composite(q, (TXT_X, y - q.size[1] // 2))
    save(with_shadow(c, blur=30, off=(0, 22), opacity=0.55, p=60), 's01_kartu.png')
    save(tick(150), 'tick.png')
    LAYOUT['card'] = {'pad': 60, 'size': [CW + 120, CH + 120], 'rows_y': [y + 60 for y in ROWS_Y], 'box_x': BOX_X + 60,
                      'txt_x': TXT_X + 60}


def s02():
    texts = ['BATERAI AWET', 'SUARA KENCANG', 'BISA JADI *REMOTE AC*']
    for n in range(1, 4):
        c = card_base()
        for i, y in enumerate(ROWS_Y):
            if i < n:
                q = row_text(texts[i])
            else:
                q = txt('? ? ?', 'poppins', 58, (170, 170, 176))
            c.alpha_composite(q, (TXT_X, y - q.size[1] // 2))
        save(with_shadow(c, blur=30, off=(0, 22), opacity=0.55, p=60), 's02_kartu_%d.png' % n)
    # remote AC photo as a sticker (white border) for the 3rd box
    r = Image.open(OLAH + 'remote_ac_anon.png').convert('RGBA')
    r.thumbnail((300, 600), Image.LANCZOS); r = sharpen(r, 1.2)
    a = r.getchannel('A').filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.5))
    st = fill(r.size, (255, 255, 255)); st.putalpha(a)
    st = Image.alpha_composite(pad(st, 10), pad(r, 10))
    save(with_shadow(rot(st, -8), blur=14, off=(0, 10), opacity=0.5, p=30), 's02_remote.png')


# ======================================================================================= s03-s04 old phone
def old_phone():
    im = Image.open(OLAH + 'hp_lama_anon_layar_mati.png').convert('RGBA')
    q = json.load(open(OLAH + 'hp_lama_layar.json'))['screen_quad_px']
    return im, inset_quad([tuple(p) for p in q], 9)


def lock_screen(level, w=492, h=855):
    """old phone lock screen: time 11.59, big battery with % (green -> red), low-battery toast"""
    a = lin(w, h, [(0, (34, 40, 70)), (1, (10, 12, 22))])
    im = arr2img(a)
    im = Image.alpha_composite(im, arr2img(radial_arr(w, h, [(0, (120, 90, 200, 70)), (1, (0, 0, 0, 0))], cx=0.8, cy=0.15, rx=0.7)))
    d = ImageDraw.Draw(im)
    t = txt('11.59', 'segoe_l', 120, WHITE); im.alpha_composite(t, ((w - t.size[0]) // 2, 70))
    t = txt('Senin, 5 Desember', 'segoe', 30, (210, 210, 220)); im.alpha_composite(t, ((w - t.size[0]) // 2, 225))
    col = GREEN if level > 40 else ((255, 190, 0) if level > 15 else RED)
    bx, by, bw, bh = 116, 360, 260, 130
    d.rounded_rectangle([bx, by, bx + bw, by + bh], 22, outline=A(WHITE), width=9)
    d.rounded_rectangle([bx + bw + 6, by + 40, bx + bw + 24, by + bh - 40], 6, fill=A(WHITE))
    fw = int((bw - 30) * level / 100.0)
    if fw > 0: d.rounded_rectangle([bx + 15, by + 15, bx + 15 + fw, by + bh - 15], 12, fill=A(col))
    t = txt('%d%%' % level, 'segoe_b', 76, col if level <= 15 else WHITE); im.alpha_composite(t, ((w - t.size[0]) // 2, 530))
    if level <= 15:
        toast = chip('Baterai lemah' if level > 0 else 'Baterai habis', 30, fg=WHITE, bg=(60, 20, 22, 235), padx=24, pady=12,
                     font='segoe_sb', var=None, tracking=0)
        im.alpha_composite(toast, ((w - toast.size[0]) // 2, 690))
    if level == 0:
        dark = fill((w, h), (0, 0, 0)); dark.putalpha(150); im = Image.alpha_composite(im, dark)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([bx, by, bx + bw, by + bh], 22, outline=A(RED), width=9)
        d.rounded_rectangle([bx + bw + 6, by + 40, bx + bw + 24, by + bh - 40], 6, fill=A(RED))
        t = txt('0%', 'segoe_b', 76, RED); im.alpha_composite(t, ((w - t.size[0]) // 2, 530))
    return im


def wall_clock(sz=440, hh=11, mm=59, dark=False, hands=True):
    im = canvas(sz, sz); d = ImageDraw.Draw(im); c = sz / 2.0
    face = (24, 24, 27) if dark else (252, 251, 247); ink = WHITE if dark else BLK
    d.ellipse([6, 14, sz - 6, sz - 2], fill=(0, 0, 0, 90))
    d.ellipse([4, 4, sz - 4, sz - 4], fill=A((30, 30, 33)))
    d.ellipse([26, 26, sz - 26, sz - 26], fill=A(face))
    for i in range(60):
        a = math.radians(i * 6); r1 = c - 34; r0 = r1 - (26 if i % 5 == 0 else 11)
        d.line([(c + r0 * math.sin(a), c - r0 * math.cos(a)), (c + r1 * math.sin(a), c - r1 * math.cos(a))],
               fill=A(ink), width=7 if i % 5 == 0 else 3)
    for n, a in ((12, 0), (3, 90), (6, 180), (9, 270)):
        t = txt(str(n), 'poppins', 46, ink); r = c - 95
        im.alpha_composite(t, (int(c + r * math.sin(math.radians(a)) - t.size[0] / 2), int(c - r * math.cos(math.radians(a)) - t.size[1] / 2)))
    im = gloss(im, 0.18, 0.45)
    if hands:
        hand(im, (hh % 12 + mm / 60.0) * 30, c * 0.48, 15, ink)
        hand(im, mm * 6, c * 0.72, 10, ink)
        d = ImageDraw.Draw(im); d.ellipse([c - 14, c - 14, c + 14, c + 14], fill=A(ink))
    return im


def hand(im, deg, length, width, col, tail=0.18):
    d = ImageDraw.Draw(im); c = im.size[0] / 2.0; a = math.radians(deg)
    p1 = (c + length * math.sin(a), c - length * math.cos(a)); p0 = (c - length * tail * math.sin(a), c + length * tail * math.cos(a))
    d.line([p0, p1], fill=A(col), width=int(width))
    rr = width / 2.0
    for p in (p0, p1): d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=A(col))
    return im


def s03():
    ph, q = old_phone()
    for lv in (100, 60, 30, 10, 0):
        save(warp_into(ph, lock_screen(lv), q), 's03_hp_%03d.png' % lv)
    save(with_shadow(wall_clock(440), blur=18, off=(0, 12), opacity=0.5, p=30), 's03_jam.png')
    sec = canvas(500, 500); hand(sec, 0, 190, 6, RED, tail=0.22)
    d = ImageDraw.Draw(sec); d.ellipse([240, 240, 260, 260], fill=A(RED))
    save(sec, 's03_jam_detik.png')      # canvas = clock canvas incl. 30 px shadow pad -> same centre in Fusion
    save(chip('JAM 12.00 = MAKAN SIANG', 32, fg=BLK, bg=YEL, icon='fork_and_knife_with_plate_3d', icon_size=56), 's03_makan.png')
    LAYOUT['old_phone'] = {'size': list(ph.size), 'screen_quad': q}


def game_screen(w=855, h=492):
    im = arr2img(lin(w, h, [(0, (104, 196, 255)), (1, (196, 236, 255))]))
    d = ImageDraw.Draw(im)
    for cx, cy, s in ((150, 90, 1.0), (520, 60, 0.8), (720, 120, 1.1)):
        for dx, dy, r in ((0, 0, 34), (36, -12, 40), (76, 0, 32)):
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=(255, 255, 255, 235))
    d.rectangle([0, 380, w, h], fill=A((120, 72, 40)))
    for x in range(0, w, 48):
        d.rectangle([x, 380, x + 47, 404], fill=A((86, 190, 70))); d.line([(x, 404), (x, h)], fill=A((100, 60, 34)), width=2)
    d.rectangle([480, 300, 600, 380], fill=A((86, 190, 70))); d.rectangle([480, 324, 600, 380], fill=A((120, 72, 40)))
    for x in (320, 380, 440, 660):
        d.ellipse([x - 16, 250, x + 16, 282], fill=A(YEL), outline=A(YEL_D), width=4)
    d.rounded_rectangle([200, 300, 270, 380], 14, fill=A(YEL), outline=A(BLK), width=5)
    d.ellipse([238, 318, 252, 332], fill=A(BLK)); d.ellipse([254, 318, 266, 332], fill=A(BLK))
    t = txt('SKOR 1280', 'poppins', 34, WHITE, stroke=3, stroke_fill=BLK); im.alpha_composite(t, (24, 18))
    return im


def s04():
    ph, q = old_phone()
    ph2 = rot(ph, 90)
    w0 = ph.size[0]
    q2 = order_quad([(y, w0 - x) for (x, y) in q])
    save(warp_into(ph2, game_screen(), q2, r=14), 's04_hp_game.png')
    LAYOUT['old_phone_land'] = {'size': list(ph2.size), 'screen_quad': q2}
    for name, col, n in (('kuat', YEL, 3), ('redam', (120, 120, 126), 1)):
        im = canvas(260, 360); d = ImageDraw.Draw(im)
        for i in range(n):
            r = 70 + i * 60
            d.arc([20 - r, 180 - r, 20 + r, 180 + r], -48, 48, fill=A(col), width=22)
        save(glow(im, 10, 0.8) if name == 'kuat' else im, 's04_gel_%s.png' % name)


# ======================================================================================= s05 wallet
def puff(sz, seed):
    rnd = random.Random(seed); im = canvas(sz, sz); d = ImageDraw.Draw(im)
    for _ in range(18):
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(0, 0.2) * sz
        r = rnd.uniform(0.08, 0.17) * sz; x = sz / 2 + rr * math.cos(a); y = sz / 2 + rr * math.sin(a)
        g = rnd.randint(170, 220); d.ellipse([x - r, y - r, x + r, y + r], fill=(g, g - 8, g - 18, 110))
    im = im.filter(ImageFilter.GaussianBlur(sz * 0.025)); d = ImageDraw.Draw(im)
    for _ in range(22):
        a = rnd.uniform(0, 6.283); rr = rnd.uniform(0.3, 0.47) * sz; r = rnd.uniform(2, 5)
        x = sz / 2 + rr * math.cos(a); y = sz / 2 + rr * math.sin(a); g = rnd.randint(150, 210)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(g, g - 8, g - 18, 200))
    return im


def s05():
    w = Image.open(OLAH + 'dompet_potong.png').convert('RGBA')
    w = up(w, 1.7)
    save(with_shadow(w, blur=24, off=(0, 18), opacity=0.6, p=50), 's05_dompet.png')
    for i in range(3): save(puff(300, 7 + i), 's05_debu_%d.png' % i)
    LAYOUT['wallet'] = {'size': [w.size[0] + 100, w.size[1] + 100]}


# ======================================================================================= s06 giant number
def big_word(s, size, top=YEL_L, bot=YEL_D, stroke=0, font='poppins', tracking=-6):
    t = txt(s, font, size, (255, 255, 255), tracking=tracking)
    g = arr2img(lin(t.size[0], t.size[1], [(0, top), (1, bot)]))
    g = masked(g, t.getchannel('A'))
    if stroke:
        o = t.getchannel('A').filter(ImageFilter.MaxFilter(stroke * 2 + 1))
        ol = fill(t.size, BLK); ol.putalpha(o); g = Image.alpha_composite(pad(ol, 0), g)
    return g


def s06():
    n = big_word('6.000', 400)
    m = txt('mAh', 'poppins', 170, WHITE, tracking=-2)
    im = canvas(max(n.size[0], m.size[0]) + 40, n.size[1] + m.size[1] + 24)
    im.alpha_composite(n, ((im.size[0] - n.size[0]) // 2, 0))
    im.alpha_composite(m, ((im.size[0] - m.size[0]) // 2, n.size[1] + 24))
    save(with_shadow(im, blur=30, off=(0, 16), opacity=0.6, p=50), 's06_angka.png')
    sh = arr2img(lin(500, 1600, [(0, (255, 255, 255, 0)), (0.45, (255, 255, 255, 0)), (0.5, (255, 255, 255, 120)),
                                 (0.55, (255, 255, 255, 0)), (1, (255, 255, 255, 0))], ang=0))
    save(sh.filter(ImageFilter.GaussianBlur(14)), 's06_kilau.png')
    save(with_shadow(chip('BATERAI RAKSASA', 36, fg=BLK, bg=YEL, icon='battery_3d', icon_size=60), blur=12, off=(0, 6), opacity=0.5, p=24),
         's06_badge.png')


# ======================================================================================= s07 podium
def s07():
    Wp, Hp = 1020, 640
    im = canvas(Wp, Hp); d = ImageDraw.Draw(im)
    blocks = [('2', 30, 300), ('1', 360, 430), ('3', 690, 220)]     # label, x, front height
    bw, top = 300, 70
    tops = {}
    for lab_, x, fh in blocks:
        y0 = Hp - fh
        # top face (perspective strip)
        d.polygon([(x + 18, y0 - top), (x + bw - 18, y0 - top), (x + bw, y0), (x, y0)], fill=A((70, 70, 76)))
        # front face gradient
        fr = arr2img(lin(bw, fh, [(0, (46, 46, 52)), (1, (18, 18, 20))]))
        im.alpha_composite(fr, (x, y0))
        d = ImageDraw.Draw(im)
        d.line([(x, y0), (x + bw, y0)], fill=A(YEL), width=6)
        nn = big_word(lab_, 200 if lab_ == '1' else 170, stroke=0)
        im.alpha_composite(nn, (x + (bw - nn.size[0]) // 2, y0 + (fh - nn.size[1]) // 2 - 6))
        tops[lab_] = [x + bw // 2, y0 - top // 2]
    im = gloss(im, 0.10, 0.3)
    save(with_shadow(im, blur=26, off=(0, 18), opacity=0.6, p=40), 's07_podium.png')
    LAYOUT['podium'] = {'size': [Wp + 80, Hp + 80], 'tops': {k: [v[0] + 40, v[1] + 40] for k, v in tops.items()}}
    # frozen confetti (two depth layers)
    for name, seed, n, sz in (('a', 3, 70, 1.0), ('b', 11, 45, 1.6)):
        rnd = random.Random(seed); cf = canvas(W, H)
        for _ in range(n):
            col = rnd.choice([YEL, YEL, WHITE, RED, YEL_L, (60, 60, 66)])
            w_, h_ = rnd.uniform(14, 26) * sz, rnd.uniform(26, 48) * sz
            p = canvas(int(w_) + 4, int(h_) + 4); ImageDraw.Draw(p).rounded_rectangle([2, 2, w_, h_], 3, fill=A(col))
            p = gloss(p, 0.3, 0.5); p = rot(p, rnd.uniform(0, 360))
            cf.alpha_composite(p, (int(rnd.uniform(0, W - 60)), int(rnd.uniform(0, H * 0.75))))
        save(cf, 's07_konfeti_%s.png' % name)
    save(with_shadow(chip('TES DAYA TAHAN GSMARENA', 32, fg=WHITE, bg=(34, 34, 38), border=(90, 90, 96),
                          icon='magnifying_glass_tilted_left_3d', icon_size=52), blur=10, off=(0, 5), opacity=0.5, p=20), 's07_label.png')
    save(with_shadow(chip('RATING 154 JAM', 38, fg=BLK, bg=YEL), blur=10, off=(0, 5), opacity=0.5, p=20), 's07_rating.png')


# ======================================================================================= s08 stereo (uses s04 waves + thumb)
def s08():
    for lab_, name in (('KIRI', 'kiri'), ('KANAN', 'kanan')):
        save(with_shadow(chip(lab_, 30, fg=WHITE, bg=(34, 34, 38), border=(90, 90, 96)), blur=8, off=(0, 4), opacity=0.5, p=16),
             's08_%s.png' % name)


# ======================================================================================= s09 infrared -> AC
def photo_card(path, w, border=14, r=28, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    h = int(w * im.size[1] / float(im.size[0])); im = sharpen(im.resize((w, h), Image.LANCZOS), 1.15).convert('RGBA')
    im.putalpha(rrmask(w, h, r))
    fr = canvas(w + 2 * border, h + 2 * border); ImageDraw.Draw(fr).rounded_rectangle([0, 0, w + 2 * border - 1, h + 2 * border - 1], r + border, fill=A(WHITE))
    fr.alpha_composite(im, (border, border))
    return with_shadow(fr, blur=24, off=(0, 16), opacity=0.55, p=40)


def s09():
    save(photo_card(OLAH + 'ac_split_crop.jpg', 860), 's09_ac.png')
    bw, bh = 1000, 140
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    dist = np.abs(yy - bh / 2.0)
    core = np.clip(1 - dist / 7.0, 0, 1); glo = np.exp(-(dist / 26.0) ** 2) * 0.7
    fade = np.clip(xx / 120.0, 0, 1) * np.clip((bw - xx) / 60.0, 0, 1)
    a = np.zeros((bh, bw, 4), np.float32)
    a[..., 0] = 255; a[..., 1] = 60 + core * 170; a[..., 2] = 50 + core * 150
    a[..., 3] = np.clip(core + glo, 0, 1) * fade * 255
    save(arr2img(a), 's09_sinar.png')
    for k in range(3):
        im = canvas(720, 460); d = ImageDraw.Draw(im)
        for i in range(5):
            y = 70 + i * 80; ph = k * 0.9 + i * 1.3
            pts = [(x, y + 18 * math.sin(x / 70.0 + ph)) for x in range(0, 640, 8)]
            col = (235, 248, 255, 210 - i * 22)
            d.line(pts, fill=col, width=9 - i)
        m = arr2img(lin(720, 460, [(0, (255, 255, 255, 255)), (0.75, (255, 255, 255, 120)), (1, (255, 255, 255, 0))], ang=0))
        im.putalpha(ImageChops.multiply(im.getchannel('A'), m.getchannel('A')))
        save(im.filter(ImageFilter.GaussianBlur(1.2)), 's09_angin_%d.png' % k)
    save(with_shadow(chip('INFRA MERAH', 34, fg=WHITE, bg=RED), blur=10, off=(0, 5), opacity=0.5, p=20), 's09_ir.png')


# ======================================================================================= s10 calendar rewind
BULAN = {'DES': 'DESEMBER', 'JAN': 'JANUARI'}


def kal_page(mon, year, w=600, h=720):
    im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 30, w - 1, h - 1], 34, fill=A(PAPER))
    d.rounded_rectangle([0, 30, w - 1, 230], 34, fill=A(RED)); d.rectangle([0, 160, w - 1, 230], fill=A(RED))
    t = txt(BULAN[mon], 'poppins', 70, WHITE, tracking=4); im.alpha_composite(t, ((w - t.size[0]) // 2, 96))
    y = big_word(str(year), 230, top=(40, 40, 44), bot=(10, 10, 12), tracking=-4)
    im.alpha_composite(y, ((w - y.size[0]) // 2, 330))
    for x in (150, w - 150):
        d.rounded_rectangle([x - 20, 0, x + 20, 80], 18, fill=A((36, 36, 40)))
        d.ellipse([x - 10, 50, x + 10, 70], fill=A((120, 120, 128)))
    return with_shadow(gloss(im, 0.12, 0.35), blur=22, off=(0, 14), opacity=0.55, p=40)


def s10():
    seq = [('DES', 2026), ('JAN', 2026), ('JAN', 2025), ('JAN', 2024), ('JAN', 2023), ('JAN', 2022), ('JAN', 2021)]
    for i, (m, y) in enumerate(seq): save(kal_page(m, y), 's10_kal_%d.png' % i)
    save(with_shadow(chip('DIJUAL DI INDONESIA 26 JAN 2021', 32, fg=BLK, bg=YEL, icon='tear-off_calendar_3d', icon_size=54),
                     blur=10, off=(0, 5), opacity=0.5, p=20), 's10_rilis.png')


# ======================================================================================= s11 slow charging
def battery_h(level, w=760, h=330):
    im = canvas(w + 40, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w, h - 1], 56, fill=A((26, 26, 29)), outline=A(WHITE), width=14)
    d.rounded_rectangle([w + 6, h // 2 - 60, w + 38, h // 2 + 60], 14, fill=A(WHITE))
    fw = int((w - 64) * level / 100.0)
    if fw > 8:
        f_ = arr2img(lin(fw, h - 64, [(0, (120, 236, 140)), (0.5, GREEN), (1, (30, 150, 64))]))
        f_.putalpha(rrmask(fw, h - 64, 30)); im.alpha_composite(f_, (32, 32))
    bolt = canvas(150, 220); db = ImageDraw.Draw(bolt)
    db.polygon([(92, 0), (10, 128), (70, 128), (48, 220), (140, 84), (80, 84), (108, 0)], fill=A(YEL), outline=A(BLK))
    im.alpha_composite(bolt, (w // 2 - 75, (h - 220) // 2))
    t = txt('%d%%' % level, 'poppins', 64, WHITE, stroke=4, stroke_fill=BLK)
    out = canvas(im.size[0], im.size[1] + 100); out.alpha_composite(im, (0, 0))
    out.alpha_composite(t, ((w - t.size[0]) // 2, h + 14))
    return out


def s11():
    for k in range(11): save(with_shadow(battery_h(k * 10), blur=20, off=(0, 12), opacity=0.5, p=30), 's11_bat_%02d.png' % k)
    save(with_shadow(wall_clock(440, dark=True, hands=False), blur=18, off=(0, 12), opacity=0.5, p=30), 's11_jam.png')
    for name, ln, wd in (('j', 0.48, 15), ('m', 0.72, 10)):
        hcv = canvas(500, 500); hand(hcv, 0, 220 * ln / 0.5 * 0.5, wd, WHITE); save(hcv, 's11_jarum_%s.png' % name)
    for i, (lab_, ic) in enumerate([('COLOK', 'electric_plug_3d'), ('MANDI', 'shower_3d'), ('MAKAN', 'fork_and_knife_with_plate_3d'),
                                    ('NONTON FILM', 'clapper_board_3d'), ('BARU PENUH', 'sleeping_face_3d')]):
        save(with_shadow(chip(lab_, 34, fg=BLK if i < 4 else WHITE, bg=YEL if i < 4 else (34, 34, 38)), blur=8, off=(0, 4), opacity=0.5, p=16),
             's11_chip_%d.png' % i)
    save(with_shadow(chip('TES GSMARENA: PENUH 2 JAM 59 MENIT', 30, fg=WHITE, bg=(34, 34, 38), border=(90, 90, 96)),
                     blur=10, off=(0, 5), opacity=0.5, p=20), 's11_info.png')


# ======================================================================================= s12 update ended
def s12():
    rb = Image.open(LOGO + 'android_robot_google_ccby3.png').convert('RGBA'); rb.thumbnail((170, 200), Image.LANCZOS)
    t1 = txt('ANDROID 12', 'poppins', 76, WHITE); t2 = txt('MIUI 14 · PEMBARUAN TERAKHIR', 'bahn', 28, (170, 170, 176), var='SemiBold', tracking=2)
    w = rb.size[0] + max(t1.size[0], t2.size[0]) + 110; h = 250
    im = canvas(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=A((30, 30, 34)), outline=A((86, 86, 92)), width=3)
    im.alpha_composite(rb, (36, (h - rb.size[1]) // 2))
    x = rb.size[0] + 70; im.alpha_composite(t1, (x, 52)); im.alpha_composite(t2, (x, 160))
    save(with_shadow(gloss(im, 0.10, 0.4), blur=18, off=(0, 10), opacity=0.55, p=30), 's12_android.png')
    # headstone
    hw, hh = 520, 660
    st = canvas(hw, hh); d = ImageDraw.Draw(st)
    d.rectangle([0, hw // 2, hw - 1, hh - 1], fill=A((128, 130, 136)))
    d.ellipse([0, 0, hw - 1, hw - 1], fill=A((128, 130, 136)))
    g = arr2img(lin(hw, hh, [(0, (176, 178, 184)), (1, (96, 98, 104))], ang=60)); g = masked(g, st.getchannel('A'))
    st = Image.alpha_composite(st, g)
    for s_, y, sz in (('R.I.P', 170, 92), ('UPDATE', 320, 70), ('2021 - 2024', 440, 52)):
        t = txt(s_, 'poppins', sz, (60, 62, 66)); hl = txt(s_, 'poppins', sz, (205, 207, 212))
        x = (hw - t.size[0]) // 2; st.alpha_composite(hl, (x, y + 3)); st.alpha_composite(t, (x, y))
    base_ = canvas(hw + 120, 70); ImageDraw.Draw(base_).rounded_rectangle([0, 0, hw + 119, 69], 18, fill=A((84, 86, 92)))
    out = canvas(hw + 120, hh + 50); out.alpha_composite(st, (60, 0)); out.alpha_composite(base_, (0, hh - 20))
    save(with_shadow(out, blur=22, off=(0, 14), opacity=0.55, p=40), 's12_nisan.png')
    # TAMAT stamp
    sw, sh = 640, 250
    sp = canvas(sw, sh); d = ImageDraw.Draw(sp)
    d.rounded_rectangle([6, 6, sw - 7, sh - 7], 26, outline=A(RED), width=14)
    d.rounded_rectangle([30, 30, sw - 31, sh - 31], 16, outline=A(RED), width=5)
    t = txt('TAMAT', 'poppins', 150, RED, tracking=10); sp.alpha_composite(t, ((sw - t.size[0]) // 2, (sh - t.size[1]) // 2))
    rnd = np.random.default_rng(5)
    holes = (rnd.random((sh, sw)) > 0.88).astype(np.uint8) * 255
    hm = Image.fromarray(holes, 'L').filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: 255 if v > 90 else 0)
    sp.putalpha(ImageChops.subtract(sp.getchannel('A'), hm))
    save(rot(sp, 12), 's12_stempel.png')


# ======================================================================================= s13 price tags
def barcode(w, h, seed):
    rnd = random.Random(seed); im = canvas(w, h); d = ImageDraw.Draw(im); x = 0
    while x < w:
        bw = rnd.choice([2, 2, 3, 4, 6]); d.rectangle([x, 0, x + bw - 1, h], fill=A(BLK)); x += bw + rnd.choice([2, 3, 4])
    return im


def price_tag(ram, main, small, seed):
    tw, th = 460, 700
    im = canvas(tw, th + 230); d = ImageDraw.Draw(im); y0 = 230
    shape = [(70, y0), (tw - 70, y0), (tw, y0 + 70), (tw, y0 + th), (0, y0 + th), (0, y0 + 70)]
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(shape, fill=255)
    paper = arr2img(lin(im.size[0], im.size[1], [(0, YEL_L), (0.6, YEL), (1, YEL_D)], ang=80)); paper.putalpha(m)
    im = Image.alpha_composite(im, paper); d = ImageDraw.Draw(im)
    d.line(shape + [shape[0]], fill=A(BLK, 90), width=3)
    for y in range(y0 + 120, y0 + th - 30, 22):                 # perforation on both edges
        d.ellipse([12, y, 22, y + 10], fill=(0, 0, 0, 70)); d.ellipse([tw - 22, y, tw - 12, y + 10], fill=(0, 0, 0, 70))
    cx = tw // 2
    d.ellipse([cx - 34, y0 + 36, cx + 34, y0 + 104], fill=A((210, 210, 214)), outline=A((120, 120, 126)), width=6)
    d.ellipse([cx - 16, y0 + 54, cx + 16, y0 + 86], fill=(0, 0, 0, 0))
    hole = Image.new('L', im.size, 0); ImageDraw.Draw(hole).ellipse([cx - 16, y0 + 54, cx + 16, y0 + 86], fill=255)
    im.putalpha(ImageChops.subtract(im.getchannel('A'), hole))
    # string up from the eyelet
    d = ImageDraw.Draw(im)
    pts = [(cx + 12 * math.sin(t / 30.0), y0 + 70 - t) for t in range(0, 300, 6)]
    d.line(pts, fill=A((40, 40, 44)), width=5)
    t = txt('HARGA RILIS', 'bahn', 34, BLK, var='Bold', tracking=6); im.alpha_composite(t, (cx - t.size[0] // 2, y0 + 128))
    rp = txt('Rp', 'poppins', 58, BLK); num_ = txt(main, 'poppins', 150, BLK, tracking=-4); ju = txt('juta', 'poppins', 52, BLK)
    x = cx - (rp.size[0] + num_.size[0] + 8) // 2; yy = y0 + 200
    im.alpha_composite(rp, (x, yy + 24)); im.alpha_composite(num_, (x + rp.size[0] + 8, yy))
    im.alpha_composite(ju, (cx - ju.size[0] // 2, yy + num_.size[1] + 6))
    d = ImageDraw.Draw(im)
    for x in range(40, tw - 40, 26): d.line([(x, y0 + 470), (x + 14, y0 + 470)], fill=A(BLK, 160), width=4)
    c_ = chip(ram, 36, fg=YEL, bg=BLK, padx=26, pady=10, font='poppins', var=None, tracking=1)
    im.alpha_composite(c_, (cx - c_.size[0] // 2, y0 + 494))
    s_ = txt(small, 'bahn', 26, BLK, var='SemiBold', tracking=1); im.alpha_composite(s_, (cx - s_.size[0] // 2, y0 + 578))
    bc = barcode(220, 50, seed); im.alpha_composite(bc, (cx - 110, y0 + 622))
    return with_shadow(gloss(im, 0.12, 0.35), blur=22, off=(0, 16), opacity=0.55, p=40)


def s13():
    save(price_tag('4/64 GB', '1,9', 'Rp1.899.000 · JAN 2021', 1), 's13_tag_1.png')
    save(price_tag('6/128 GB', '2,3', 'Rp2.299.000 · JAN 2021', 2), 's13_tag_2.png')
    LAYOUT['tag'] = {'pivot_from_top': 40, 'note': 'string top = pivot for the swing (x centre, y 40 px from the top)'}


# ======================================================================================= s14 identity reveal
def s14():
    lg = Image.open(LOGO + 'logo_poco_kuning_pd.png').convert('RGBA'); lg.thumbnail((560, 400), Image.LANCZOS)
    m3 = txt('M3', 'poppins', 250, WHITE, tracking=-6)
    im = canvas(lg.size[0] + m3.size[0] + 50, max(lg.size[1], m3.size[1]))
    im.alpha_composite(lg, (0, (im.size[1] - lg.size[1]) // 2)); im.alpha_composite(m3, (lg.size[0] + 50, (im.size[1] - m3.size[1]) // 2))
    save(with_shadow(im, blur=24, off=(0, 14), opacity=0.6, p=40), 's14_judul.png')
    xl = Image.open(LOGO + 'logo_xiaomi_pd.png').convert('RGBA').resize((76, 76), Image.LANCZOS)
    save(with_shadow(chip('MEREK TURUNAN XIAOMI', 34, fg=WHITE, bg=(30, 30, 34), border=(90, 90, 96), icon=xl, gap=16), blur=10, off=(0, 5),
                     opacity=0.5, p=20), 's14_xiaomi.png')
    for name, src, lab_ in (('dompet', 'dompet', 'DOMPET SELAMAT'), ('ac', 'ac', 'AC NURUT')):
        cw_, ch_ = 470, 560
        im = canvas(cw_, ch_); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, cw_ - 1, ch_ - 1], 40, fill=A((30, 30, 34)), outline=A((86, 86, 92)), width=3)
        if src == 'dompet':
            p = Image.open(OLAH + 'dompet_potong.png').convert('RGBA'); p.thumbnail((260, 380), Image.LANCZOS); p = sharpen(p, 1.2)
        else:
            p = Image.open(OLAH + 'ac_split_crop.jpg').convert('RGB'); p.thumbnail((400, 300), Image.LANCZOS)
            p = p.convert('RGBA'); p.putalpha(rrmask(p.size[0], p.size[1], 22))
        im.alpha_composite(p, ((cw_ - p.size[0]) // 2, 40 + (380 - p.size[1]) // 2))
        ck = emoji('check_mark_button_3d', 120); im.alpha_composite(ck, (cw_ - 140, 20))
        t = txt(lab_, 'poppins', 44, YEL); im.alpha_composite(t, ((cw_ - t.size[0]) // 2, ch_ - 110))
        save(with_shadow(gloss(im, 0.08, 0.4), blur=20, off=(0, 12), opacity=0.55, p=30), 's14_kartu_%s.png' % name)
    bw = 1500; im = canvas(bw, bw); d = ImageDraw.Draw(im); c = bw / 2.0
    for i in range(24):
        a0 = math.radians(i * 15); a1 = math.radians(i * 15 + 7.5)
        d.polygon([(c, c), (c + bw * math.cos(a0), c + bw * math.sin(a0)), (c + bw * math.cos(a1), c + bw * math.sin(a1))], fill=A(YEL, 60))
    fade = arr2img(radial_arr(bw, bw, [(0, (255, 255, 255, 255)), (0.7, (255, 255, 255, 90)), (1, (255, 255, 255, 0))]))
    im.putalpha(ImageChops.multiply(im.getchannel('A'), fade.getchannel('A')))
    save(im, 's14_sinar.png')


# ======================================================================================= s15 VHS rewind
def rewind_label(col):
    """two drawn rewind triangles + REWIND (the triangle glyph is missing from Consolas)"""
    t = txt('REWIND', 'consolas_b', 74, col); h = t.size[1]; tw = int(h * 0.7); gap = 4
    im = canvas(2 * tw + gap + 24 + t.size[0], h); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * (tw + gap)
        d.polygon([(x0, h / 2.0), (x0 + tw, 0), (x0 + tw, h - 1)], fill=A(col))
    im.alpha_composite(t, (2 * tw + gap + 24, 0))
    return im


def s15():
    osd = canvas(W, H); d = ImageDraw.Draw(osd)
    for dx, col in ((-4, (255, 40, 60, 160)), (4, (40, 220, 255, 160)), (0, (255, 255, 255, 255))):
        t = rewind_label(col[:3]); t.putalpha(t.getchannel('A').point(lambda v, a=col[3]: v * a // 255))
        osd.alpha_composite(t, (70 + dx, 110))
        t = txt('SP  00:00:00', 'consolas_b', 54, col[:3]); t.putalpha(t.getchannel('A').point(lambda v, a=col[3]: v * a // 255))
        osd.alpha_composite(t, (70 + dx, 1740))
    save(osd, 's15_osd.png')
    sc = np.zeros((H, W, 4), np.float32); sc[1::4, :, 3] = 46; sc[2::4, :, 3] = 22
    save(arr2img(sc), 's15_garis.png')
    rnd = np.random.default_rng(9)
    for k, (y, hb) in enumerate(((420, 70), (1180, 110), (1600, 60))):
        a = np.zeros((H, W, 4), np.float32)
        band = rnd.random((hb, W)) ** 3
        a[y:y + hb, :, 0:3] = 255; a[y:y + hb, :, 3] = band * 200
        a[y + hb // 2 - 2:y + hb // 2 + 2, :, 3] = 230
        save(arr2img(a).filter(ImageFilter.GaussianBlur(0.8)), 's15_tracking_%d.png' % k)


# ======================================================================================= extra (scene build, 5 Des)
# split captions: the punch word appears on its own word (line 2 later than line 1), same look as the 2-line version
CAPS_SPLIT = {'a01_cap2a': 'YANG KETIGA...', 'a01_cap2b': '*ANEH*', 'a03_cap1a': 'HABIS SEBELUM', 'a03_cap1b': '*MAKAN SIANG*',
              'a09_cap1a': 'INFRA MERAH =', 'a09_cap1b': '*REMOTE AC*', 'a12_cap1a': 'TAMAT DI', 'a12_cap1b': '*ANDROID 12*'}


def note_glyph(h, col):
    """eighth note drawn with shapes (Poppins has no music glyph)"""
    im = canvas(int(h * 0.75), h); d = ImageDraw.Draw(im)
    hw = h * 0.36; hh = h * 0.27; x0 = h * 0.04; y0 = h - hh - 2
    d.ellipse([x0, y0, x0 + hw, y0 + hh], fill=A(col))
    sx = x0 + hw - h * 0.05
    d.rectangle([sx, h * 0.08, sx + h * 0.07, y0 + hh * 0.5], fill=A(col))
    d.polygon([(sx, h * 0.08), (sx + h * 0.34, h * 0.30), (sx + h * 0.30, h * 0.42), (sx + h * 0.06, h * 0.26)], fill=A(col))
    return im


def lyric_line(text, col, note_left=False, note_right=False, size=86):
    t = txt(text, 'poppins', size, col, stroke=3, stroke_fill=(16, 16, 18))
    n = note_glyph(int(size * 0.95), col)
    w = t.size[0] + (n.size[0] + 18 if note_left else 0) + (n.size[0] + 18 if note_right else 0)
    im = canvas(w, max(t.size[1], n.size[1])); x = 0
    if note_left: im.alpha_composite(n, (0, (im.size[1] - n.size[1]) // 2)); x = n.size[0] + 18
    im.alpha_composite(t, (x, (im.size[1] - t.size[1]) // 2))
    if note_right: im.alpha_composite(n, (x + t.size[0] + 18, (im.size[1] - n.size[1]) // 2))
    return with_shadow(im, blur=14, off=(0, 8), opacity=0.7, p=30)


def game_land(w=1960, h=940):
    """the same platformer as the old phone's game, laid out for a wide 1960x940 screen"""
    im = arr2img(lin(w, h, [(0, (104, 196, 255)), (1, (196, 236, 255))]))
    d = ImageDraw.Draw(im)
    for cx, cy, sc in ((300, 170, 2.0), (980, 120, 1.6), (1560, 210, 2.2)):
        for dx, dy, r in ((0, 0, 34), (36, -12, 40), (76, 0, 32)):
            d.ellipse([cx + dx * sc - r * sc, cy + dy * sc - r * sc, cx + dx * sc + r * sc, cy + dy * sc + r * sc], fill=(255, 255, 255, 235))
    gy = 760
    d.rectangle([0, gy, w, h], fill=A((120, 72, 40)))
    for x in range(0, w, 96):
        d.rectangle([x, gy, x + 95, gy + 48], fill=A((86, 190, 70))); d.line([(x, gy + 48), (x, h)], fill=A((100, 60, 34)), width=4)
    d.rectangle([1100, gy - 170, 1360, gy], fill=A((86, 190, 70))); d.rectangle([1100, gy - 122, 1360, gy], fill=A((120, 72, 40)))
    for x in (720, 840, 960, 1560, 1680):
        d.ellipse([x - 34, 480, x + 34, 548], fill=A(YEL), outline=A(YEL_D), width=8)
    d.rounded_rectangle([420, gy - 170, 570, gy], 28, fill=A(YEL), outline=A(BLK), width=10)
    d.ellipse([498, gy - 136, 526, gy - 108], fill=A(BLK)); d.ellipse([532, gy - 136, 556, gy - 108], fill=A(BLK))
    t = txt('SKOR 2560', 'poppins', 72, WHITE, stroke=6, stroke_fill=BLK); im.alpha_composite(t, (60, 40))
    return im


def extra():
    for fn, t in CAPS_SPLIT.items():
        save(caption(t), fn + '.png')
    # landscape game on the POCO screen (scene 08), drawn at 1960x940 and turned so the phone lies with its top to the
    # LEFT (rot Z +90 in Fusion); rounded like the other screens
    scr = game_land().rotate(-90, expand=True)
    m = Image.new('L', scr.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, scr.size[0] - 1, scr.size[1] - 1], 64, fill=255)
    scr.putalpha(ImageChops.multiply(scr.getchannel('A'), m))
    save(scr, 'scr_game.png')
    # karaoke lyric (scene 11, Andra sings it): white base + yellow fill swept left to right in Fusion
    for col, sfx in ((WHITE, 'w'), (YEL, 'y')):
        save(lyric_line('KUTUNGGU KAU...', col, note_left=True), 's11_lirik1_%s.png' % sfx)
        save(lyric_line('SAMPAI PENUUUH', col, note_right=True), 's11_lirik2_%s.png' % sfx)
        save(lyric_line('HU-UUU...', col, note_left=True, note_right=True), 's11_lirik3_%s.png' % sfx)


SECTIONS = ['base', 'caps'] + ['s%02d' % k for k in range(1, 16)] + ['extra']

if __name__ == '__main__':
    todo = sys.argv[1:] or SECTIONS
    lp = T + 'layout_poco.json'
    if os.path.exists(lp): LAYOUT.update(json.load(open(lp)))
    for s in todo:
        fn = globals().get(s)
        if fn is None: continue
        fn(); print('ok', s)
    json.dump(LAYOUT, open(lp, 'w'), indent=1)
