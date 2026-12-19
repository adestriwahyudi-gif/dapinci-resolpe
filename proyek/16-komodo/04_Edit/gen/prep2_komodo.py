# prep2_komodo.py - more textures for the Komodo Short: photo plates (JPG, height <= 2400), species / number labels,
# source footnotes, location pin, "?" and "!" marks.
#   python3 prep2_komodo.py [plates] [labels] [marks]
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from prep_komodo import TEX, B, card_png, stroke_img, rough, circle_pts, INK, WHITE, YEL

WEB = os.environ.get('WEB', os.path.dirname(B.rstrip('/')) + '/../web/')
PLATES = ['latar_savana', 'latar_hutan', 'kerbau_kubang', 'kerbau_lumpur', 'komodo_lidah_dekat', 'latar_padar',
          'komodo_mangap', 'komodo_bukit']

LABELS = {   # file: (text, size, maxw)
    'lb_buaya': ('BUAYA', 54, 600), 'lb_komodo': ('KOMODO', 54, 600),
    'lb_252': ('*252 N*', 92, 600), 'lb_39': ('*39 N*', 92, 600),
    'lb_besi': ('*BESI*', 64, 400), 'lb_80': ('*80%*', 150, 700), 'lb_2009': ('*2009*', 110, 600),
    'lb_padar': ('PULAU PADAR', 50, 700), 'lb_tn': ('TN KOMODO, NTT', 44, 700),
    'lb_3400': ('*±3.400*', 120, 800), 'lb_kelenjar': ('KELENJAR BISA', 46, 700),
    'fn_fry': ('Sumber: Fry dkk., PNAS 2009', 30, 900), 'fn_kcl': ("Sumber: King's College London, 2024", 30, 900),
    'fn_uq': ('Sumber: Univ. of Queensland, 2013', 30, 900), 'fn_smith': ('Sumber: Smithsonian National Zoo', 30, 900),
    'fn_btnk': ('Sumber: Balai TN Komodo, 2023', 30, 900),
    'fn_foto': ('Foto: Wikimedia Commons (CC BY / CC BY-SA)', 26, 1000),
}


def plates():
    for n in PLATES:
        p = os.path.join(WEB, n + '.jpg')
        if not os.path.exists(p): print('no plate', n); continue
        im = Image.open(p).convert('RGB')
        if im.height > 2400: im = im.resize((int(im.width * 2400 / im.height), 2400), Image.LANCZOS)
        im.save(TEX + 'p_%s.jpg' % n, quality=90)
        print('plate', n, im.size)


def labels():
    for fn, (t, sz, mw) in LABELS.items():
        card_png(t, fn + '.png', size=sz, maxw=mw)
    # tighten: crop the empty margin of every label so positions are easy to reason about
    for fn in LABELS:
        im = Image.open(TEX + fn + '.png'); bb = im.split()[3].getbbox()
        if bb: im.crop((max(0, bb[0] - 12), max(0, bb[1] - 12), min(im.width, bb[2] + 12), min(im.height, bb[3] + 12))).save(TEX + fn + '.png')
    print('labels', len(LABELS))


def marks():
    for fn, t in (('mk_tanya', '?'), ('mk_seru', '*!*')):
        card_png(t, fn + '.png', size=190, maxw=300)
        im = Image.open(TEX + fn + '.png'); bb = im.split()[3].getbbox(); im.crop(bb).save(TEX + fn + '.png')
    # location pin: red drop with white ring + ink outline + soft halo
    S = 2; Wp, Hp = 170, 230
    im = Image.new('RGBA', (Wp * S, Hp * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, r = Wp * S / 2, 80 * S, 64 * S
    pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in [math.radians(x) for x in range(150, 391, 5)]] + [(cx, Hp * S - 12)]
    d.polygon(pts, fill=INK)
    pts2 = [(cx + (x - cx) * 0.86, cy + (y - cy) * 0.86) for x, y in pts]
    d.polygon(pts2, fill=(228, 52, 44, 255))
    d.ellipse((cx - 24 * S, cy - 24 * S, cx + 24 * S, cy + 24 * S), fill=WHITE, outline=INK, width=5 * S)
    im = im.resize((Wp, Hp), Image.LANCZOS)
    halo = im.split()[3].filter(ImageFilter.GaussianBlur(6))
    out = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0)); h = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0)); h.putalpha(halo.point(lambda v: int(v * 0.5)))
    out.alpha_composite(h, (0, 4)); out.alpha_composite(im); out.save(TEX + 'dd_pin.png')
    # little speed lines (deer running) and a dizzy spiral
    stroke_img(260, 160, [rough([(20, 30 + 50 * i), (200 - 30 * i, 30 + 50 * i)], 2, 20 + i) for i in range(3)], width=9).save(TEX + 'dd_laju.png')
    sp = [(110 + (8 + 7 * a) * math.cos(a), 90 + (8 + 7 * a) * 0.6 * math.sin(a)) for a in [i * 0.25 for i in range(52)]]
    stroke_img(220, 180, [sp], width=8).save(TEX + 'dd_pusing.png')
    # dust puff: union of circles drawn as one white outline (+ soft dark halo), replaces the old 3-ring dd_debu
    Sx = 2; Wd, Hd = 420, 260
    m = Image.new('L', (Wd * Sx, Hd * Sx), 0); dm = ImageDraw.Draw(m)
    for cx, cy, r in ((110, 150, 62), (190, 118, 80), (285, 140, 70), (350, 168, 44), (60, 178, 38), (215, 178, 52)):
        dm.ellipse(((cx - r) * Sx, (cy - r) * Sx, (cx + r) * Sx, (cy + r) * Sx), fill=255)
    ring = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(19)))
    ring = ring.resize((Wd, Hd), Image.LANCZOS)
    fill = m.resize((Wd, Hd), Image.LANCZOS).point(lambda v: int(v * 0.35))
    halo = ring.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.6))
    out = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    for al, col in ((halo, (0, 0, 0)), (fill, (236, 222, 196)), (ring, (255, 255, 255))):
        l = Image.new('RGBA', (Wd, Hd), col + (0,)); l.putalpha(al); out.alpha_composite(l)
    out.save(TEX + 'dd_debu.png')
    print('marks ok')


if __name__ == '__main__':
    for w in (sys.argv[1:] or ['plates', 'labels', 'marks']): globals()[w]()
