# sheet.py - contact sheet of rendered stills: python3 sheet.py out.jpg cols thumb_w img1 img2 ...
import sys
from PIL import Image, ImageDraw

out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
paths = sys.argv[4:]
ims = []
for p in paths:
    im = Image.open(p).convert('RGB')
    th = int(im.height * tw / im.width)
    ims.append((p, im.resize((tw, th), Image.LANCZOS)))
th = max(i.height for _, i in ims)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 30) + 8), (30, 30, 30))
d = ImageDraw.Draw(sheet)
for k, (p, im) in enumerate(ims):
    x = 8 + (k % cols) * (tw + 8)
    y = 8 + (k // cols) * (th + 30)
    sheet.paste(im, (x, y + 22))
    d.text((x, y + 4), p.split('/')[-1][:40], fill=(255, 255, 0))
sheet.save(out, quality=88)
print(out, sheet.size)
