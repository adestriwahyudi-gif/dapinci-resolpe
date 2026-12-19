# tile.py tag -> tes/cek/<tag>_sheet.jpg from the 1-frame mp4s tes/cek/<tag>_fNNN.mp4 (270x480 each, labelled)
import glob, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tes', 'cek'); tag = sys.argv[1]
fs = sorted(glob.glob(os.path.join(D, tag + '_f*.mp4'))); w, h = 270, 480
G = Image.new('RGB', (w * len(fs), h), (30, 30, 30)); d = ImageDraw.Draw(G); f = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for i, p in enumerate(fs):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-frames:v', '1', '-vf', 'scale=%d:%d' % (w, h), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    if len(raw) >= w * h * 3: G.paste(Image.fromarray(np.frombuffer(raw[:w * h * 3], np.uint8).reshape(h, w, 3)), (i * w, 0))
    d.text((i * w + 6, 4), os.path.basename(p)[len(tag) + 1:-4], fill=(255, 0, 255), font=f)
out = os.path.join(D, tag + '_sheet.jpg'); G.save(out, quality=88); print(out, len(fs))
