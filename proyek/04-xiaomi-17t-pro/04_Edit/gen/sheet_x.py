# sheet_x.py - contact sheet of textures (check only): python sheet_x.py out.jpg pattern...
import sys, glob, os
from PIL import Image, ImageDraw
T = 'D:/Video Kerja/Xiaomi 17T Pro/04_Edit/tex/'
fs = []
for p in sys.argv[2:]: fs += sorted(glob.glob(T + p))
cell = 300; cols = 6; rows = (len(fs) + cols - 1) // cols
sh = Image.new('RGB', (cols * cell, rows * (cell + 24)), (52, 54, 66)); d = ImageDraw.Draw(sh)
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGBA'); im.thumbnail((cell - 10, cell - 10))
    x, y = (i % cols) * cell, (i // cols) * (cell + 24)
    sh.paste(im, (x + (cell - im.width) // 2, y + (cell - im.height) // 2), im)
    d.text((x + 4, y + cell + 4), os.path.basename(f)[:40], fill=(230, 230, 230))
sh.save(sys.argv[1], quality=85); print(len(fs))
