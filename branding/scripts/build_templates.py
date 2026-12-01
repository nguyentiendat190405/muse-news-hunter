#!/usr/bin/env python3
"""Build 6 vertical template overlays (transparent PNG 1080x1920) for NHIP TIN 24H.
Frames only — text is drawn dynamically by render_template.py.
BẢN NHÁP CHỜ OLIVIA DUYỆT."""
import math, os
from PIL import Image, ImageDraw, ImageFont
BASE=os.path.expanduser("~/workspace/custom-skills/news-hunter/branding")
NAVY=(11,23,54); BLUE=(22,139,255); RED=(244,47,69); CYAN=(35,210,219); WHITE=(255,255,255)
FX=os.path.expanduser("~/.fonts/BeVietnamPro-ExtraBold.ttf")
FB=os.path.expanduser("~/.fonts/BeVietnamPro-Bold.ttf")
def F(p,s):
    from PIL import ImageFont; return ImageFont.truetype(p,s)
def rr(d,box,r,fill=None,outline=None,w=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def wave(d,x0,y,w,amp,colour,width=5,phase=0.0):
    pts=[(x0+x, y+amp*math.sin((x/w)*math.pi*2+phase)) for x in range(0,w+1,4)]
    d.line(pts,fill=colour,width=width,joint="curve")
def canvas():
    return Image.new("RGBA",(1080,1920),(0,0,0,0))
def header_band(d, y=150, h=110, label=""):
    rr(d,[60,y,1020,y+h],26,fill=(11,23,54,225),outline=CYAN,w=3)
def badge_tin_nong(d,x,y,scale=1.0):
    w,h=int(420*scale),int(96*scale)
    rr(d,[x,y,x+w,y+h],22,fill=RED)
    d.text((x+w//2,y+h//2),"TIN NÓNG",font=F(FX,int(52*scale)),fill=WHITE,anchor="mm")
def headline_band(d, y=1330, h=330):
    # lower-third headline zone (above 300px caption safe zone: ends 1660)
    d.rectangle([0,y,1080,y+h],fill=(11,23,54,235))
    d.rectangle([0,y,1080,y+8],fill=CYAN)
    d.polygon([(0,y),(70,y),(40,y+h),(0,y+h)],fill=RED)
def news_number(d,x,y,n):
    d.ellipse([x,y,x+110,y+110],fill=BLUE,outline=CYAN,width=4)
    d.text((x+55,y+55),str(n),font=F(FX,58),fill=WHITE,anchor="mm")
def save(img,name):
    p=f"{BASE}/templates/overlays/{name}.png"; img.save(p); print(p, img.size)

os.makedirs(f"{BASE}/templates/overlays",exist_ok=True)
# 01 BREAKING — red flash border + badge top-right + big headline band
img=canvas(); d=ImageDraw.Draw(img)
d.rectangle([0,0,1079,1919],outline=RED,width=14)
# (TIN NÓNG badge is drawn by render_template.py, not in the overlay — avoid double badge)
d.rectangle([60,220,1020,1150],outline=(255,255,255,140),width=4)  # news image frame
headline_band(d,1290,330)
save(img,"01_breaking")
# 02 ROUNDUP — header + 3 numbered cards
img=canvas(); d=ImageDraw.Draw(img)
header_band(d,150,110)
d.text((540,205),"TIN TRONG NGÀY",font=F(FX,56),fill=WHITE,anchor="mm")
for i,y in enumerate([330,790,1250]):
    rr(d,[60,y,1020,y+400],30,fill=(11,23,54,225),outline=(22,139,255,160),w=3)
    news_number(d,90,y+30,i+1)
save(img,"02_roundup")
# 03 EXPLAINER — header + bullet card + mascot zone bottom-right (outside caption zone: y<1620)
img=canvas(); d=ImageDraw.Draw(img)
header_band(d,150,110)
d.text((540,205),"GIẢI THÍCH NHANH",font=F(FX,52),fill=WHITE,anchor="mm")
rr(d,[60,330,1020,1180],30,fill=(11,23,54,225),outline=CYAN,w=3)
for y in (800,920,1040):
    d.ellipse([110,y,150,y+40],fill=CYAN)
d.rectangle([60,1240,1020,1560],outline=(255,255,255,120),width=3)  # visual/diagram zone
save(img,"03_explainer")
# 04 STATISTICS — big number circle top + 3 stat bars
img=canvas(); d=ImageDraw.Draw(img)
header_band(d,150,110)
d.text((540,205),"CON SỐ NỔI BẬT",font=F(FX,52),fill=WHITE,anchor="mm")
d.ellipse([330,330,750,750],outline=CYAN,width=8)
d.ellipse([360,360,720,720],fill=(11,23,54,225),outline=BLUE,width=3)
for i,y in enumerate([830,1010,1190]):
    rr(d,[90,y,990,y+120],24,fill=(11,23,54,225),outline=(22,139,255,160),w=3)
    d.rectangle([90,y,90+180,y+120],fill=BLUE)
save(img,"04_statistics")
# 05 QUOTE — big quote marks + centre quote band
img=canvas(); d=ImageDraw.Draw(img)
d.text((120,300),"“",font=F(FX,420),fill=(35,210,219,120))
rr(d,[80,640,1000,1240],30,fill=(11,23,54,235),outline=CYAN,w=3)
d.line([(540,1240),(540,1420)],fill=CYAN,width=6)
rr(d,[330,1420,750,1540],24,fill=(22,139,255,220))
save(img,"05_quote")
# 06 OUTRO — logo zone top, follow buttons, mascot zone centre
img=canvas(); d=ImageDraw.Draw(img)
wave(d,60,300,960,20,(35,210,219,140),width=5)
rr(d,[140,1220,940,1380],30,fill=RED)
rr(d,[140,1420,940,1580],30,fill=(22,139,255,230),outline=CYAN,w=3)
d.text((540,1300),"THEO DÕI NHỊP TIN 24H",font=F(FX,52),fill=WHITE,anchor="mm")
d.text((540,1500),"Tin nóng mỗi ngày — 2 Reels/ngày",font=F(FB,40),fill=WHITE,anchor="mm")
save(img,"06_outro")
print("DONE overlays")
