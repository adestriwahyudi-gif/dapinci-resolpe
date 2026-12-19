# tex3.py - scene 3 card textures from the Nokia 9 sample photo (press_05, shot on Nokia 9)
from PIL import Image, ImageOps, ImageEnhance
import numpy as np
O='/mnt/project-files/nokia9/tes/tex/'
src=Image.open('/mnt/user-data/uploads/Video Kerja/Nokia 9 Pure View/aset/foto_contoh/nokia9_press_hmd_05.jpg').convert('RGB')
src=ImageOps.fit(src,(552,752),Image.LANCZOS)
def card(im,name):
    c=Image.new('RGB',(600,800),(250,250,248)); c.paste(im,(24,24)); c.save(O+name)
a=np.asarray(src).astype(float)/255
lum=(0.3*a[...,0]+0.59*a[...,1]+0.11*a[...,2])[...,None]
for nm,t in [('card_r.png',(1.0,0.28,0.25)),('card_g.png',(0.3,0.95,0.4)),('card_b.png',(0.3,0.45,1.0))]:
    card(Image.fromarray((np.clip(lum*1.25*np.array(t),0,1)*255).astype(np.uint8)),nm)
g=ImageOps.grayscale(src)
card(ImageEnhance.Contrast(g).enhance(1.6).convert('RGB'),'card_m1.png')
card(ImageEnhance.Contrast(g).enhance(1.2).convert('RGB'),'card_m2.png')
card(ImageEnhance.Color(ImageEnhance.Contrast(src).enhance(1.08)).enhance(1.15),'card_final.png')
print('ok')
