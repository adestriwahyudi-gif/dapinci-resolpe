# prep_komodo.py - textures for the Komodo Short (Pillow): text cards, cartoon eye parts, doodles, bars, dust.
# Doodles are white hand-drawn strokes with a dark soft edge so they read on bright savanna plates.
import json, math, os, random, re
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

G = os.path.dirname(os.path.abspath(__file__)) + '/'
B = os.path.dirname(G.rstrip('/')) + '/'
TEX = B + 'tex/'
FONT = B + '03_font/Poppins-Black.ttf'
FONTB = B + '03_font/Poppins-ExtraBold.ttf'
os.makedirs(TEX, exist_ok=True)
WHITE = (255, 255, 255, 255); YEL = (255, 206, 31, 255); INK = (17, 17, 20, 255)
CAP_SIZE = 82; CAP_MAXW = 900


def font(sz, f=FONT):
    return ImageFont.truetype(f, sz)


# ------------------------------------------------------------------ text cards
def parse(t):
    """'A *B C* D' -> [(word, keyword?)]"""
    out = []; key = False
    for tok in re.split(r'(\*)', t):
        if tok == '*': key = not key; continue
        for j, w in enumerate(tok.split()):
            if j == 0 and out and not tok[:1].isspace() and re.fullmatch(r'[.,!?:%]+', w):
                out[-1] = (out[-1][0] + w, out[-1][1]); continue     # punctuation glued to the keyword before it
            out.append((w, key))
    return out


def layout(words, f, maxw, extra=0):
    sp = f.getlength(' ') + extra
    lines = [[]]; wcur = 0
    for w, k in words:
        lw = f.getlength(w)
        if lines[-1] and wcur + sp + lw > maxw:
            lines.append([]); wcur = 0
        wcur += (sp if lines[-1] else 0) + lw; lines[-1].append((w, k, lw))
    return lines, sp


def card_png(text, fn, size=CAP_SIZE, maxw=CAP_MAXW, only=None):
    """caption card: white Poppins Black, yellow keywords, thick ink outline + soft shadow.
    only = index set of words to draw (others invisible but keep the layout) for word-by-word pops."""
    words = parse(text)
    while True:          # shrink long cards until they fit in two lines
        f = font(size); st = max(6, size // 9)
        lines, sp = layout(words, f, maxw, 2 * st + 4)
        if len(lines) <= 2 or size <= 60: break
        size -= 4
    lh = int(size * 1.18); pad = 40
    Wc = maxw + 2 * pad; Hc = lh * len(lines) + 2 * pad
    txt = Image.new('L', (Wc, Hc), 0); col = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    dt = ImageDraw.Draw(txt); dc = ImageDraw.Draw(col)
    idx = 0
    for li, ln in enumerate(lines):
        tw = sum(x[2] for x in ln) + sp * (len(ln) - 1)
        x = (Wc - tw) / 2; y = pad + li * lh
        for w, k, lw in ln:
            if only is None or idx in only:
                dt.text((x, y), w, font=f, fill=255)
                dc.text((x, y), w, font=f, fill=YEL if k else WHITE)
            x += lw + sp; idx += 1
    outline = txt.filter(ImageFilter.MaxFilter(2 * st + 1))
    shadow = outline.filter(ImageFilter.GaussianBlur(8))
    img = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    sh = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); sh.putalpha(shadow.point(lambda v: int(v * 0.55)))
    img.alpha_composite(sh, (0, 6))
    ink = Image.new('RGBA', (Wc, Hc), INK); ink.putalpha(outline); img.alpha_composite(ink)
    img.alpha_composite(col)
    img.save(TEX + fn)
    return len(words)


def cards():
    K = json.load(open(G + 'kartu.json', encoding='utf-8'))
    for c in K:
        n = card_png(c['text'], 'kartu_%02d.png' % c['i'])
        if c['i'] == 18:       # GIGIT. TARIK. ROBEK. one word at a time
            for j in range(n): card_png(c['text'], 'kartu_18_%d.png' % j, only={j})


def label_png(text, fn, size=40, color=WHITE, maxw=700):
    card_png(text, fn, size=size, maxw=maxw)


# ------------------------------------------------------------------ cartoon eye (Adalah.67 style: half lid)
def eye():
    D = 220; s = 4; R = D * s
    # sclera: white with soft grey edge + ink outline
    sc = Image.new('RGBA', (R, R), (0, 0, 0, 0)); d = ImageDraw.Draw(sc)
    d.ellipse((6 * s, 6 * s, R - 6 * s, R - 6 * s), fill=INK)
    d.ellipse((13 * s, 13 * s, R - 13 * s, R - 13 * s), fill=(250, 250, 248, 255))
    shade = Image.new('L', (R, R), 0); ds = ImageDraw.Draw(shade)
    for i in range(30):
        a = int(70 * (i / 30.0) ** 2)
        ds.ellipse((13 * s + i * 4, 13 * s + i * 4 + 20, R - 13 * s - i * 2, R - 13 * s - i * 2), outline=None)
    g = Image.new('L', (R, R), 0); dg = ImageDraw.Draw(g)
    dg.ellipse((13 * s, 13 * s, R - 13 * s, R - 13 * s), fill=255)
    inner = g.filter(ImageFilter.GaussianBlur(28 * s // 4))
    edge = ImageChops.subtract(g, inner).point(lambda v: min(255, v * 2))
    grey = Image.new('RGBA', (R, R), (150, 156, 168, 0)); grey.putalpha(edge.point(lambda v: int(v * 0.55)))
    sc.alpha_composite(grey)
    sc.resize((D, D), Image.LANCZOS).save(TEX + 'mata_putih.png')
    # pupil with highlight
    P = 96 * s
    pu = Image.new('RGBA', (P, P), (0, 0, 0, 0)); d = ImageDraw.Draw(pu)
    d.ellipse((0, 0, P - 1, P - 1), fill=(14, 14, 16, 255))
    d.ellipse((int(P * 0.22), int(P * 0.18), int(P * 0.44), int(P * 0.40)), fill=(255, 255, 255, 235))
    d.ellipse((int(P * 0.55), int(P * 0.55), int(P * 0.63), int(P * 0.63)), fill=(255, 255, 255, 150))
    pu.resize((96, 96), Image.LANCZOS).save(TEX + 'mata_pupil.png')
    # flat-bottom lid: grey with a darker rim line, full canvas (shifted down by Merge = closure)
    li = Image.new('RGBA', (R, R), (0, 0, 0, 0)); d = ImageDraw.Draw(li)
    for y in range(R):
        t = y / float(R)
        d.line((0, y, R, y), fill=(int(120 + 40 * t), int(126 + 40 * t), int(136 + 40 * t), 255))
    d.rectangle((0, R - 9 * s, R, R), fill=INK)
    d.line((0, R - 16 * s, R, R - 16 * s), fill=(205, 210, 218, 255), width=3 * s)
    li.resize((D, D), Image.LANCZOS).save(TEX + 'mata_kelopak.png')


# ------------------------------------------------------------------ doodles
def rough(pts, amp=2.5, seed=1):
    r = random.Random(seed)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def stroke_img(Wd, Hd, paths, width=10, color=WHITE, glow=True, fill_shapes=None, s=2):
    """paths: list of point lists (closed if first==last). Returns RGBA with a dark soft halo."""
    big = Image.new('RGBA', (Wd * s, Hd * s), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    m = Image.new('L', (Wd * s, Hd * s), 0); dm = ImageDraw.Draw(m)
    for shp, col in (fill_shapes or []):
        d.polygon([(x * s, y * s) for x, y in shp], fill=col); dm.polygon([(x * s, y * s) for x, y in shp], fill=255)
    for p in paths:
        q = [(x * s, y * s) for x, y in p]
        d.line(q, fill=color, width=width * s, joint='curve'); dm.line(q, fill=255, width=width * s, joint='curve')
        for x, y in (q[0], q[-1]):
            r = width * s / 2.0
            d.ellipse((x - r, y - r, x + r, y + r), fill=color); dm.ellipse((x - r, y - r, x + r, y + r), fill=255)
    out = Image.new('RGBA', (Wd * s, Hd * s), (0, 0, 0, 0))
    if glow:
        halo = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5 * s))
        hl = Image.new('RGBA', out.size, (0, 0, 0, 0)); hl.putalpha(halo.point(lambda v: int(v * 0.6)))
        out.alpha_composite(hl)
    out.alpha_composite(big)
    return out.resize((Wd, Hd), Image.LANCZOS)


def circle_pts(cx, cy, rx, ry, n=60, a0=0.0, turns=1.08):
    return [(cx + rx * math.cos(a0 + 2 * math.pi * turns * i / n), cy + ry * math.sin(a0 + 2 * math.pi * turns * i / n)) for i in range(n + 1)]


def germ(fn, seed, col=(120, 214, 72, 255)):
    """cartoon germ: green blob with bumps, two eyes and a grin"""
    r = random.Random(seed); S = 180
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48; rr = 58 + 9 * math.sin(a * 7 + seed) + r.uniform(-3, 3)
        pts.append((S / 2 + rr * math.cos(a), S / 2 + rr * math.sin(a)))
    im = Image.new('RGBA', (S * 2, S * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    q = [(x * 2, y * 2) for x, y in pts]
    for i in range(8):   # little legs
        a = 2 * math.pi * i / 8 + seed
        x0, y0 = S + 120 * math.cos(a), S + 120 * math.sin(a); x1, y1 = S + 158 * math.cos(a), S + 158 * math.sin(a)
        d.line((x0, y0, x1, y1), fill=INK, width=14); d.ellipse((x1 - 9, y1 - 9, x1 + 9, y1 + 9), fill=col)
    d.polygon(q, fill=INK)
    q2 = [(S + (x - S) * 0.9, S + (y - S) * 0.9) for x, y in q]
    d.polygon(q2, fill=col)
    for ex in (-34, 34):
        d.ellipse((S + ex - 22, S - 40, S + ex + 22, S + 6), fill=(255, 255, 255, 255), outline=INK, width=6)
        d.ellipse((S + ex - 9 + 4, S - 26, S + ex + 9 + 4, S - 8), fill=INK)
    d.arc((S - 42, S - 10, S + 42, S + 48), 15, 165, fill=INK, width=9)
    im.resize((S, S), Image.LANCZOS).save(TEX + fn)


def doodles():
    # arrow pointing down (red-ish white) and generic arrow right
    stroke_img(160, 260, [rough([(80, 20), (80, 230)], 2, 3), rough([(30, 175), (80, 235), (130, 175)], 2, 4)], width=12).save(TEX + 'dd_panah_bawah.png')
    stroke_img(300, 140, [rough([(20, 80), (270, 70)], 2, 5), rough([(215, 25), (275, 70), (215, 118)], 2, 6)], width=11).save(TEX + 'dd_panah_kanan.png')
    # circle (hand-drawn, slightly open)
    stroke_img(420, 420, [rough(circle_pts(210, 210, 175, 165, 70, -1.2, 1.1), 3, 7)], width=10).save(TEX + 'dd_lingkaran.png')
    # scent waves (3 wavy lines)
    paths = []
    for k in range(3):
        y0 = 40 + k * 55
        paths.append(rough([(20 + i * 18, y0 + 14 * math.sin(i * 0.9 + k)) for i in range(22)], 1.2, 10 + k))
    stroke_img(440, 190, paths, width=8).save(TEX + 'dd_aroma.png')
    # slash marks (3 claw lines)
    stroke_img(260, 260, [rough([(40 + k * 60, 30), (90 + k * 60, 230)], 2, 20 + k) for k in range(3)], width=13).save(TEX + 'dd_cakar.png')
    # sweat drop
    sd = Image.new('RGBA', (90, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(sd)
    d.polygon([(45, 4), (82, 80), (45, 126), (8, 80)], fill=INK); d.ellipse((8, 52, 82, 126), fill=INK)
    d.polygon([(45, 16), (72, 80), (45, 116), (18, 80)], fill=(120, 200, 255, 255)); d.ellipse((18, 62, 72, 116), fill=(120, 200, 255, 255))
    d.ellipse((30, 72, 44, 90), fill=(255, 255, 255, 220)); sd.save(TEX + 'dd_keringat.png')
    # big X
    stroke_img(260, 260, [rough([(40, 40), (220, 220)], 3, 30), rough([(220, 40), (40, 220)], 3, 31)], width=22, color=(240, 60, 50, 255)).save(TEX + 'dd_silang.png')
    # blood drop + small cross-out of a clot
    bd = Image.new('RGBA', (200, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(bd)
    d.polygon([(100, 8), (178, 150), (100, 252), (22, 150)], fill=INK); d.ellipse((22, 100, 178, 252), fill=INK)
    d.polygon([(100, 26), (164, 150), (100, 238), (36, 150)], fill=(214, 30, 40, 255)); d.ellipse((36, 112, 164, 238), fill=(214, 30, 40, 255))
    d.ellipse((60, 130, 88, 170), fill=(255, 255, 255, 200)); bd.save(TEX + 'dd_darah.png')
    # clock (face + hands separate)
    ck = stroke_img(300, 300, [rough(circle_pts(150, 150, 120, 120, 64, 0, 1.0), 1.5, 40)], width=14, color=INK,
                    fill_shapes=[(circle_pts(150, 150, 118, 118, 64), (255, 252, 240, 255))])
    d = ImageDraw.Draw(ck)
    for i in range(12):
        a = 2 * math.pi * i / 12; r0, r1 = (90, 104) if i % 3 else (80, 106)
        d.line((150 + r0 * math.cos(a), 150 + r0 * math.sin(a), 150 + r1 * math.cos(a), 150 + r1 * math.sin(a)), fill=INK, width=8)
    d.ellipse((140, 140, 160, 160), fill=(226, 38, 38, 255))
    ck.save(TEX + 'dd_jam.png')
    stroke_img(300, 300, [[(150, 150), (150, 62)]], width=9, color=INK, glow=False).save(TEX + 'dd_jam_jarum_panjang.png')
    stroke_img(300, 300, [[(150, 150), (150, 95)]], width=13, color=(226, 38, 38, 255), glow=False).save(TEX + 'dd_jam_jarum_pendek.png')
    # gland outline (blob) + glow fill, generic shape, scaled onto the jaw in Fusion
    gl = [(40 + 300 * t, 90 + 40 * math.sin(t * math.pi) + 18 * math.sin(t * 9)) for t in [i / 30.0 for i in range(31)]]
    gl2 = [(340 - 300 * t, 90 - 30 * math.sin(t * math.pi)) for t in [i / 30.0 for i in range(31)]]
    shape = gl + gl2
    stroke_img(380, 200, [rough(shape + [shape[0]], 1.5, 50)], width=8,
               fill_shapes=[(shape, (150, 255, 80, 120))]).save(TEX + 'dd_kelenjar.png')
    # tooth inset: big serrated tooth doodle with orange iron edge
    T = Image.new('RGBA', (420, 520), (0, 0, 0, 0))
    edge = []
    for i in range(23):
        t = i / 22.0
        x = 120 + 210 * t ** 1.3; y = 470 - 430 * t
        edge.append((x + (10 if i % 2 else 0), y))
    back = [(330, 40), (300, 160), (280, 300), (270, 470)]
    tooth = [(110, 470)] + edge + back + [(110, 470)]
    t_img = stroke_img(420, 520, [rough(tooth, 1.0, 60)], width=9, fill_shapes=[(tooth, (245, 238, 220, 255))])
    T.alpha_composite(t_img)
    iron = stroke_img(420, 520, [edge], width=14, color=(255, 128, 20, 255), glow=False)
    ig = iron.filter(ImageFilter.GaussianBlur(10))
    T.alpha_composite(ig); T.alpha_composite(iron)
    T.save(TEX + 'dd_gigi_besi.png')
    # 'MITOS' stamp
    st = Image.new('RGBA', (620, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    red = (226, 38, 38, 255)
    d.rounded_rectangle((14, 14, 606, 246), 26, outline=red, width=18)
    f = font(150); tw = f.getlength('MITOS')
    d.text(((620 - tw) / 2, 30), 'MITOS', font=f, fill=red)
    r = random.Random(5); px_ = st.load()
    for _ in range(3500):       # worn stamp texture
        x, y = r.randrange(620), r.randrange(260)
        if px_[x, y][3]: px_[x, y] = (226, 38, 38, r.choice((0, 60, 140)))
    st.rotate(-12, expand=True, resample=Image.BICUBIC).save(TEX + 'cap_mitos.png')
    for k in range(3): germ('dd_kuman_%d.png' % k, k + 3)
    # 'KENYANG' bubble belly outline (ellipse doodle)
    stroke_img(520, 360, [rough(circle_pts(260, 180, 225, 150, 70, 0.4, 1.05), 2.5, 70)], width=10).save(TEX + 'dd_perut.png')
    # thud dust puff
    stroke_img(360, 160, [rough(circle_pts(80 + 100 * k, 100, 46, 34, 24, 0, 1.0), 2, 80 + k) for k in range(3)], width=8).save(TEX + 'dd_debu.png')


# ------------------------------------------------------------------ bars (bite force)
def bars():
    for name, col, txt in (('bar_buaya', (240, 112, 40), '252 N'), ('bar_komodo', (120, 200, 90), '39 N')):
        Wb, Hb = 900, 110
        im = Image.new('RGBA', (Wb, Hb), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 8, Wb - 4, Hb - 8), 46, fill=INK)
        d.rounded_rectangle((12, 16, Wb - 12, Hb - 16), 40, fill=col + (255,))
        d.rounded_rectangle((24, 22, Wb - 24, 46), 14, fill=tuple(min(255, c + 60) for c in col) + (150,))
        im.save(TEX + name + '.png')
    tr = Image.new('RGBA', (900, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(tr)
    d.rounded_rectangle((4, 8, 896, 102), 46, fill=(0, 0, 0, 120), outline=(255, 255, 255, 200), width=5)
    tr.save(TEX + 'bar_jalur.png')


# ------------------------------------------------------------------ atmosphere: dust specks, cloud shadow, ground shadow
def atmos():
    r = random.Random(9)
    for k in range(2):
        im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for _ in range(70 if k == 0 else 35):
            x, y = r.randrange(1080), r.randrange(1920); rr = r.uniform(1.5, 4.5) * (1 + k)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 244, 220, r.randrange(60, 170)))
        im.filter(ImageFilter.GaussianBlur(1.2 + 2 * k)).save(TEX + 'debu_%d.png' % k)
    m = Image.new('L', (1600, 1600), 0); d = ImageDraw.Draw(m)
    for _ in range(14):
        x, y = r.randrange(300, 1300), r.randrange(300, 1300); rr = r.randrange(150, 360)
        d.ellipse((x - rr, y - rr * 0.7, x + rr, y + rr * 0.7), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(120))
    cs = Image.new('RGBA', m.size, (10, 14, 30, 0)); cs.putalpha(m.point(lambda v: int(v * 0.8))); cs.save(TEX + 'awan_bayang.png')
    sh = Image.new('L', (800, 200), 0); ImageDraw.Draw(sh).ellipse((60, 40, 740, 160), fill=255)
    so = Image.new('RGBA', sh.size, (0, 0, 0, 0)); so.putalpha(sh.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.6)))
    so.save(TEX + 'bayangan.png')
    v = Image.new('L', (540, 960), 0); d = ImageDraw.Draw(v)
    for i in range(60):
        a = int(255 * (i / 60.0) ** 2.2)
        d.ellipse((-200 + i * 4, -320 + i * 7, 740 - i * 4, 1280 - i * 7), fill=255 - a)
    vg = Image.new('RGBA', v.size, (0, 0, 0, 0)); vg.putalpha(v.filter(ImageFilter.GaussianBlur(40)).point(lambda x: int(x * 0.55)))
    vg.resize((1080, 1920), Image.LANCZOS).save(TEX + 'vinyet.png')


if __name__ == '__main__':
    import sys
    what = sys.argv[1:] or ['cards', 'eye', 'doodles', 'bars', 'atmos']
    for w in what: globals()[w]()
    print('ok', len(os.listdir(TEX)))
