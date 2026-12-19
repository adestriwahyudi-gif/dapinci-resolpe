from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
O='/mnt/project-files/nokia9/tes/tex/'
F='/usr/share/fonts/opentype/inter/Inter-Black.otf'
# numbered red badges
for n in range(1,6):
    S=256;im=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(im)
    d.ellipse((14,14,S-14,S-14),fill=(225,25,35,255),outline=(255,255,255,255),width=12)
    d.text((S/2,S/2+4),str(n),font=ImageFont.truetype(F,150),fill='white',anchor='mm')
    sh=Image.new('RGBA',(S,S),(0,0,0,0));ImageDraw.Draw(sh).ellipse((20,26,S-8,S-2),fill=(0,0,0,140));sh=sh.filter(ImageFilter.GaussianBlur(8))
    Image.alpha_composite(sh,im).save(O+f'num{n}.png')
# nicer crown: gradient gold, jewels, highlight, glow
W,H=1024,800
m=Image.new('L',(W,H),0);dm=ImageDraw.Draw(m)
pts=[(110,640),(914,640),(960,250),(740,430),(512,140),(284,430),(64,250)]
dm.polygon(pts,fill=255);dm.rounded_rectangle((100,600,924,720),radius=30,fill=255)
y=np.linspace(0,1,H)[:,None]
gold=np.zeros((H,W,4));gold[...,0]=255*(1.0-0.25*y);gold[...,1]=255*(0.86-0.40*y);gold[...,2]=255*(0.35-0.30*y);gold[...,3]=np.asarray(m)
cr=Image.fromarray(gold.clip(0,255).astype(np.uint8),'RGBA')
d=ImageDraw.Draw(cr)
d.polygon(pts,outline=(120,70,0,255),width=10);d.rounded_rectangle((100,600,924,720),radius=30,outline=(120,70,0,255),width=10)
for cx,cy in [(64,250),(284,430),(512,140),(740,430),(960,250)]:
    d.ellipse((cx-46,cy-46,cx+46,cy+46),fill=(255,226,110,255),outline=(120,70,0,255),width=8)
for cx,col in [(250,(220,30,40)),(512,(40,120,230)),(774,(30,170,90))]:
    d.ellipse((cx-48,612,cx+48,708),fill=col+(255,),outline=(255,240,180,255),width=8);d.ellipse((cx-28,628,cx-6,650),fill=(255,255,255,200))
hl=Image.new('L',(W,H),0);ImageDraw.Draw(hl).polygon([(150,600),(260,600),(420,300),(380,280)],fill=110);hl=hl.filter(ImageFilter.GaussianBlur(14))
cr.paste(Image.new('RGBA',(W,H),(255,255,230,255)),mask=Image.fromarray((np.asarray(hl)*(np.asarray(m)>0)).astype(np.uint8)))
glow=Image.new('RGBA',(W+200,H+200),(0,0,0,0));g=cr.getchannel('A').filter(ImageFilter.GaussianBlur(30))
gl=Image.new('RGBA',(W,H),(255,200,60,0));gl.putalpha(g.point(lambda v:int(v*0.6)));glow.paste(gl,(100,100),gl)
glow.alpha_composite(cr,(100,100));glow.save(O+'crown.png');print('ok')
