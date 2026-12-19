# prep_a01.py - static textures + footage frames for scene 1 (hook). Everything static is baked to PNG here so the
# Fusion comp stays slim. Output: tes/tex/a01_*.png, tes/seq/kota02/k_0000.jpg..
import os, glob, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = 'D:/Video Kerja/Huawai P30 Pro/'
T = R + 'tes/tex/'
SEQ = R + 'tes/seq/kota02/'
FONT = 'C:/Users/NAMA/AppData/Local/Microsoft/Windows/Fonts/Poppins-Bold.ttf'
W, H = 1080, 1920
YEL = (255, 196, 0)
os.makedirs(SEQ, exist_ok=True)


def font(sz):
    return ImageFont.truetype(FONT, sz)


# ---------- 1. footage frames (skyline pan) ----------
# SUPERSEDED: seq_kota.py now builds tes/seq/kota02/ (every source frame, smoothed pan) and tes/seq/kota02.mp4, which
# the comp loads (Resolve reads a JPG sequence as one still). This block only runs if the folder is empty.
clip = glob.glob('D:/Video Kerja/Pustaka Footage/Hook/05_kota_timelapse/kota_timelapse_02*.mp4')[0]
if not os.path.exists(SEQ + 'k_0111.jpg'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '2.0', '-i', clip, '-vf', 'fps=30', '-frames:v', '112',
                    '-q:v', '2', '-start_number', '0', SEQ + 'k_%04d.jpg'], check=True)
print('seq', len(glob.glob(SEQ + 'k_*.jpg')))

# ---------- 2. moon (LRO, public domain) cut to a soft disk, slightly warm ----------
m = cv2.imread(R + 'aset/bulan/moon_nearside_lro_nasa_pd.jpg', cv2.IMREAD_GRAYSCALE)
ys, xs = np.where(m > 18)
cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
rad = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2
S = int(rad * 2) + 8
m = cv2.copyMakeBorder(m, S, S, S, S, cv2.BORDER_CONSTANT, value=0)
cx, cy = cx + S, cy + S
crop = m[int(cy - S / 2):int(cy - S / 2) + S, int(cx - S / 2):int(cx - S / 2) + S]
crop = cv2.resize(crop, (1200, 1200), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
yy, xx = np.mgrid[0:1200, 0:1200]
rr = np.hypot(xx - 599.5, yy - 599.5) / (1200 * rad / S)
alpha = np.clip((1.0 - rr) * 140, 0, 1)
lum = np.clip(crop * 1.08, 0, 1) ** 0.95
rgb = np.dstack([lum * 1.0, lum * 0.97, lum * 0.90])
moon = np.dstack([rgb, alpha])
Image.fromarray((moon * 255).astype(np.uint8), 'RGBA').save(T + 'a01_moon.png')
# halo
hs = 600
yy, xx = np.mgrid[0:hs, 0:hs]
r = np.hypot(xx - hs / 2, yy - hs / 2) / (hs / 2)
ha = np.clip(1 - r, 0, 1) ** 2.2 * 0.55
Image.fromarray(np.dstack([np.full((hs, hs), 255), np.full((hs, hs), 246), np.full((hs, hs), 225), ha * 255]).astype(np.uint8), 'RGBA').save(T + 'a01_halo.png')

# ---------- 3. night sky behind the zoom (navy gradient + faint stars) ----------
sky = np.zeros((H, W, 3), np.float32)
t = np.linspace(0, 1, H)[:, None]
sky[..., 0] = 8 + 10 * (1 - t); sky[..., 1] = 12 + 14 * (1 - t); sky[..., 2] = 24 + 26 * (1 - t)
rng = np.random.default_rng(5)
for _ in range(260):
    x, y = rng.integers(0, W), rng.integers(0, H)
    b = rng.uniform(60, 200) * (rng.random() ** 2)
    cv2.circle(sky, (int(x), int(y)), 1, (b, b, b * 1.05), -1)
sky = cv2.GaussianBlur(sky, (0, 0), 0.7)
cv2.imwrite(T + 'a01_sky.png', np.clip(sky[..., ::-1], 0, 255).astype(np.uint8))

# ---------- 4. camera HUD (static): corner brackets, zoom scale, mode strip ----------
hud = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(hud)
x0, y0, x1, y1, L, th = 70, 190, 1010, 1600, 78, 5
wc = (255, 255, 255, 215)
for (ax, ay, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
    d.line([(ax, ay), (ax + sx * L, ay)], fill=wc, width=th)
    d.line([(ax, ay), (ax, ay + sy * L)], fill=wc, width=th)
# zoom scale (log 1..50) under the readout pill
ZX0, ZX1, ZY = 250, 830, 1640
d.line([(ZX0, ZY), (ZX1, ZY)], fill=(255, 255, 255, 150), width=3)
for v in (1, 2, 3, 5, 10, 20, 30, 50):
    x = ZX0 + (ZX1 - ZX0) * math.log(v) / math.log(50)
    big = v in (1, 5, 10, 50)
    d.line([(x, ZY - (16 if big else 9)), (x, ZY + (16 if big else 9))], fill=(255, 255, 255, 220 if big else 140), width=4 if big else 2)
    if big:
        s = '%dx' % v
        f = font(30)
        w = d.textlength(s, font=f)
        d.text((x - w / 2, ZY + 22), s, font=f, fill=(255, 255, 255, 230))
# mode strip
f = font(34)
modes = ['MALAM', 'POTRET', 'FOTO', 'VIDEO', 'PRO']
ws = [d.textlength(s, font=f) for s in modes]
gap = 46
x = W / 2 - (sum(ws[:2]) + gap * 2 + ws[2] / 2)
for s, w in zip(modes, ws):
    d.text((x, 1745), s, font=f, fill=(255, 196, 0, 255) if s == 'FOTO' else (255, 255, 255, 170))
    x += w + gap
hud.save(T + 'a01_hud.png')
print('zoom scale x', ZX0, ZX1, 'y', ZY)

# zoom marker (triangle above the scale)
mk = Image.new('RGBA', (44, 34), (0, 0, 0, 0))
ImageDraw.Draw(mk).polygon([(2, 2), (42, 2), (22, 32)], fill=YEL + (255,))
mk.save(T + 'a01_mark.png')

# readout pill
pl = Image.new('RGBA', (240, 96), (0, 0, 0, 0))
ImageDraw.Draw(pl).rounded_rectangle((2, 2, 238, 94), radius=46, fill=(0, 0, 0, 150), outline=(255, 255, 255, 120), width=3)
pl.save(T + 'a01_pill.png')


# focus square (camera AF brackets)
def focus(col, name):
    s, l, w = 300, 70, 8
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    p = 10
    for (ax, ay, sx, sy) in [(p, p, 1, 1), (s - p, p, -1, 1), (p, s - p, 1, -1), (s - p, s - p, -1, -1)]:
        dd.line([(ax, ay), (ax + sx * l, ay)], fill=col, width=w)
        dd.line([(ax, ay), (ax, ay + sy * l)], fill=col, width=w)
    dd.line([(s / 2 - 14, s / 2), (s / 2 + 14, s / 2)], fill=col, width=3)
    dd.line([(s / 2, s / 2 - 14), (s / 2, s / 2 + 14)], fill=col, width=3)
    glow = im.filter(ImageFilter.GaussianBlur(5))
    out = Image.alpha_composite(glow, im)
    out.save(T + name)


focus((255, 255, 255, 235), 'a01_focus_w.png')
focus(YEL + (255,), 'a01_focus_y.png')

# ---------- 5. night photo (real P30 Pro shot, CC0): bright original + darkened "what the eye sees" ----------
ph = Image.open(R + 'aset/foto_contoh/malam_repolantie_oulu_estormiz_cc0.jpg').convert('RGB')
sc = H / ph.height
ph = ph.resize((int(round(ph.width * sc)), H), Image.LANCZOS)
lx = (ph.width - W) // 2
ph = ph.crop((lx, 0, lx + W, H))
ph.save(T + 'a01_night_bright.png')
a = np.asarray(ph).astype(np.float32) / 255
lin = a ** 2.2 * 0.10                      # ~3.3 stops under
g = lin.mean(axis=2, keepdims=True)
lin = g + (lin - g) * 0.45                 # night vision loses colour
lin = lin * np.array([0.85, 0.95, 1.25])   # blue cast
dark = np.clip(lin, 0, 1) ** (1 / 2.2)
noise = np.random.default_rng(3).normal(0, 0.018, dark.shape[:2])[..., None]
dark = np.clip(dark + noise, 0, 1)
Image.fromarray((dark * 255).astype(np.uint8)).save(T + 'a01_night_dark.png')

# sweep line (glowing vertical edge)
sw = np.zeros((H, 160, 4), np.float32)
xx = np.arange(160) - 79.5
core = np.exp(-(xx / 3.0) ** 2)
glow = np.exp(-(xx / 26.0) ** 2) * 0.55
al = np.clip(core + glow, 0, 1)
sw[..., 0] = 255; sw[..., 1] = 236; sw[..., 2] = 190
sw[..., 3] = al[None, :] * 255
Image.fromarray(sw.astype(np.uint8), 'RGBA').save(T + 'a01_sweep.png')


# ---------- 6. captions (Hormozi 2.0: clean white, one yellow keyword, max 2 lines) ----------
def caption(parts, name, size=92, maxw=960):
    """parts: [(text, keyword_bool)] -> RGBA png, tight box + pad; words wrap to <= 2 lines"""
    f = font(size)
    words = []
    for txt, kw in parts:
        for w in txt.split():
            words.append((w, kw))
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    sp = tmp.textlength(' ', font=f)
    ww = [(w, kw, tmp.textlength(w, font=f)) for w, kw in words]
    full = sum(x[2] for x in ww) + sp * (len(ww) - 1)
    if full <= maxw or len(ww) == 1:
        lines = [ww]
    else:  # balanced 2-line split
        best = None
        for k in range(1, len(ww)):
            a = sum(x[2] for x in ww[:k]) + sp * (k - 1)
            b = sum(x[2] for x in ww[k:]) + sp * (len(ww) - k - 1)
            if best is None or max(a, b) < best[0]:
                best = (max(a, b), k)
        lines = [ww[:best[1]], ww[best[1]:]]
    assert len(lines) <= 2, name
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.02)
    pad = 40
    widths = [sum(x[2] for x in ln) + sp * (len(ln) - 1) for ln in lines]
    Wc = int(max(widths)) + 2 * pad
    Hc = lh * len(lines) + 2 * pad
    im = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    sh = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    d1, d2 = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for li, ln in enumerate(lines):
        x = (Wc - widths[li]) / 2
        y = pad + li * lh
        for w, kw, wl in ln:
            col = YEL if kw else (255, 255, 255)
            d2.text((x + 4, y + 7), w, font=f, fill=(0, 0, 0, 200), stroke_width=7, stroke_fill=(0, 0, 0, 200))
            d1.text((x, y), w, font=f, fill=col + (255,), stroke_width=2, stroke_fill=col + (255,))
            x += wl + sp
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    out = Image.alpha_composite(sh, im)
    out.save(T + name)
    return out.size


caps = [([('HP keluaran', 0), ('2019', 1), ('ini', 0)], 'a01_cap1.png'),
        ([('bisa motret dari', 0)], 'a01_cap2.png'),
        ([('JAUH BANGET', 1)], 'a01_cap3.png'),
        ([('dan bikin', 0), ('malam', 1), ('kelihatan', 0)], 'a01_cap4.png'),
        ([('kayak', 0), ('SORE', 1)], 'a01_cap5.png')]
for parts, nm in caps:
    print(nm, caption(parts, nm, size=110 if nm in ('a01_cap3.png', 'a01_cap5.png') else 92))

# SERIUS. slam
f = font(220)
tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
s = 'SERIUS.'
tw = int(tmp.textlength(s, font=f))
im = Image.new('RGBA', (tw + 120, 360), (0, 0, 0, 0))
sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
ImageDraw.Draw(sh).text((66, 66), s, font=f, fill=(0, 0, 0, 220), stroke_width=10, stroke_fill=(0, 0, 0, 220))
ImageDraw.Draw(im).text((60, 40), s, font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(255, 255, 255, 255))
out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), im)
out.save(T + 'a01_serius.png')
print('serius', out.size)

# glint streak for the dark phone teaser
gl = np.zeros((900, 900, 4), np.float32)
yy, xx = np.mgrid[0:900, 0:900]
dd = np.abs((xx - yy)) / 900.0
gl[..., :3] = 255
gl[..., 3] = np.exp(-(dd / 0.035) ** 2) * 200
Image.fromarray(gl.astype(np.uint8), 'RGBA').save(T + 'a01_glint.png')
print('done')
