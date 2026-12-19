# seq_kota.py - frame-accurate skyline footage for adegan 1 (no 23.976->30 fps duplicates: every source frame is one
# output frame, i.e. played 1.25x) + pan smoothed to a quadratic path so the composited moon stays locked to the city.
# Writes tes/seq/kota02/k_0000..k_0111.jpg and tes/seq/kota02_path.json {"x":[a,b,c],"y":[a,b,c]} (pixel shift vs frame 0).
import cv2, glob, json, numpy as np, os, shutil
R = 'D:/Video Kerja/Huawai P30 Pro/tes/seq/'
SRC = R + 'kota02_src/'; OUT = R + 'kota02/'
fr = sorted(glob.glob(SRC + 'k_*.jpg')); n = len(fr)
xs, ys, prev = [0.0], [0.0], None
for p in fr:
    im = cv2.imread(p, 0).astype(np.float32)[100:1000, :]
    if prev is not None:
        (dx, dy), _ = cv2.phaseCorrelate(prev, im); xs.append(xs[-1] + dx); ys.append(ys[-1] + dy)
    prev = im
xs, ys = np.array(xs), np.array(ys); f = np.arange(n)
K = 86                                                             # fit over the visible frames (footage fades out by f80)
cx = np.polyfit(f[:K], xs[:K], 2); cy = np.polyfit(f[:K], ys[:K], 2)
cx[2] -= np.polyval(cx, 0); cy[2] -= np.polyval(cy, 0)          # path starts at 0 on frame 0
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
S = 1.012                                                          # tiny overscan hides the shifted edges
for i, p in enumerate(fr):
    rx, ry = S * (np.polyval(cx, i) - xs[i]), S * (np.polyval(cy, i) - ys[i])   # output path = S * fitted path
    M = np.float32([[S, 0, (1 - S) * 540 + rx], [0, S, (1 - S) * 960 + ry]])
    im = cv2.warpAffine(cv2.imread(p), M, (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(OUT + 'k_%04d.jpg' % i, im, [cv2.IMWRITE_JPEG_QUALITY, 94])
json.dump({'x': list(S * cx), 'y': list(S * cy), 'overscan': S}, open(R + 'kota02_path.json', 'w'))
print('x', S * cx, 'y', S * cy, 'resid max f0-85', np.abs(np.polyval(cx, f[:K]) - xs[:K]).max(), np.abs(np.polyval(cy, f[:K]) - ys[:K]).max())
