# prep_a02.py - textures for adegan 2 ("Tahun 2019, ada HP yang kameranya bisa ngintip sampai 50 kali lebih dekat.")
# 3D stage reuses the approved Nokia stage (floor grid, light beam) with a blue-violet night wall.
import shutil, cv2, numpy as np
from PIL import Image
from gfx import *

# stage (Nokia recipe), wall shifted from blue to blue-violet for the Huawei "night mystery" mood
shutil.copy(NOKIA_TEX + 'floor.png', T + 'floor.png')
shutil.copy(NOKIA_TEX + 'beam.png', T + 'beam.png')
shutil.copy(NOKIA_TEX + 'cal_2019.png', T + 'a02_cal2019.png')
w = cv2.imread(NOKIA_TEX + 'wall.png', cv2.IMREAD_UNCHANGED)
bgr = w[..., :3]; hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.int16)
hsv[..., 0] = (hsv[..., 0] + 14) % 180                 # ~ +28 deg hue: blue -> blue-violet
hsv[..., 2] = (hsv[..., 2] * 0.85).astype(np.int16)    # a touch darker
out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
cv2.imwrite(T + 'wall_hw.png', out if w.shape[2] == 3 else np.dstack([out, w[..., 3]]))

rim('phone_rim.png', 'phone_back_anon.png', color=(150, 130, 255), grow=6, blur=12)
ring('ring_y.png', 512, width=0.06)
radial('glow_violet.png', 512, (120, 95, 255), alpha=0.85, power=1.6)
radial('peri_glow.png', 256, (255, 236, 190), alpha=1.0, power=1.4)
badge('badge_red.png', 300)
print(caption([('ada HP yang', 0), ('kameranya', 1)], 'a02_cap1.png'))
print(caption([('bisa ngintip sampai', 0)], 'a02_cap2.png'))
print(caption([('50 KALI', 1), ('lebih dekat', 0)], 'a02_cap3.png'))
