# tx.py - PIL texture helpers shared by the 4-video job: fonts, gradients, rounded masks, soft shadows, rich text with
# *highlight* markup, a 5x7 dot-matrix font, simple line icons. Textures go to 04_Edit/tex (paths from common.py).
import re, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from common import TEX, B, P_ROOT

T = TEX
os.makedirs(T, exist_ok=True)
WF = 'C:/Windows/Fonts/'
UF = 'C:/Users/NAMA/AppData/Local/Microsoft/Windows/Fonts/'
FONTS = {
    'poppins': UF + 'Poppins-Bold.ttf',
    'swiss': WF + 'swiss.ttf', 'swiss_b': WF + 'swissb.ttf', 'swiss_l': WF + 'swissl.ttf', 'swiss_k': WF + 'swissk.ttf',
    'swiss_cb': WF + 'swisscb.ttf', 'swiss_i': WF + 'swissi.ttf',
    'georgia': WF + 'georgia.ttf', 'georgia_b': WF + 'georgiab.ttf', 'georgia_i': WF + 'georgiai.ttf', 'georgia_bi': WF + 'georgiaz.ttf',
    'bahn': WF + 'bahnschrift.ttf',
    'segoe': WF + 'segoeui.ttf', 'segoe_l': WF + 'segoeuil.ttf', 'segoe_sl': WF + 'segoeuisl.ttf', 'segoe_sb': WF + 'seguisb.ttf',
    'segoe_b': WF + 'segoeuib.ttf', 'segoe_bl': WF + 'seguibl.ttf',
    'sf': UF + 'SFPRODISPLAYREGULAR.OTF', 'sf_m': UF + 'SFPRODISPLAYMEDIUM.OTF', 'sf_b': UF + 'SFPRODISPLAYBOLD.OTF',
    'sf_ti': UF + 'SFPRODISPLAYTHINITALIC.OTF', 'sf_li': UF + 'SFPRODISPLAYLIGHTITALIC.OTF',
    'consolas': WF + 'consola.ttf', 'consolas_b': WF + 'consolab.ttf',
    'courier': WF + 'cour.ttf', 'courier_b': WF + 'courbd.ttf',
    'cinzel': UF + 'Cinzel-Regular.otf', 'segsym': WF + 'seguisym.ttf',
}
if os.name != 'nt':   # cloud build: same fonts from 03_Aset/font (Poppins, OFL) + Inter
    _PF = P_ROOT + '03_Aset/font/'; _I = '/usr/share/fonts/opentype/inter/'
    FONTS.update({'poppins': _PF + 'Poppins-Bold.ttf', 'poppins_sb': _PF + 'Poppins-SemiBold.ttf', 'poppins_xb': _PF + 'Poppins-ExtraBold.ttf',
                  'poppins_m': _PF + 'Poppins-Medium.ttf', 'poppins_r': _PF + 'Poppins-Regular.ttf', 'poppins_bl': _PF + 'Poppins-Black.ttf',
                  'segoe': _I + 'Inter-Regular.otf', 'segoe_sb': _I + 'Inter-SemiBold.otf', 'segoe_b': _I + 'Inter-Bold.otf',
                  'segoe_l': _I + 'Inter-Light.otf', 'bahn': _I + 'Inter-Medium.otf'})
else:
    FONTS.update({'poppins_sb': UF + 'Poppins-SemiBold.ttf', 'poppins_xb': UF + 'Poppins-ExtraBold.ttf', 'poppins_m': UF + 'Poppins-Medium.ttf',
                  'poppins_r': UF + 'Poppins-Regular.ttf', 'poppins_bl': UF + 'Poppins-Black.ttf'})
_fc = {}


def F(key, size, var=None):
    """font by key; var = Bahnschrift variation name ('Bold', 'SemiBold Condensed', 'Light SemiCondensed'...)"""
    k = (key, int(size), var)
    if k not in _fc:
        f = ImageFont.truetype(FONTS.get(key, key), int(size))
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _fc[k] = f
    return _fc[k]


def save(img, name):
    img.save(T + name); return img.size


# ---------------- masks / gradients ----------------
def rrmask(w, h, r, box=None):
    m = Image.new('L', (int(w), int(h)), 0)
    ImageDraw.Draw(m).rounded_rectangle(box or [0, 0, int(w) - 1, int(h) - 1], int(r), fill=255)
    return m


def lin(w, h, stops, ang=90):
    """linear gradient RGBA array (h, w, 4) float 0..255; stops [(pos, (r,g,b[,a]))]; ang 90 = top->bottom"""
    yy, xx = np.mgrid[0:int(h), 0:int(w)].astype(np.float32)
    a = math.radians(ang); t = xx * math.cos(a) + yy * math.sin(a)
    t = (t - t.min()) / max(1e-6, (t.max() - t.min()))
    return ramp(t, stops)


def radial_arr(w, h, stops, cx=0.5, cy=0.5, rx=0.5, ry=None):
    yy, xx = np.mgrid[0:int(h), 0:int(w)].astype(np.float32)
    ry = ry or rx * w / float(h)
    t = np.clip(np.hypot((xx / w - cx) / rx, (yy / h - cy) / ry), 0, 1)
    return ramp(t, stops)


def ramp(t, stops):
    st = [(p, tuple(c) + ((255,) if len(c) == 3 else ())) for p, c in stops]
    out = np.zeros(t.shape + (4,), np.float32)
    for ch in range(4):
        out[..., ch] = np.interp(t, [p for p, _ in st], [c[ch] for _, c in st])
    return out


def arr2img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def fill(size, color):
    return Image.new('RGBA', (int(size[0]), int(size[1])), tuple(color) + ((255,) if len(color) == 3 else ()))


def masked(img, mask):
    """img (RGBA) with its alpha multiplied by mask (L)"""
    img = img.copy(); a = ImageChops.multiply(img.getchannel('A'), mask.resize(img.size)); img.putalpha(a); return img


def shadow(mask, blur=20, off=(0, 12), opacity=0.45, color=(0, 0, 0), pad=None):
    """soft shadow RGBA from an L mask (same canvas size)"""
    m = mask.point(lambda v: int(v * opacity))
    sh = Image.new('L', mask.size, 0); sh.paste(m, off)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = fill(mask.size, color); out.putalpha(sh); return out


def glow(img, blur=18, strength=1.0):
    g = img.filter(ImageFilter.GaussianBlur(blur))
    if strength != 1.0:
        a = g.getchannel('A').point(lambda v: min(255, int(v * strength))); g.putalpha(a)
    return Image.alpha_composite(g, img)


def pad(img, p):
    out = Image.new('RGBA', (img.size[0] + 2 * p, img.size[1] + 2 * p), (0, 0, 0, 0)); out.paste(img, (p, p)); return out


def over(*imgs):
    out = imgs[0]
    for im in imgs[1:]: out = Image.alpha_composite(out, im)
    return out


# ---------------- text ----------------
def text_size(s, f, tracking=0):
    d = ImageDraw.Draw(Image.new('L', (4, 4)))
    if not tracking: return d.textlength(s, font=f)
    return sum(d.textlength(ch, font=f) for ch in s) + tracking * max(0, len(s) - 1)


def draw_text(d, xy, s, f, fill_, tracking=0, **kw):
    if not tracking:
        d.text(xy, s, font=f, fill=fill_, **kw); return
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill_, **kw); x += d.textlength(ch, font=f) + tracking


def rich(text, font, size, color=(255, 255, 255), hi=(255, 196, 0), maxw=980, align='center', lh=1.08, tracking=0,
         var=None, hi_font=None, hi_var=None, stroke=0, stroke_fill=None, upper=False):
    """multi-line text with *highlight* words in another colour (and optionally another font). '|' forces a line break.
    Returns an RGBA image tightly fitted (+ 8 px margin). Lines wrap to maxw."""
    if upper: text = text.upper()
    f = F(font, size, var); fh = F(hi_font or font, size, hi_var or var)
    toks = []
    for para in text.split('|'):
        line = []
        hl = False
        for w in para.split():
            mt = re.match(r'^(\*?)(.*?)(\*?)([,.!?;:]*)$', w)
            st, core, en, punct = bool(mt.group(1)), mt.group(2), bool(mt.group(3)), mt.group(4)
            on_ = hl or st
            line.append((core, on_, False))
            if punct: line.append((punct, False if en else on_, True))   # punctuation glued to the word, base colour after a closing *
            if st and not en: hl = True
            if en: hl = False
        toks.append(line)
    sp = text_size(' ', f)
    lines = []
    for para in toks:
        cur, cw = [], 0
        for word, h, glue in para:
            ww = text_size(word, fh if h else f, tracking)
            gap = 0 if (glue or not cur) else sp
            if cur and not glue and cw + gap + ww > maxw:
                lines.append(cur); cur, cw, gap = [], 0, 0
            cur.append((word, h, ww, gap)); cw += gap + ww
        if cur: lines.append(cur)
    asc, desc = f.getmetrics(); L = int((asc + desc) * lh)
    widths = [sum(x[2] + x[3] for x in ln) for ln in lines]
    m = 8 + stroke
    Wc = int(max(widths)) + 2 * m; Hc = L * len(lines) + 2 * m
    im = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        x = m + {'center': (Wc - 2 * m - widths[i]) / 2.0, 'left': 0, 'right': Wc - 2 * m - widths[i]}[align]
        y = m + i * L
        for word, h, ww, gap in ln:
            x += gap
            col = (hi if h else color)
            col = tuple(col) + ((255,) if len(col) == 3 else ())
            kw = {'stroke_width': stroke, 'stroke_fill': stroke_fill} if stroke else {}
            draw_text(d, (x, y), word, fh if h else f, col, tracking, **kw)
            x += ww
    return im


# ---------------- 5x7 dot-matrix font ----------------
DOT5x7 = {
    '0': ['01110', '10001', '10011', '10101', '11001', '10001', '01110'], '1': ['00100', '01100', '00100', '00100', '00100', '00100', '01110'],
    '2': ['01110', '10001', '00001', '00010', '00100', '01000', '11111'], '3': ['11110', '00001', '00001', '01110', '00001', '00001', '11110'],
    '4': ['00010', '00110', '01010', '10010', '11111', '00010', '00010'], '5': ['11111', '10000', '11110', '00001', '00001', '10001', '01110'],
    '6': ['00110', '01000', '10000', '11110', '10001', '10001', '01110'], '7': ['11111', '00001', '00010', '00100', '01000', '01000', '01000'],
    '8': ['01110', '10001', '10001', '01110', '10001', '10001', '01110'], '9': ['01110', '10001', '10001', '01111', '00001', '00010', '01100'],
    'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'], 'B': ['11110', '10001', '10001', '11110', '10001', '10001', '11110'],
    'C': ['01110', '10001', '10000', '10000', '10000', '10001', '01110'], 'D': ['11100', '10010', '10001', '10001', '10001', '10010', '11100'],
    'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'], 'F': ['11111', '10000', '10000', '11110', '10000', '10000', '10000'],
    'G': ['01110', '10001', '10000', '10111', '10001', '10001', '01111'], 'H': ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
    'I': ['01110', '00100', '00100', '00100', '00100', '00100', '01110'], 'J': ['00111', '00010', '00010', '00010', '00010', '10010', '01100'],
    'K': ['10001', '10010', '10100', '11000', '10100', '10010', '10001'], 'L': ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
    'M': ['10001', '11011', '10101', '10101', '10001', '10001', '10001'], 'N': ['10001', '10001', '11001', '10101', '10011', '10001', '10001'],
    'O': ['01110', '10001', '10001', '10001', '10001', '10001', '01110'], 'P': ['11110', '10001', '10001', '11110', '10000', '10000', '10000'],
    'Q': ['01110', '10001', '10001', '10001', '10101', '10010', '01101'], 'R': ['11110', '10001', '10001', '11110', '10100', '10010', '10001'],
    'S': ['01111', '10000', '10000', '01110', '00001', '00001', '11110'], 'T': ['11111', '00100', '00100', '00100', '00100', '00100', '00100'],
    'U': ['10001', '10001', '10001', '10001', '10001', '10001', '01110'], 'V': ['10001', '10001', '10001', '10001', '10001', '01010', '00100'],
    'W': ['10001', '10001', '10001', '10101', '10101', '10101', '01010'], 'X': ['10001', '10001', '01010', '00100', '01010', '10001', '10001'],
    'Y': ['10001', '10001', '01010', '00100', '00100', '00100', '00100'], 'Z': ['11111', '00001', '00010', '00100', '01000', '10000', '11111'],
    '.': ['00000', '00000', '00000', '00000', '00000', '01100', '01100'], ',': ['00000', '00000', '00000', '00000', '01100', '00100', '01000'],
    ':': ['00000', '01100', '01100', '00000', '01100', '01100', '00000'], '-': ['00000', '00000', '00000', '11111', '00000', '00000', '00000'],
    '+': ['00000', '00100', '00100', '11111', '00100', '00100', '00000'], '/': ['00001', '00010', '00010', '00100', '01000', '01000', '10000'],
    '%': ['11001', '11010', '00010', '00100', '01000', '01011', '10011'], '(': ['00010', '00100', '01000', '01000', '01000', '00100', '00010'],
    ')': ['01000', '00100', '00010', '00010', '00010', '00100', '01000'], '?': ['01110', '10001', '00001', '00110', '00100', '00000', '00100'],
    '!': ['00100', '00100', '00100', '00100', '00100', '00000', '00100'], '×': ['00000', '10001', '01010', '00100', '01010', '10001', '00000'],
    '"': ['01010', '01010', '00000', '00000', '00000', '00000', '00000'], "'": ['00100', '00100', '00000', '00000', '00000', '00000', '00000'],
    '$': ['00100', '01111', '10100', '01110', '00101', '11110', '00100'], '#': ['01010', '11111', '01010', '01010', '11111', '01010', '00000'],
    ' ': ['00000'] * 7, '<': ['00010', '00100', '01000', '10000', '01000', '00100', '00010'], '>': ['01000', '00100', '00010', '00001', '00010', '00100', '01000'],
    '°': ['01100', '10010', '10010', '01100', '00000', '00000', '00000'], '=': ['00000', '00000', '11111', '00000', '11111', '00000', '00000'],
}


def dot_text(s, dot=12, gap=5, color=(255, 255, 255), off=None, glow_r=0, char_gap=1, space_w=3):
    """dot-matrix rendering of s (upper case). off = colour of unlit dots (None = transparent)."""
    s = s.upper(); cell = dot + gap
    cols = []
    for ch in s:
        g = DOT5x7.get(ch, DOT5x7['?'])
        if ch == ' ':
            cols += [None] * space_w; continue
        if ch in '.,:\'!':
            g = [r[1:4] for r in g]   # narrow glyphs
        w = len(g[0])
        for x in range(w): cols.append([g[y][x] == '1' for y in range(7)])
        cols += [None] * char_gap
    if cols and cols[-1] is None: cols = cols[:-char_gap]
    Wc = len(cols) * cell + gap; Hc = 7 * cell + gap
    p = glow_r * 2
    im = Image.new('RGBA', (Wc + 2 * p, Hc + 2 * p), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x, col in enumerate(cols):
        for y in range(7):
            lit = col is not None and col[y]
            if not lit and off is None: continue
            x0 = p + gap + x * cell; y0 = p + gap + y * cell
            c = color if lit else off
            d.ellipse([x0, y0, x0 + dot, y0 + dot], fill=tuple(c) + ((255,) if len(c) == 3 else ()))
    if glow_r: im = glow(im, glow_r, 1.3)
    return im


# ---------------- line icons (stroke drawings on a square canvas) ----------------
def icon_canvas(sz=512):
    return Image.new('RGBA', (sz, sz), (0, 0, 0, 0))


def stroke_lines(d, pts, w, col, closed=False):
    if closed: pts = list(pts) + [pts[0]]
    d.line(pts, fill=col, width=w, joint='curve')
    r = w / 2.0
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
