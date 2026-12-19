# frames.py video.mp4 out.jpg f1 f2 ... -> labelled grid of the given frames (6 per row, 270x480 each)
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
vid, out = sys.argv[1], sys.argv[2]; fr = [int(x) for x in sys.argv[3:]]
w, h = 270, 480
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', vid, '-vf', 'scale=%d:%d' % (w, h), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
n = len(raw) // (w * h * 3); A = np.frombuffer(raw, np.uint8)[:n * w * h * 3].reshape(n, h, w, 3)
cols = 6; rows = (len(fr) + cols - 1) // cols
G = Image.new('RGB', (cols * w, rows * h), (30, 30, 30)); d = ImageDraw.Draw(G)
f = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for i, k in enumerate(fr):
    if k >= n: continue
    G.paste(Image.fromarray(A[k]), ((i % cols) * w, (i // cols) * h))
    d.text(((i % cols) * w + 6, (i // cols) * h + 4), 'f%d' % k, fill=(255, 0, 255), font=f)
G.save(out, quality=88); print('frames in video:', n)
