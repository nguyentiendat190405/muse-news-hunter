#!/usr/bin/env python3
"""Green-screen keying for Đạt mascot: pure-green background -> transparent PNG.
Soft edge via alpha blur. Also writes a contact sheet for consistency review."""
import os
from PIL import Image, ImageFilter
B=os.path.expanduser("~/workspace/custom-skills/news-hunter/branding/mascot")

def key_image(src, dst):
    im=Image.open(src).convert("RGB")
    px=im.load()
    w,h=im.size
    alpha=Image.new("L",(w,h),255)
    ap=alpha.load()
    for y in range(h):
        for x in range(w):
            r,g,b=px[x,y]
            # green screen: G dominant and bright
            if g>120 and g>r+50 and g>b+50:
                ap[x,y]=0
            elif g>90 and g>r+30 and g>b+30:
                # semi edge: partial
                ap[x,y]=max(0, 255-int((g-max(r,b))*3))
    alpha=alpha.filter(ImageFilter.GaussianBlur(1.2))
    out=Image.new("RGBA",(w,h))
    out.paste(im,(0,0))
    out.putalpha(alpha)
    bbox=out.getbbox()
    if bbox:
        pad=20
        bbox=(max(0,bbox[0]-pad),max(0,bbox[1]-pad),min(w,bbox[2]+pad),min(h,bbox[3]+pad))
        out=out.crop(bbox)
    out.save(dst)
    print(dst, out.size)
    return dst

os.makedirs(f"{B}/reference",exist_ok=True)
jobs=[]
# front already exists as ref_front_raw.webp
jobs.append((f"{B}/reference/ref_front_raw.webp", f"{B}/reference/ref_front.png"))
for n in ["ref_left","ref_right","ref_half","ref_full"]:
    jobs.append((f"{B}/reference/{n}.webp", f"{B}/reference/{n}.png"))
for i in range(1,11):
    names=["chao","tin_nong","bat_ngo","giai_thich","suy_nghi","vui_ve","nghiem_tuc","chi_tieu_de","bang_so_lieu","ket_thuc"]
    n=f"exp{i:02d}_{names[i-1]}"
    jobs.append((f"{B}/expressions/{n}.webp", f"{B}/expressions/{n}.png"))
made=[]
for s,d in jobs:
    if os.path.exists(s): made.append(key_image(s,d))
    else: print("MISSING",s)

# contact sheet: all transparent PNGs on navy, labelled
from PIL import ImageDraw, ImageFont
FX=os.path.expanduser("~/.fonts/BeVietnamPro-Bold.ttf")
cell=340; cols=5; rows=3
sheet=Image.new("RGB",(cols*cell, rows*cell+60),(11,23,54))
dr=ImageDraw.Draw(sheet); f=ImageFont.truetype(FX,28)
for idx,p in enumerate(made):
    im=Image.open(p).convert("RGBA")
    im.thumbnail((cell-20,cell-60))
    x=(idx%cols)*cell; y=(idx//cols)*cell
    sheet.alpha_composite(im,(x+(cell-im.width)//2, y+10))
    dr.text((x+10,y+cell-55),os.path.basename(p),font=f,fill=(35,210,219))
sheet.save(f"{B}/contact_sheet.png")
print("sheet", sheet.size)
