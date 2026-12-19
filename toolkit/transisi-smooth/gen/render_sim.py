"""Approximate preview renderer for the pack (numpy re-implementation of the Fusion graph math).

It evaluates each .setting's expressions with the same Lua evaluator as sim.py, then warps two
synthetic test clips (A, B) the way the Fusion nodes would: Transform (mirror edges + motion blur),
Directional Blur (zoom / centered), Dissolve, soft Blur, RGB split, Flash.
Outputs: <title>.png thumbnails (480x270) + preview grid mp4 + contact sheet jpg.

Usage: python3 render_sim.py <settings_dir> <out_dir>
"""
import glob
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from lupa import LuaRuntime

sys.path.insert(0, os.path.dirname(__file__))
import sim  # noqa: E402

W, H = 180, 320
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


def make_clip(top, bottom, letter, stripes):
    g = np.linspace(0, 1, H)[:, None, None]
    img = (np.array(top)[None, None, :] * (1 - g) + np.array(bottom)[None, None, :] * g) / 255.0
    img = np.repeat(img, W, axis=1)
    im = Image.fromarray((img * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    if stripes:
        for k in range(-H, W + H, 28):
            d.line([(k, 0), (k + H, H)], fill=(255, 255, 255, 60), width=9)
    else:
        for r in range(20, 260, 26):
            d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=(255, 255, 255, 70), width=3)
    for yy in range(24, H, 48):
        for xx in range(18, W, 36):
            d.ellipse([xx - 3, yy - 3, xx + 3, yy + 3], fill=(255, 255, 255, 120))
    f = font(FONT_B, 150)
    bb = d.textbbox((0, 0), letter, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1]), letter, font=f,
           fill=(255, 255, 255, 235))
    d.rectangle([10, H - 46, W - 10, H - 16], fill=(0, 0, 0, 90))
    f2 = font(FONT_M, 15)
    lbl = "Klip " + letter
    bb = d.textbbox((0, 0), lbl, font=f2)
    d.text(((W - (bb[2] - bb[0])) / 2, H - 40), lbl, font=f2, fill=(255, 255, 255, 255))
    return np.asarray(im).astype(np.float32) / 255.0


# pixel grid in Fusion coordinates (Y up)
II, JJ = np.meshgrid(np.arange(W), np.arange(H))
QX = II + 0.5
QY = H - (JJ + 0.5)


def mirror(v, n):
    period = 2 * (n - 1)
    m = np.mod(v, period)
    return np.where(m > n - 1, period - m, m)


def sample(img, col, row):
    col = mirror(col, W)
    row = mirror(row, H)
    c0 = np.floor(col).astype(int)
    r0 = np.floor(row).astype(int)
    c1 = np.minimum(c0 + 1, W - 1)
    r1 = np.minimum(r0 + 1, H - 1)
    fc = (col - c0)[..., None]
    fr = (row - r0)[..., None]
    top = img[r0, c0] * (1 - fc) + img[r0, c1] * fc
    bot = img[r1, c0] * (1 - fc) + img[r1, c1] * fc
    return top * (1 - fr) + bot * fr


def warp(img, center, size, angle):
    cx, cy = center[0] * W, center[1] * H
    th = -math.radians(angle)
    dx, dy = (QX - cx) / size, (QY - cy) / size
    sx = W / 2 + dx * math.cos(th) - dy * math.sin(th)
    sy = H / 2 + dx * math.sin(th) + dy * math.cos(th)
    return sample(img, sx - 0.5, H - sy - 0.5)


def zoom_blur(img, length, n=7):
    if length < 1e-3:
        return img
    acc = np.zeros_like(img)
    for k in range(n):
        f = math.exp(length * (k / (n - 1) - 0.5))
        acc += warp(img, (0.5, 0.5), f, 0)
    return acc / n


def lin_blur(img, length, vertical, n=9):
    if length < 1e-3:
        return img
    acc = np.zeros_like(img)
    for k in range(n):
        off = length * W * (k / (n - 1) - 0.5)
        c = (0.5, 0.5 + off / H) if vertical else (0.5 + off / W, 0.5)
        acc += warp(img, c, 1, 0)
    return acc / n


class Graph:
    def __init__(self, lua, path, nframes):
        text = open(path, encoding="utf-8").read()
        root = lua.globals().parse_setting(text)
        self.group = root["Tools"][root["ActiveTool"]]
        self.ev = lua.globals().make_evaluator(self.group, nframes, True)
        self.has = lambda tn: self.group["Tools"][tn] is not None
        self.n = nframes
        bl = self.group["Tools"]["BlA"]
        self.blur_type = int(bl["Inputs"]["Type"]["Value"])
        self.vertical = self.blur_type != 3 and int(bl["Inputs"]["Angle"]["Value"]) == 90
        self.quality = int(self.group["Tools"]["XfA"]["Inputs"]["Quality"]["Value"])

    def v(self, tn, inp, t):
        return sim.to_py(self.ev(tn, inp, t))

    def clip(self, img, xf, bl, t):
        shutter = self.v(xf, "ShutterAngle", t) / 360.0
        ns = 9 if self.quality > 12 else 7
        acc = np.zeros_like(img)
        for k in range(ns):
            tt = t + shutter * (k / (ns - 1) - 0.5)
            acc += warp(img, self.v(xf, "Center", tt), self.v(xf, "Size", tt), self.v(xf, "Angle", tt))
        out = acc / ns
        length = self.v(bl, "Length", t)
        if self.blur_type == 3:
            return zoom_blur(out, length)
        return lin_blur(out, length, self.vertical)

    def frame(self, A, B, t):
        m = self.v("DisAB", "Mix", t)
        out = 0
        if m < 1:
            out = out + (1 - m) * self.clip(A, "XfA", "BlA", t)
        if m > 0:
            out = out + m * self.clip(B, "XfB", "BlB", t)
        if self.has("SoftBlur"):
            s = self.v("SoftBlur", "XBlurSize", t)
            if s > 0.05:
                sig = 1.25 * s * W / 1920.0
                im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sig))
                out = np.asarray(im).astype(np.float32) / 255.0
        if self.has("XfRed"):
            r = warp(out, (0.5, 0.5), self.v("XfRed", "Size", t), 0)[..., 0]
            b = warp(out, (0.5, 0.5), self.v("XfBlue", "Size", t), 0)[..., 2]
            out = np.stack([r, out[..., 1], b], axis=-1)
        if self.has("Flash"):
            out = out * self.v("Flash", "Gain", t) + self.v("Flash", "Brightness", t)
        return np.clip(out, 0, 1)


def to_img(a):
    return Image.fromarray((a * 255).astype(np.uint8))


def main():
    sdir, odir = sys.argv[1], sys.argv[2]
    os.makedirs(odir, exist_ok=True)
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(sim.LUA)
    A = make_clip((255, 138, 61), (214, 36, 110), "A", False)
    B = make_clip((23, 195, 178), (34, 81, 201), "B", True)
    paths = sorted(glob.glob(os.path.join(sdir, "Edit", "Transitions", "*", "*.setting")))
    order = json.load(open(os.path.join(sdir, "index.json")))
    titles = [o["title"] for o in order]
    paths = sorted(paths, key=lambda p: titles.index(os.path.basename(p)[:-8]))
    N = 20
    hold = 8
    cells = []
    for path in paths:
        title = os.path.basename(path)[:-8]
        g = Graph(lua, path, N)
        frames = [A] * hold + [g.frame(A, B, f) for f in range(N)] + [B] * hold
        cells.append((title, frames))
        # thumbnail: three moments of the transition
        thumb = Image.new("RGB", (480, 270), (21, 22, 26))
        cut = None
        for f in range(N):
            if g.v("DisAB", "Mix", f) >= 0.5:
                cut = f
                break
        picks = [max(1, cut - 3), cut, min(N - 2, cut + 3)]
        cw, ch = 132, 235
        x0 = (480 - 3 * cw - 2 * 14) // 2
        for k, f in enumerate(picks):
            im = to_img(frames[hold + f]).resize((cw, ch), Image.LANCZOS)
            thumb.paste(im, (x0 + k * (cw + 14), (270 - ch) // 2))
        thumb.save(os.path.join(odir, title + ".png"))
        print("rendered", title, "cut at frame", cut)
    # preview grid video: 6 x 3 cells with labels
    cols, rows = 6, 3
    lab = 34
    GW, GH = cols * W, rows * (H + lab)
    vdir = os.path.join(odir, "_frames")
    os.makedirs(vdir, exist_ok=True)
    nf = len(cells[0][1])
    fl = font(FONT_B, 13)
    k = 0
    for loop in range(3):
        for f in range(nf):
            canvas = Image.new("RGB", (GW, GH), (16, 17, 20))
            d = ImageDraw.Draw(canvas)
            for i, (title, frames) in enumerate(cells):
                cx, cy = (i % cols) * W, (i // cols) * (H + lab)
                canvas.paste(to_img(frames[f]), (cx, cy))
                name = "%d. %s" % (i + 1, title.replace("Smooth ", ""))
                bb = d.textbbox((0, 0), name, font=fl)
                d.text((cx + (W - (bb[2] - bb[0])) / 2, cy + H + 9), name, font=fl, fill=(235, 235, 240))
            canvas.save(os.path.join(vdir, "f%04d.png" % k))
            k += 1
    mp4 = os.path.join(odir, "preview_semua_transisi.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(vdir, "f%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", mp4], check=True)
    # contact sheet: 5 moments per transition
    sheet_cols = 5
    sw, sh = 108, 192
    rowh = sh + 26
    sheet = Image.new("RGB", (sheet_cols * (sw + 8) + 170, len(cells) * rowh + 10), (16, 17, 20))
    d = ImageDraw.Draw(sheet)
    fs = font(FONT_B, 14)
    for i, (title, frames) in enumerate(cells):
        y = 6 + i * rowh
        d.text((10, y + sh / 2 - 8), "%d. %s" % (i + 1, title.replace("Smooth ", "")), font=fs, fill=(235, 235, 240))
        for j, f in enumerate(np.linspace(hold + 2, hold + N - 3, sheet_cols).astype(int)):
            sheet.paste(to_img(frames[f]).resize((sw, sh), Image.LANCZOS), (170 + j * (sw + 8), y))
    sheet.save(os.path.join(odir, "contact_sheet.jpg"), quality=88)
    print("preview:", mp4)


if __name__ == "__main__":
    main()
