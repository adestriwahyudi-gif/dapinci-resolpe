# tex.py - static textures for the Nokia 9 3D test (PIL), written to ../tes/tex
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math, random
A='/mnt/project-files/nokia9/aset_anon/'
O='/mnt/project-files/nokia9/tes/tex/'
# 1 phone back (anon) cropped to alpha bbox
im=Image.open(A+'nokia9_press_hmd_02_anon.png');im=im.crop(im.getchannel('A').getbbox());im=im.resize((900,int(900*im.height/im.width)),Image.LANCZOS);im.save(O+'phone_back.png');print('phone',im.size)
# 2 floor: dark glossy with glowing grid, radial fade
N=2048;f=Image.new('RGBA',(N,N),(4,8,20,255));d=ImageDraw.Draw(f)
for i in range(0,N+1,128):
    d.line((i,0,i,N),fill=(40,90,200,255),width=3);d.line((0,i,N,i),fill=(40,90,200,255),width=3)
f=Image.alpha_composite(f.filter(ImageFilter.GaussianBlur(6)),f)
y,x=np.mgrid[0:N,0:N];r=np.hypot(x-N/2,y-N/2)/(N/2);fade=np.clip(1.15-r,0,1)**1.4
a=np.asarray(f).astype(float);a[...,:3]*=fade[...,None];a[...,3]=255
Image.fromarray(a.astype(np.uint8)).save(O+'floor.png')
# 3 back wall: navy gradient + bokeh
W,H=2048,2048;w=Image.new('RGB',(W,H));d=ImageDraw.Draw(w)
for yy in range(H):
    t=yy/H;d.line((0,yy,W,yy),fill=(int(14*(1-t)+3*t),int(28*(1-t)+6*t),int(66*(1-t)+16*t)))
bk=Image.new('RGBA',(W,H),(0,0,0,0));db=ImageDraw.Draw(bk);random.seed(3)
for k in range(70):
    cx,cy,rr=random.randint(0,W),random.randint(0,int(H*0.8)),random.randint(14,70);c=random.choice([(70,130,255),(120,170,255),(255,200,90)])
    db.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=c+(random.randint(30,90),))
bk=bk.filter(ImageFilter.GaussianBlur(5));w=Image.alpha_composite(w.convert('RGBA'),bk)
g=Image.new('L',(W,H),0);ImageDraw.Draw(g).ellipse((W*0.15,H*0.2,W*0.85,H*0.75),fill=120);g=g.filter(ImageFilter.GaussianBlur(160))
w.paste(Image.new('RGBA',(W,H),(60,110,230,255)),mask=g);w.convert('RGB').save(O+'wall.png')
# 4 ring
R=512;rg=Image.new('RGBA',(R,R),(0,0,0,0));dr=ImageDraw.Draw(rg);dr.ellipse((40,40,R-40,R-40),outline=(255,196,0,255),width=34)
rg=Image.alpha_composite(rg.filter(ImageFilter.GaussianBlur(18)),rg);rg.save(O+'ring.png')
# 5 generic single-camera phone (grey)
pw,ph=900,1850;p=Image.new('RGBA',(pw,ph),(0,0,0,0));m=Image.new('L',(pw,ph),0);ImageDraw.Draw(m).rounded_rectangle((0,0,pw,ph),radius=120,fill=255)
gr=Image.new('RGBA',(pw,ph));dg=ImageDraw.Draw(gr)
for yy in range(ph):
    t=yy/ph;dg.line((0,yy,pw,yy),fill=(int(150-60*t),int(155-60*t),int(165-60*t),255))
p.paste(gr,mask=m);dp=ImageDraw.Draw(p)
dp.rounded_rectangle((60,60,330,330),radius=70,fill=(40,42,48,255));dp.ellipse((110,110,280,280),fill=(10,10,14,255),outline=(120,120,130,255),width=10);dp.ellipse((165,165,200,200),fill=(80,120,200,255))
dp.ellipse((380,150,420,190),fill=(230,230,210,255));p.save(O+'phone_single.png')
# 6 light beam
bw,bh=800,1600;b=Image.new('L',(bw,bh),0);ImageDraw.Draw(b).polygon([(bw*0.42,0),(bw*0.58,0),(bw,bh),(0,bh)],fill=255)
grad=np.linspace(1,0.15,bh)[:,None];ba=(np.asarray(b)*grad*0.5).astype(np.uint8);ba=Image.fromarray(ba).filter(ImageFilter.GaussianBlur(40))
beam=Image.new('RGBA',(bw,bh),(160,200,255,0));beam.putalpha(ba);beam.save(O+'beam.png')
# 7 crown icon for 1-camera phone
cr=Image.new('RGBA',(512,400),(0,0,0,0));dc=ImageDraw.Draw(cr);dc.polygon([(40,360),(472,360),(472,140),(370,240),(256,60),(142,240),(40,140)],fill=(255,196,0,255),outline=(120,80,0,255))
for x0 in (40,256,472): dc.ellipse((x0-30,(140 if x0!=256 else 60)-30,x0+30,(140 if x0!=256 else 60)+30),fill=(255,220,80,255))
cr.save(O+'crown.png');print('ok')
