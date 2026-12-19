import numpy as np, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from collections import deque
SRC='/mnt/user-data/uploads/35ed2194-Screenshot_2026-12-13_201633.png'
OUT='/home/user/xp/ref/'
W,H=1080,1920
F='/usr/share/fonts/opentype/inter/'
def font(n,s): return ImageFont.truetype(F+n,s)
src=Image.open(SRC).convert('RGB')

def cutout(box):
    im=src.crop(box); a=np.asarray(im).astype(int); h,w,_=a.shape
    white=(a.min(2)>232)
    bg=np.zeros((h,w),bool); q=deque()
    for x in range(w):
        for y in (0,h-1):
            if white[y,x] and not bg[y,x]: bg[y,x]=True; q.append((y,x))
    for y in range(h):
        for x in (0,w-1):
            if white[y,x] and not bg[y,x]: bg[y,x]=True; q.append((y,x))
    while q:
        y,x=q.popleft()
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            yy,xx=y+dy,x+dx
            if 0<=yy<h and 0<=xx<w and white[yy,xx] and not bg[yy,xx]:
                bg[yy,xx]=True; q.append((yy,xx))
    al=Image.fromarray(((~bg)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    im=im.convert('RGBA'); im.putalpha(al); return im

def up(im,h):
    w=round(im.width*h/im.height)
    return im.resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,80,2))

def coeffs(dst,srcp):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,srcp):
        A.append([x,y,1,0,0,0,-u*x,-u*y]); B.append(u)
        A.append([0,0,0,x,y,1,-v*x,-v*y]); B.append(v)
    return np.linalg.solve(np.array(A,float),np.array(B,float)).tolist()

def turn(im,ang):
    """fake Y-rotation: ang>0 -> left edge nearer (taller)"""
    w,h=im.size; k=np.radians(abs(ang))
    nw=int(w*np.cos(k)); s=0.10*np.sin(k)*h
    if ang>0: dst=[(0,-s),(nw,s),(nw,h-s),(0,h+s)]
    else: dst=[(0,s),(nw,-s),(nw,h+s),(0,h-s)]
    pad=int(abs(s))+2
    dst=[(x,y+pad) for x,y in dst]
    c=coeffs(dst,[(0,0),(w,0),(w,h),(0,h)])
    return im.transform((nw,h+2*pad),Image.PERSPECTIVE,c,Image.BICUBIC)

def rim(im,col=(255,214,170),side='l',strength=1.0):
    a=np.asarray(im.split()[3]).astype(float)/255
    er=np.asarray(im.split()[3].filter(ImageFilter.MinFilter(5))).astype(float)/255
    edge=np.clip(a-er,0,1)
    h,w=a.shape; xs=np.linspace(1,0,w) if side=='l' else np.linspace(0,1,w)
    edge*=np.clip(xs*1.6-0.3,0,1)[None,:]*strength
    rgb=np.asarray(im.convert('RGB')).astype(float)
    for i in range(3): rgb[...,i]=rgb[...,i]*(1-edge)+col[i]*edge
    o=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).convert('RGBA'); o.putalpha(im.split()[3]); return o

def background(seed=3,floor=1460):
    rnd=random.Random(seed)
    y,x=np.mgrid[0:H,0:W].astype(float)
    base=np.zeros((H,W,3))
    top=np.array([20,6,12]); mid=np.array([62,12,26]); bot=np.array([8,4,7])
    t=y/H
    for i in range(3): base[...,i]=np.where(t<0.5, top[i]+(mid[i]-top[i])*(t/0.5), mid[i]+(bot[i]-mid[i])*((t-0.5)/0.5))
    g=np.exp(-(((x-560)/520)**2+((y-860)/620)**2))
    base+=g[...,None]*np.array([70,22,30])
    img=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).convert('RGBA')
    # bokeh plate (stand-in for Pustaka Footage bokeh clip)
    bk=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(bk)
    for _ in range(55):
        cx=rnd.uniform(-50,W+50); cy=rnd.uniform(-50,floor-150); r=rnd.uniform(18,70)
        c=rnd.choice([(255,190,120),(255,120,110),(230,80,100),(255,225,180)])
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=c+(int(rnd.uniform(20,60)),))
    bk=bk.filter(ImageFilter.GaussianBlur(9)); img=Image.alpha_composite(img,bk)
    # light beam from top-left through haze
    bm=Image.new('L',(W,H),0); ImageDraw.Draw(bm).polygon([(120,-40),(330,-40),(980,floor),(430,floor)],fill=60)
    bm=bm.filter(ImageFilter.GaussianBlur(60))
    beam=Image.new('RGBA',(W,H),(255,215,185,0)); beam.putalpha(bm); img=Image.alpha_composite(img,beam)
    # haze noise
    n=np.random.RandomState(seed).rand(H//24,W//24)
    hz=Image.fromarray((n*255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
    hzl=Image.new('RGBA',(W,H),(255,170,170,0)); hzl.putalpha(hz.point(lambda v:int(v*0.10))); img=Image.alpha_composite(img,hzl)
    # floor (dark glossy pedestal)
    refl=img.crop((0,floor-(H-floor),W,floor)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(14))
    fl=Image.new('RGBA',(W,H),(0,0,0,0)); fl.paste(refl,(0,floor))
    dark=Image.new('RGBA',(W,H),(0,0,0,0)); dd0=ImageDraw.Draw(dark)
    for yy in range(floor,H):
        k=(yy-floor)/(H-floor); dd0.line([(0,yy),(W,yy)],fill=(10,3,6,int(120+110*k)))
    fl=Image.alpha_composite(fl,dark)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle([0,floor,W,H],fill=255); m=m.filter(ImageFilter.GaussianBlur(10))
    img=Image.composite(fl,img,m)
    # soft specular streak on floor
    st=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(st).ellipse([140,floor-8,940,floor+40],fill=(255,190,175,40))
    img=Image.alpha_composite(img,st.filter(ImageFilter.GaussianBlur(18)))
    # dust
    du=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(du)
    for _ in range(140):
        cx=rnd.uniform(0,W); cy=rnd.uniform(0,floor); r=rnd.uniform(1,3)
        dd.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,230,210,int(rnd.uniform(60,160))))
    img=Image.alpha_composite(img,du.filter(ImageFilter.GaussianBlur(0.8)))
    return img

def place(img,ph,cx,bottom,floor=1460,refl=0.30):
    x=int(cx-ph.width/2); y=int(bottom-ph.height)
    # contact shadow
    sh=Image.new('RGBA',img.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([x+10,bottom-14,x+ph.width-10,bottom+14],fill=(0,0,0,170))
    img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(10)))
    if refl>0:
        r=ph.transpose(Image.FLIP_TOP_BOTTOM); a=np.asarray(r.split()[3]).astype(float)
        fade=np.clip(1-np.linspace(0,1,r.height)*2.2,0,1)[:,None]*refl
        r.putalpha(Image.fromarray((a*fade).astype(np.uint8))); r=r.filter(ImageFilter.GaussianBlur(2))
        layer=Image.new('RGBA',img.size,(0,0,0,0)); layer.paste(r,(x,bottom),r); img=Image.alpha_composite(img,layer)
    layer=Image.new('RGBA',img.size,(0,0,0,0)); layer.paste(ph,(x,y),ph)
    # soft glow behind
    gl=Image.new('RGBA',img.size,(0,0,0,0)); gl.paste(Image.new('RGBA',ph.size,(255,120,120,70)),(x,y),ph)
    img=Image.alpha_composite(img,gl.filter(ImageFilter.GaussianBlur(40)))
    return Image.alpha_composite(img,layer)

def text(d,xy,s,f,fill=(255,255,255,255),anchor='la',sp=0):
    if sp:
        x,y=xy; tw=sum(d.textlength(c,font=f)+sp for c in s)-sp
        if anchor[0]=='m': x-=tw/2
        for c in s: d.text((x,y),c,font=f,fill=fill,anchor='l'+anchor[1]); x+=d.textlength(c,font=f)+sp
    else: d.text(xy,s,font=f,fill=fill,anchor=anchor)

def title(img,sub=None):
    t=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(t)
    text(d,(540,330),'XPERIA 1 VIII',font('Inter-ExtraBold.otf',104),anchor='ma',sp=6)
    if sub: text(d,(540,462),sub,font('Inter-Medium.otf',50),fill=(240,200,150,255),anchor='ma',sp=2)
    sh=t.filter(ImageFilter.GaussianBlur(8)); shd=Image.new('RGBA',img.size,(0,0,0,0)); shd.paste((0,0,0,140),(0,0),sh)
    return Image.alpha_composite(Image.alpha_composite(img,shd),t)

def callout(img,anchor,elbow,end,big,small,align='l'):
    t=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(t)
    d.line([anchor,elbow,end],fill=(255,255,255,235),width=3)
    ax,ay=anchor; d.ellipse([ax-9,ay-9,ax+9,ay+9],outline=(255,255,255,255),width=3); d.ellipse([ax-4,ay-4,ax+4,ay+4],fill=(255,255,255,255))
    ex,ey=end; an='l' if align=='l' else 'r'; off=14 if align=='l' else -14
    text(d,(ex+off,ey-4),big,font('Inter-ExtraBold.otf',88),anchor=an+'s')
    text(d,(ex+off,ey+12),small,font('Inter-Medium.otf',46),fill=(235,215,205,255),anchor=an+'t')
    sh=t.filter(ImageFilter.GaussianBlur(6)); shd=Image.new('RGBA',img.size,(0,0,0,0)); shd.paste((0,0,0,150),(0,0),sh)
    return Image.alpha_composite(Image.alpha_composite(img,shd),t)

def vignette(img):
    y,x=np.mgrid[0:H,0:W].astype(float); r=np.sqrt(((x-540)/700)**2+((y-940)/1150)**2)
    v=np.clip((r-0.55)*0.9,0,0.6)
    a=Image.fromarray((v*255).astype(np.uint8)); l=Image.new('RGBA',img.size,(0,0,0,0)); l.putalpha(a)
    return Image.alpha_composite(img,l)

front=cutout((34,53,214,439)); back=cutout((216,53,395,439)); line=cutout((0,500,432,830))

# Frame A: f30 back, turned, callout on module
A=background(1)
ph=rim(turn(up(back,800),22),side='l'); A=place(A,ph,690,1450)
x0=690-ph.width/2; y0=1450-ph.height
A=callout(A,(int(x0+ph.width*0.22),int(y0+ph.height*0.20)),(int(x0-50),int(y0+ph.height*0.20)),(int(x0-70),int(y0+ph.height*0.20)),'48 MP','Tele 70 mm',align='r')
A=vignette(title(A))
# Frame B: f100 front, screen facing
B=background(2)
ph=rim(turn(up(front,810),-14),side='r',col=(255,200,160)); B=place(B,ph,420,1450)
x0=420-ph.width/2; y0=1450-ph.height
B=callout(B,(int(x0+ph.width*0.80),int(y0+ph.height*0.62)),(int(x0+ph.width+30),int(y0+ph.height*0.62)),(int(x0+ph.width+40),int(y0+ph.height*0.62)),'6,5"','OLED 120 Hz')
B=vignette(title(B))
# Frame C: hero lineup, 4 colours
C=background(3)
ph=rim(turn(up(line,700),6),side='l',strength=0.6); C=place(C,ph,540,1300)
t=Image.new('RGBA',C.size,(0,0,0,0)); d=ImageDraw.Draw(t)
x0=540-ph.width/2; names=[('Graphite','Black'),('Iolite','Silver'),('Garnet','Red'),('Native','Gold')]
xs=[0.11,0.33,0.55,0.80]; cols=[(70,70,72),(200,200,214),(140,20,52),(215,188,135)]
for (a,b),fx,c in zip(names,xs,cols):
    cx=x0+ph.width*fx; d.ellipse([cx-12,1330,cx+12,1354],fill=c+(255,),outline=(255,255,255,255),width=2)
    text(d,(cx,1366),a,font('Inter-Bold.otf',38),anchor='ma'); text(d,(cx,1408),b,font('Inter-Bold.otf',38),anchor='ma')
C=Image.alpha_composite(C,t)
C=vignette(title(C,'4 pilihan warna'))
for n,im in (('A',A),('B',B),('C',C)): im.convert('RGB').save(OUT+f'frame_{n}.png')
C.convert('RGB').save(OUT+'referensi_xperia_hero.png')
# storyboard sheet
sh=Image.new('RGB',(3*540+4*24,960+120),(16,12,14)); d=ImageDraw.Draw(sh)
caps=['0:01  belakang + "48 MP"','0:03  layar depan + "6,5 inci"','0:07  4 warna (frame utama)']
for i,im in enumerate((A,B,C)):
    sh.paste(im.convert('RGB').resize((540,960),Image.LANCZOS),(24+i*(540+24),24))
    d.text((24+i*(540+24)+270,1010),caps[i],font=font('Inter-SemiBold.otf',30),fill=(235,235,235),anchor='ma')
sh.save(OUT+'storyboard_xperia.png')
print('ok')
