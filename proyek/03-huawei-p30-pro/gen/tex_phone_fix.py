# tex_phone_fix.py - cleaner HUAWEI wordmark removal on the 1000 px back texture (column-wise interpolation + grain)
import numpy as np, cv2
T = 'D:/Video Kerja/Huawai P30 Pro/tes/tex/'
real = cv2.imread(T + 'phone_back_real.png', cv2.IMREAD_UNCHANGED)
anon = cv2.imread(T + 'phone_back_anon.png', cv2.IMREAD_UNCHANGED)
out = anon.copy()
x0, x1, y0, y1 = 160, 240, 1665, 1965
src = real[..., :3].astype(np.float32)
top = np.median(src[y0 - 28:y0 - 4, x0:x1], axis=0)
bot = np.median(src[y1 + 4:y1 + 28, x0:x1], axis=0)
t = np.linspace(0, 1, y1 - y0)[:, None, None]
fill = top[None] * (1 - t) + bot[None] * t
# grain like the glass around it
hp = src - cv2.GaussianBlur(src, (0, 0), 2.5)
sd = hp[y0:y1, x0 - 60:x0 - 10].std(axis=(0, 1))
rng = np.random.default_rng(7)
n = rng.normal(0, 1, fill.shape[:2])[..., None] * sd[None, None]
n = cv2.GaussianBlur(n.astype(np.float32), (0, 0), 0.6)
fill = fill + n
# feather left/right/top/bottom edges into the original
w = np.ones((y1 - y0, x1 - x0), np.float32)
for k in range(10):
    f = (k + 1) / 11.0
    w[:, k] *= f; w[:, -1 - k] *= f; w[k, :] *= f; w[-1 - k, :] *= f
reg = src[y0:y1, x0:x1]
out[y0:y1, x0:x1, :3] = np.clip(fill * w[..., None] + reg * (1 - w[..., None]), 0, 255).astype(np.uint8)
cv2.imwrite(T + 'phone_back_anon.png', out)
z = np.hstack([real[1550:2000, 80:330, :3], out[1550:2000, 80:330, :3]])
cv2.imwrite('C:/Users/NAMA/AppData/Local/Temp/scratchpad/anon_zoom2.jpg', z)
print('ok')
