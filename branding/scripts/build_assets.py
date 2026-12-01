#!/usr/bin/env python3
"""Build NHIP TIN 24H brand assets with Pillow (logo, backgrounds, icons, frames).
All colours/fonts read from brand.json where possible; defaults match spec.
BẢN NHÁP CHỜ OLIVIA DUYỆT."""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/custom-skills/news-hunter/branding")
NAVY=(11,23,54); BLUE=(22,139,255); RED=(244,47,69); CYAN=(35,210,219); WHITE=(255,255,255)
DARK=(7,15,36)
FB=os.path.expanduser("~/.fonts/BeVietnamPro-Bold.ttf")
FX=os.path.expanduser("~/.fonts/BeVietnamPro-ExtraBold.ttf")
FK=os.path.expanduser("~/.fonts/BeVietnamPro-Black.ttf")
FR=os.path.expanduser("~/.fonts/BeVietnamPro-Regular.ttf")

def font(p,s): return ImageFont.truetype(p,s)
def rr(d,box,r,fill=None,outline=None,w=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def wave(d,x0,y,w,amp,colour,width=6,phase=0.0):
    pts=[]
    for x in range(0,w+1,4):
        pts.append((x0+x, y+amp*math.sin((x/w)*math.pi*2+phase)))
    d.line(pts,fill=colour,width=width,joint="curve")
def vgrad(w,h,c1,c2):
    img=Image.new("RGB",(w,h))
    px=img.load()
    for y in range(h):
        t=y/(h-1)
        c=tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3))
        for x in range(w): px[x,y]=c
    return img

def logo_icon(size=512, bg=None):
    """Rounded square + white N + cyan news wave. Returns RGBA."""
    img=Image.new("RGBA",(size,size),(0,0,0,0)); d=ImageDraw.Draw(img)
    if bg: rr(d,[0,0,size-1,size-1],size*0.22,fill=bg)
    else:
        # blue gradient square simulated with two stacked rounded rects
        rr(d,[0,0,size-1,size-1],size*0.22,fill=BLUE)
        rr(d,[0,size//2,size-1,size-1],size*0.22,fill=(13,90,200))
        rr(d,[0,0,size-1,size-1],size*0.22,outline=CYAN,w=max(4,size//64))
    f=font(FK,int(size*0.52))
    d.text((size/2,size*0.40),"N",font=f,fill=WHITE,anchor="mm")
    wave(d,int(size*0.16),int(size*0.78),int(size*0.68),size*0.045,CYAN,width=max(5,size//48))
    wave(d,int(size*0.16),int(size*0.86),int(size*0.68),size*0.045,(255,255,255,220),width=max(4,size//64),phase=1.2)
    return img

def logo_lockup(width=1600, dark=True):
    """NHỊP TIN + red 24H pill, with icon left. Transparent."""
    icon_s=int(width*0.22)
    icon=logo_icon(icon_s)
    f1=font(FX,int(width*0.115)); f2=font(FK,int(width*0.105))
    tmp=ImageDraw.Draw(Image.new("RGBA",(10,10)))
    w1=tmp.textlength("NHỊP TIN ",font=f1); w2=tmp.textlength("24H",font=f2)
    pill_w=int(w2+width*0.055); h=int(icon_s*1.05)
    img=Image.new("RGBA",(int(icon_s+width*0.03+w1+pill_w),h),(0,0,0,0))
    d=ImageDraw.Draw(img)
    img.alpha_composite(icon,(0,(h-icon_s)//2))
    x=icon_s+int(width*0.03); y=h//2
    txt=WHITE if dark else NAVY
    d.text((x,y),"NHỊP TIN",font=f1,fill=txt,anchor="lm")
    px=int(x+w1)
    rr(d,[px,y-int(width*0.062),px+pill_w,y+int(width*0.062)],int(width*0.028),fill=RED)
    d.text((px+pill_w//2,y),"24H",font=f2,fill=WHITE,anchor="mm")
    return img

def save(img,path):
    img.save(path); print(path, img.size, img.mode)

os.makedirs(f"{BASE}/logo",exist_ok=True)
# main + light + icon + small
save(logo_lockup(1600,True), f"{BASE}/logo/logo_main_dark.png")
save(logo_lockup(1600,False), f"{BASE}/logo/logo_main_light.png")
save(logo_icon(1024), f"{BASE}/logo/logo_icon.png")
save(logo_icon(512), f"{BASE}/logo/logo_icon_512.png")
# horizontal compact (for video top-left, ~640px wide)
save(logo_lockup(640,True), f"{BASE}/logo/logo_horizontal_dark.png")
save(logo_lockup(640,False), f"{BASE}/logo/logo_horizontal_light.png")
# logo on navy / on white check composites
for name,bg in [("logo_on_navy",(11,23,54,255)),("logo_on_white",(255,255,255,255))]:
    dark = name.endswith("navy")
    base=Image.new("RGBA",(1600,500),bg); lg=logo_lockup(1400,dark)
    base.alpha_composite(lg,((1600-lg.width)//2,(500-lg.height)//2))
    save(base.convert("RGB"), f"{BASE}/logo/{name}.jpg")

# ---- backgrounds ----
os.makedirs(f"{BASE}/backgrounds",exist_ok=True)
bg=vgrad(1080,1920,(11,23,54),(10,32,86)).convert("RGBA")
ov=Image.new("RGBA",(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(ov)
# faint grid
for x in range(0,1081,135): d.line([(x,0),(x,1920)],fill=(22,139,255,14),width=1)
for y in range(0,1921,135): d.line([(0,y),(1080,y)],fill=(22,139,255,14),width=1)
# news waves
wave(d,0,420,1080,26,(35,210,219,70),width=5)
wave(d,0,470,1080,26,(22,139,255,60),width=4,phase=0.9)
wave(d,0,1560,1080,30,(35,210,219,55),width=5,phase=2.0)
wave(d,0,1620,1080,30,(244,47,69,45),width=4,phase=0.5)
# dots
for (x,y,r,a) in [(900,200,5,90),(120,700,4,70),(980,1100,5,80),(90,1450,4,60),(950,1750,5,70)]:
    d.ellipse([x-r,y-r,x+r,y+r],fill=(35,210,219,a))
bg.alpha_composite(ov); save(bg.convert("RGB"), f"{BASE}/backgrounds/bg_main_1080x1920.jpg")
bg2=vgrad(1080,1920,(7,15,36),(11,23,54)).convert("RGBA")
bg2.alpha_composite(ov); save(bg2.convert("RGB"), f"{BASE}/backgrounds/bg_dark_1080x1920.jpg")
# plain navy (no waves) for lower-third compositing
save(Image.new("RGB",(1080,1920),NAVY), f"{BASE}/backgrounds/bg_plain_navy_1080x1920.jpg")

# ---- category icons (512, transparent, cyan/blue line style) ----
os.makedirs(f"{BASE}/logo/icons",exist_ok=True)
def icon_canvas():
    img=Image.new("RGBA",(512,512),(0,0,0,0)); return img,ImageDraw.Draw(img)
def save_icon(name,img): save(img,f"{BASE}/logo/icons/icon_{name}.png")
# sports: ball + motion lines
img,d=icon_canvas(); d.ellipse([106,106,406,406],outline=CYAN,width=18)
d.arc([106,106,406,406],200,340,fill=WHITE,width=12); d.arc([106,106,406,406],20,160,fill=WHITE,width=12)
d.line([(60,150),(20,150)],fill=BLUE,width=14); d.line([(60,256),(10,256)],fill=BLUE,width=14); d.line([(60,362),(20,362)],fill=BLUE,width=14)
save_icon("the_thao",img)
# politics: columns building
img,d=icon_canvas(); d.rectangle([96,110,416,150],fill=CYAN); d.polygon([(256,40),(96,110),(416,110)],fill=BLUE)
for x in (120,206,292,378): d.rectangle([x,170, x+34,380],fill=WHITE)
d.rectangle([96,380,416,420],fill=CYAN)
save_icon("chinh_tri",img)
# economy: bars + arrow
img,d=icon_canvas()
for x,h in [(110,150),(200,220),(290,290),(380,360)]:
    d.rectangle([x,430-h,x+56,430],fill=BLUE)
d.rectangle([380,70,436,430],fill=CYAN)
d.line([(90,300),(200,210),(300,240),(440,90)],fill=WHITE,width=16,joint="curve")
d.polygon([(440,90),(400,95),(435,135)],fill=WHITE)
save_icon("kinh_te",img)
# law: scales
img,d=icon_canvas(); d.line([(256,90),(256,400)],fill=WHITE,width=16)
d.line([(110,130),(402,130)],fill=WHITE,width=14)
for cx in (130,382):
    d.line([(cx,130),(cx-55,250)],fill=CYAN,width=10); d.line([(cx,130),(cx+55,250)],fill=CYAN,width=10)
    d.arc([cx-60,220,cx+60,300],0,180,fill=CYAN,width=12)
d.rectangle([196,400,316,430],fill=BLUE)
save_icon("phap_luat",img)
# life: house + heart
img,d=icon_canvas(); d.polygon([(256,80),(90,230),(130,230),(130,420),(382,420),(382,230),(422,230)],outline=WHITE,width=16)
d.polygon([(256,110),(120,225),(392,225)],fill=BLUE)
# heart
d.ellipse([196,270,256,330],fill=RED); d.ellipse([256,270,316,330],fill=RED)
d.polygon([(196,310),(316,310),(256,390)],fill=RED)
save_icon("doi_song",img)
# tech: chip
img,d=icon_canvas(); d.rounded_rectangle([130,130,382,382],radius=36,outline=CYAN,width=18)
d.rounded_rectangle([200,200,312,312],radius=16,fill=BLUE)
for x in (170,230,290,350):
    d.line([(x,130),(x,80)],fill=WHITE,width=12); d.line([(x,382),(x,432)],fill=WHITE,width=12)
for y in (170,230,290,350):
    d.line([(130,y),(80,y)],fill=WHITE,width=12); d.line([(382,y),(432,y)],fill=WHITE,width=12)
save_icon("cong_nghe",img)

# ---- frames: lower third + TIN NONG badge + thumbnail ----
os.makedirs(f"{BASE}/frames",exist_ok=True)
# lower third 1080x260 transparent: navy bar + red slash + cyan line
img=Image.new("RGBA",(1080,260),(0,0,0,0)); d=ImageDraw.Draw(img)
d.rectangle([0,40,1080,260],fill=(11,23,54,235))
d.polygon([(0,40),(60,40),(30,260),(0,260)],fill=RED)
d.rectangle([0,40,1080,48],fill=CYAN)
save(img,f"{BASE}/frames/lower_third_1080x260.png")
# TIN NONG badge 520x120
img=Image.new("RGBA",(520,120),(0,0,0,0)); d=ImageDraw.Draw(img)
rr(d,[0,0,519,119],28,fill=RED)
f=font(FX,58); d.text((258,58),"🔥 TIN NÓNG",font=f,fill=WHITE,anchor="mm")
save(img,f"{BASE}/frames/badge_tin_nong_520x120.png")
img2=Image.new("RGBA",(520,120),(0,0,0,0)); d=ImageDraw.Draw(img2)
rr(d,[0,0,519,119],28,fill=RED)
d.text((258,58),"TIN NÓNG",font=font(FX,62),fill=WHITE,anchor="mm")
save(img2,f"{BASE}/frames/badge_tin_nong_textonly_520x120.png")
# thumbnail template 1080x1080 (Facebook feed thumb base): navy bg + wave + logo zone
th=vgrad(1080,1080,(11,23,54),(14,48,110)).convert("RGBA"); d=ImageDraw.Draw(th)
wave(d,0,880,1080,30,(35,210,219,90),width=6); wave(d,0,940,1080,30,(244,47,69,80),width=5,phase=1.0)
lg=logo_lockup(760,True); th.alpha_composite(lg,(40,40))
save(th.convert("RGB"),f"{BASE}/frames/thumbnail_base_1080x1080.jpg")
print("DONE assets")
