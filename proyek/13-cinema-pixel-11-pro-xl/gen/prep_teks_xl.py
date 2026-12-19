# prep_teks_xl.py - on-screen text for the Pixel 11 Pro XL shot: "Google" (light, spaced), "Pixel 11 Pro XL" (semibold),
# colour chips (dot + name) laid out as one centred row. Soft dark shadow baked in for legibility on the warm backdrop.
#   python prep_teks_xl.py  -> 04_Edit/tex/judul_*.png, chipx_*.png, gen/chipx.json (chip centre x in px)
import json, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

G = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(os.path.dirname(G), 'tex')
FONT = os.path.join(os.path.dirname(os.path.dirname(G)), '03_Aset', 'font')
S = 2   # supersample


def f(name, size): return ImageFont.truetype(os.path.join(FONT, name), size * S)


def text_png(txt, font, col, track=0, pad=40, glow=None):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d0.textlength(ch, font=font) for ch in txt]; tw = sum(ws) + track * S * (len(txt) - 1)
    asc, desc = font.getmetrics(); th = asc + desc
    w, h = int(tw + 2 * pad * S), int(th + 2 * pad * S)
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); x = pad * S
    for ch, cw in zip(txt, ws):
        d.text((x, pad * S), ch, font=font, fill=255); x += cw + track * S
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = m.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda v: int(v * 0.55))
    k = Image.new('RGBA', (w, h), (20, 8, 6, 0)); k.putalpha(sh); out = Image.alpha_composite(out, k)
    if glow:
        gl = m.filter(ImageFilter.GaussianBlur(16 * S)).point(lambda v: int(v * glow[3]))
        k = Image.new('RGBA', (w, h), glow[:3] + (0,)); k.putalpha(gl); out = Image.alpha_composite(out, k)
    t = Image.new('RGBA', (w, h), col[:3] + (0,)); t.putalpha(m.point(lambda v: int(v * col[3] / 255))); out = Image.alpha_composite(out, t)
    return out.resize((w // S, h // S), Image.LANCZOS)


def chip(name, col):
    fn = f('Poppins-Medium.ttf', 34); dot, gap, pad = 26 * S, 14 * S, 24 * S
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d0.textlength(name, font=fn)
    asc, desc = fn.getmetrics(); h = asc + desc + 2 * pad; w = int(dot + gap + tw + 2 * pad)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    cy = h // 2
    d.ellipse([pad, cy - dot // 2, pad + dot, cy + dot // 2], fill=255)
    d.text((pad + dot + gap, cy), name, font=fn, fill=255, anchor='lm')
    sh = m.filter(ImageFilter.GaussianBlur(8 * S)).point(lambda v: int(v * 0.6))
    k = Image.new('RGBA', (w, h), (20, 8, 6, 0)); k.putalpha(sh); out = Image.alpha_composite(out, k)
    d2 = ImageDraw.Draw(out)
    d2.ellipse([pad, cy - dot // 2, pad + dot, cy + dot // 2], fill=col + (255,), outline=(255, 255, 255, 215), width=2 * S)
    d2.ellipse([pad + dot * 0.22, cy - dot * 0.30, pad + dot * 0.48, cy - dot * 0.04], fill=(255, 255, 255, 90))   # tiny gloss
    d2.text((pad + dot + gap, cy), name, font=fn, fill=(255, 246, 240, 240), anchor='lm')
    return out.resize((w // S, h // S), Image.LANCZOS), (dot + gap + tw) / S


if __name__ == '__main__':
    text_png('Google', f('Poppins-Regular.ttf', 46), (255, 236, 226, 235), track=6).save(os.path.join(TEX, 'judul_google_xl.png'))
    text_png('Pixel 11 Pro XL', f('Poppins-SemiBold.ttf', 112), (255, 255, 255, 255), glow=(255, 190, 150, 0.35)).save(
        os.path.join(TEX, 'judul_px11xl.png'))
    items = [('canyon', 'Canyon', (232, 140, 120)), ('fog', 'Fog', (204, 216, 208)), ('olive', 'Olive', (132, 138, 108)),
             ('obsidian', 'Obsidian', (46, 48, 50))]
    chips, gap = [], 26
    for k, n, c in items:
        im, cw = chip(n, c); im.save(os.path.join(TEX, 'chipx_%s.png' % k)); chips.append((k, im.width, cw))
    tot = sum(cw for k, w, cw in chips) + gap * (len(chips) - 1); x = 540 - tot / 2; pos = {}
    for k, w, cw in chips:
        pos[k] = x + cw / 2; x += cw + gap
    json.dump(pos, open(os.path.join(G, 'chipx.json'), 'w'))
    print(pos)
