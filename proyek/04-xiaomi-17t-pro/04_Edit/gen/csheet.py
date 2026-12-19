# csheet.py - contact sheet of exported check stills: python csheet.py out.jpg files...
import sys, os
from PIL import Image, ImageDraw
fs = sys.argv[2:]; cw, ch = 270, 480; cols = 6; rows = (len(fs) + cols - 1) // cols
sh = Image.new('RGB', (cols * cw, rows * (ch + 20)), (30, 30, 30)); d = ImageDraw.Draw(sh)
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGB').resize((cw, ch)); x, y = (i % cols) * cw, (i // cols) * (ch + 20)
    sh.paste(im, (x, y)); d.text((x + 4, y + ch + 3), os.path.basename(f), fill=(230, 230, 230))
sh.save(sys.argv[1], quality=88)
