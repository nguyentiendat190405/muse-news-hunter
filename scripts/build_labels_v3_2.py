#!/usr/bin/env python3
"""build_labels_v3_2.py — V3.2 label assets for NHIP TIN 24H (15/11/2026).

Rebuilds ONLY the labels Olivia flagged on V3.1 ("chua duoc hoan thien
lam nhu cai nhan ten"), measured against her reference frame image-3
(941x1672 -> 1080x1920). Everything below was MEASURED on image-3, not
eyeballed:

LOGO LOCKUP (sample x81-524 y125-202, 443x77, ratio 5.75):
  V3.1 used logo_horizontal_dark.png (681x147, ratio 4.63) fit by height
  -> 357w, ending x438, 86px short. The old asset is also stylistically
  wrong for the sample: upright text, rounded-square icon, rounded-rect
  24H pill. The sample is: slanted-parallelogram blue icon (x84-177,
  y130-197), "NHIP TIN" white BeVietnamPro-BoldItalic 44px (measured
  width 195px — BoldItalic 44 gives exactly 195), "24H" white
  BoldItalic 44px (94w) on a slanted red parallelogram pill (x393-521,
  y134-188, 128x54). This script redraws the lockup from scratch at 2x
  and downscales to 443x77 — the old asset is NEVER stretched.
RIBBON (sample x759-1080 y351-411): V3.1 was flat red, text only.
  Close-up of image-3 shows a DARK 3-stop gradient (navy-purple left
  #1C0A2E -> purple #4A1745 -> deep red #A8121F right) with a thin
  bright top edge, a trophy (41x44, x792-833) and "VTV CUP 2026" white
  Bold 28px (glyph span 197w). NOTE: the task brief said "navy -> tim
  sam" and "cup VANG"; the sample's right side is in fact deep red and
  its trophy is silver-white with a gold stem/base — the gradient here
  follows the SAMPLE (navy->purple->deep red) and the trophy follows
  the TASK (solid gold #FFD34D, so it reads as a gold cup at 40px).
  Emoji check: NotoColorEmoji DOES contain U+1F3C6 and renders at
  strike size 109 in a Pillow test, but CBDT rendering is strike-size
  limited and blurs when scaled, so the trophy is drawn as a vector
  (bowl + 2 handles + stem + base) — deterministic and crisp.
SOURCE TAG (sample x862-1054 y1116-1163, 192x47): V3.1 drew it at
  y1152-1190 (27px too low), x_end 1068 (14px too far right), 26px in
  light-blue #C8DCFF. Sample: 47px tall, 39px above the photo bottom
  (y1202), white Regular ~28px text.
TIN NONG (sample white x797-1016 y126-168, underline x785-1004
  y179-185): V3.1 drew 48px (glyph span 235w vs sample 219w) with the
  underline at y190-198 (11px too low, full text width). Sample text
  is BoldItalic 44px (advance 223w) and its underline is shifted 12px
  LEFT of the text, same width. Fixed in composite_v3_2.py.

Output: branding/frames/logo_lockup_v3_2.png (443x77, transparent).
The ribbon/tag/hotlabel are drawn per-text by composite_v3_2.py
(ribbon_png / tag_png / draw_top_band) — no static ribbon PNG, because
the text changes per block.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRANDING = os.path.join(ROOT, "branding")
FONTS_DIR = os.path.expanduser("~/.fonts")
OUT = os.path.join(BRANDING, "frames", "logo_lockup_v3_2.png")

SS = 2                      # supersample factor
W, H = 443, 77              # final lockup size (sample x81-524 y125-202)
NAVY = (11, 23, 54)
RED = (244, 47, 69)
BLUE_TOP = (14, 124, 255)   # icon gradient top
BLUE_BOT = (10, 79, 192)    # icon gradient bottom


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS_DIR, name), size)


def vgrad(w, h, top, bot):
    """Vertical gradient RGB image."""
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(round(top[i] + (bot[i] - top[i]) * t) for i in range(3))
    return img.resize((w, h))


def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def shear_x(img, shift):
    """Shear so the TOP shifts right by `shift` px (italic lean, like
    the sample icon/pill: top edge right of the bottom edge).

    PIL AFFINE maps output -> input: x_in = x_out + shift*y/H - shift.
    At y=0 (top) input x=0 appears at x_out=shift (right); at y=H
    (bottom) input x=0 appears at x_out=0. Canvas widens by shift.
    (First pass had the sign backwards and the crop then cut the
    top-right corner — fixed here, no crop.)"""
    w, h = img.size
    return img.transform((w + shift, h), Image.AFFINE,
                         (1, shift / h, -shift, 0, 1, 0),
                         resample=Image.BICUBIC)


def build_icon(size=93, height=67):
    """Slanted blue parallelogram icon with white italic N + wave.

    Sample icon: x84-177 (93w) y130-197 (67h), rounded corners (~18px),
    BOTH side edges slanted (parallelogram, top shifted right ~12px).
    Built as a rounded rect of width 93-12, sheared +12px at the top —
    no crop, so neither edge is cut (the first pass cropped the
    sheared canvas back to 93w and lost the top-right corner)."""
    s = SS
    w, h = (size - 12) * s, height * s
    icon = vgrad(w, h, BLUE_TOP, BLUE_BOT).convert("RGBA")
    icon.putalpha(rounded_mask(w, h, 18 * s))
    d = ImageDraw.Draw(icon, "RGBA")
    # small white swoosh bottom-left (as in the sample) + short cyan line
    import math
    y0 = h - 8 * s
    pts = [(x, y0 + int(2 * s * math.sin(x / (w * 0.10)))) for x in range(8 * s, 42 * s, 2)]
    d.line(pts, fill=(255, 255, 255, 255), width=3 * s, joint="curve")
    pts2 = [(x, y0 + 5 * s + int(2 * s * math.sin(x / (w * 0.10)))) for x in range(10 * s, 36 * s, 2)]
    d.line(pts2, fill=(35, 210, 219, 255), width=2 * s, joint="curve")
    # white italic N, centred (sample cap height ~48px -> 66px font),
    # raised a touch so its foot clears the swoosh
    nf = font("BeVietnamPro-BoldItalic.ttf", 66 * s)
    n = "N"
    nw = nf.getlength(n)
    asc, desc = nf.getmetrics()
    d.text(((w - nw) / 2, (h - (asc + desc)) / 2 - 6 * s), n, font=nf,
           fill=(255, 255, 255, 255))
    return shear_x(icon, 12 * s)  # 93w x 67h, no crop


def build_lockup():
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    # icon: local x3-96 (sample x84-177 rel. to box x81), y5-72
    icon = build_icon(93, 67)
    img.paste(icon, (3 * SS, 5 * SS), icon)
    d = ImageDraw.Draw(img, "RGBA")
    # "NHIP TIN": BoldItalic 44px, local x106, glyph top y18 (sample
    # y143 rel. to box y125). PIL draw y ~= cap top for this font.
    tf = font("BeVietnamPro-BoldItalic.ttf", 44 * SS)
    d.text((106 * SS, 15 * SS), "NHỊP TIN", font=tf, fill=(255, 255, 255, 255))
    # "24H" pill: rounded rect sheared +11px (sample: slanted red
    # parallelogram x393-521 y134-188 WITH rounded corners, 128x54).
    # Draw upright 117x54 radius 14, shear +11 -> 128w, paste at x312.
    pill_w, pill_h, slant = 117 * SS, 54 * SS, 11 * SS
    pill = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle(
        [0, 0, pill_w - 1, pill_h - 1], radius=14 * SS, fill=RED + (255,))
    pill = shear_x(pill, slant)
    img.paste(pill, (312 * SS, 9 * SS), pill)
    pf = font("BeVietnamPro-BoldItalic.ttf", 44 * SS)
    t = "24H"
    tw = pf.getlength(t)
    # centre on the pill's slanted centreline: pill spans x312-440, its
    # visual centre is (312+440)/2 = 376 (shear keeps the mid-height
    # centre at the same x as the upright rect's centre + slant/2).
    cx = (312 + 128 / 2) * SS
    d.text((cx - tw / 2, 15 * SS), t, font=pf, fill=(255, 255, 255, 255))
    img = img.resize((W, H), Image.LANCZOS)
    img.save(OUT)
    return OUT


if __name__ == "__main__":
    p = build_lockup()
    im = Image.open(p)
    print("saved", p, im.size, im.mode)
    a = im.split()[3]
    print("alpha bbox:", a.getbbox())
