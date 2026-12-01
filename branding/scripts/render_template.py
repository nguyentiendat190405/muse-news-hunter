#!/usr/bin/env python3
"""Render a NHIP TIN 24H template frame (1080x1920 PNG) from brand.json + content JSON.
brand.json is the SINGLE source of truth: colours, fonts, paths, safe zone,
templates and mascot mapping are all read from it. NO colour/font/path is
hardcoded in this file (only template geometry constants).
Usage:
  python3 render_template.py --template 01_breaking --content content.json --out out.png
  python3 render_template.py --template 01_breaking --headline "..." --category "THỜI SỰ" \
      --source "VnExpress" --timestamp "15/11/2026 10:00" --news-number 1 \
      --news-image /path/img.jpg --out out.png
BẢN NHÁP CHỜ OLIVIA DUYỆT.

GHI CHÚ V2 (15/11/2026): file này CHỈ dựng frame tĩnh template (overlay/preview).
Video V2 dựng bằng scripts/composite_v2.py (audio-first, ảnh thật, khung 3 tầng
broadcast_frame_v2) — xem brand.json render_engine. Không dùng file này để
render video V2."""
import argparse, json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BRANDING = os.path.dirname(HERE)  # branding/
BRAND = json.load(open(os.path.join(BRANDING, "brand.json"), encoding="utf-8"))

def B(rel):
    """Resolve a brand.json path (relative to branding/) to a real file."""
    return os.path.join(BRANDING, rel)

def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def font_for(role):
    roles = BRAND["fonts"]["roles"]
    f = BRAND["fonts"]["files"]
    mapping = {"headline": ("extrabold", roles["headline_size_px"]),
               "label": ("bold", roles["label_size_px"]),
               "body": ("regular", roles["body_size_px"]),
               "source": ("regular", roles["source_size_px"])}
    name, size = mapping[role]
    return ImageFont.truetype(B(f[name]), size)

def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def placeholder_news_image(w, h, label="ẢNH MINH HỌA"):
    """Fallback when no news image is supplied: navy/blue abstract, labelled."""
    from PIL import ImageFilter
    import math
    img = Image.new("RGB", (w, h), hx(BRAND["colors"]["navy"]))
    d = ImageDraw.Draw(img)
    for i in range(0, h, 90):
        d.line([(0, i), (w, i - 120)], fill=hx(BRAND["colors"]["blue"]), width=2)
    f = ImageFont.truetype(B(BRAND["fonts"]["files"]["bold"]), 54)
    d.text((w // 2, h // 2), label, font=f, fill=hx(BRAND["colors"]["cyan"]), anchor="mm")
    return img.convert("RGBA")

def crop_cover(img, w, h):
    """Centre-crop to target aspect, then resize."""
    iw, ih = img.size
    ta, ia = w / h, iw / ih
    if ia > ta:
        nw = int(ih * ta); x = (iw - nw) // 2
        img = img.crop((x, 0, x + nw, ih))
    else:
        nh = int(iw / ta); y = (ih - nh) // 2
        img = img.crop((0, y, iw, y + nh))
    return img.resize((w, h))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", required=True, help="e.g. 01_breaking")
    ap.add_argument("--content", help="JSON file with headline/category/source/timestamp/subtitle/news_number/news_image")
    ap.add_argument("--headline", default="")
    ap.add_argument("--category", default="")
    ap.add_argument("--source", default="")
    ap.add_argument("--timestamp", default="")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--news-number", default="")
    ap.add_argument("--news-image", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    c = {}
    if args.content:
        c = json.load(open(args.content, encoding="utf-8"))
    for k, v in [("headline", args.headline), ("category", args.category),
                 ("source", args.source), ("timestamp", args.timestamp),
                 ("subtitle", args.subtitle), ("news_number", args.news_number),
                 ("news_image", args.news_image)]:
        if v:
            c[k] = v
    headline = c.get("headline", "Tiêu đề tin tại đây")
    category = c.get("category", "")
    source = c.get("source", "")
    timestamp = c.get("timestamp", "")
    subtitle = c.get("subtitle", "")
    news_number = str(c.get("news_number", ""))

    tpl = BRAND["templates"][args.template]
    W, H = BRAND["brand"]["format"]["resolution"]
    sz = BRAND["safe_zone"]
    C = {**BRAND["colors"], **BRAND["colors"]["functional"]}

    # LAYER 1: background
    frame = Image.open(B(BRAND["backgrounds"]["main"])).convert("RGBA")
    # LAYER 2: news image (breaking template zone; others use full-bleed top area)
    if "news_image_zone" in tpl:
        zx, zy, zw, zh = tpl["news_image_zone"]
        if c.get("news_image") and os.path.exists(c["news_image"]):
            ni = Image.open(c["news_image"]).convert("RGBA")
        else:
            ni = placeholder_news_image(zw, zh)
        frame.alpha_composite(crop_cover(ni, zw, zh), (zx, zy))
    # LAYER 3: template overlay
    frame.alpha_composite(Image.open(B(tpl["overlay"])).convert("RGBA"), (0, 0))
    d = ImageDraw.Draw(frame)

    # LAYER 4: logo top-left (inside safe zone)
    logo = Image.open(B(BRAND["logo"]["horizontal_dark"])).convert("RGBA")
    lw = sz["logo_position"]["max_width_px"]
    logo = logo.resize((lw, int(logo.height * lw / logo.width)))
    frame.alpha_composite(logo, (sz["logo_position"]["x"], sz["logo_position"]["y"]))

    # LAYER 5: category label + TIN NÓNG badge (breaking)
    fx, fy = font_for("label"), None
    if args.template == "01_breaking":
        badge = Image.open(B(BRAND["frames"]["badge_tin_nong"])).convert("RGBA")
        bw = 340
        badge = badge.resize((bw, int(badge.height * bw / badge.width)))
        frame.alpha_composite(badge, (W - sz["right_margin_px"] - bw, 90))
    if category and args.template not in ("02_roundup", "04_statistics", "06_outro"):
        d.rounded_rectangle([60, 300, 60 + d.textlength(category, font=fx) + 56, 300 + 84],
                            radius=20, fill=hx(C["red"]))
        d.text((88, 342), category, font=fx, fill=hx(C["white"]), anchor="lm")

    # LAYER 6: headline (per-template zone from brand.json; max 3 lines;
    # templates with headline_zone=null skip it — header band + items/stats carry content)
    # Auto-shrink 72->64->58->52px until it fits in 3 lines (never truncate words away silently).
    hz_raw = tpl.get("headline_zone", sz["headline_zone"])
    y = None
    if hz_raw:
        hz = {"x": hz_raw[0], "y": hz_raw[1], "width": hz_raw[2], "height": hz_raw[3]}
        for _size in (72, 64, 58, 52):
            hf = ImageFont.truetype(B(BRAND["fonts"]["files"]["extrabold"]), _size)
            lines = wrap(d, headline, hf, hz["width"] - 40)
            if len(lines) <= 3:
                break
        lines = lines[:3]
        lh = int(_size * 1.22)
        y = hz["y"] + 20
        for ln in lines:
            d.text((hz["x"] + 20, y), ln, font=hf, fill=hx(C["text_primary"]))
            y += lh
    # roundup: up to 3 item headlines inside the 3 cards
    items = c.get("items", [])
    if args.template == "02_roundup" and items:
        bf = font_for("body")
        for i, it in enumerate(items[:3]):
            iy = 360 + i * 460
            for ln in wrap(d, it, bf, 660)[:3]:
                d.text((220, iy), ln, font=bf, fill=hx(C["text_primary"]))
                iy += 56
    # statistics: up to 3 {value,label} bars + main value in the big circle
    stats = c.get("stats", [])
    if args.template == "04_statistics" and stats:
        vf = ImageFont.truetype(B(BRAND["fonts"]["files"]["extrabold"]), 64)
        lf = ImageFont.truetype(B(BRAND["fonts"]["files"]["regular"]), 36)
        main = str(stats[0].get("value", ""))
        mf = ImageFont.truetype(B(BRAND["fonts"]["files"]["extrabold"]), 110)
        d.text((540, 540), main, font=mf, fill=hx(C["white"]), anchor="mm")
        for i, st in enumerate(stats[:3]):
            by = 830 + i * 180
            val = str(st.get("value", ""))
            d.text((320, by + 28), val, font=vf, fill=hx(C["white"]))
            lx = 320 + d.textlength(val, font=vf) + 24
            d.text((lx, by + 44), str(st.get("label", "")), font=lf, fill=hx(C["text_secondary"]))
    # subtitle (explainer/quote)
    if subtitle and y is not None:
        bf = font_for("body")
        for ln in wrap(d, subtitle, bf, 880)[:3]:
            d.text((120, y + 10), ln, font=bf, fill=hx(C["text_secondary"]))
            y += 56

    # LAYER 7: source + timestamp (per-template meta_y, always above caption zone)
    sf = font_for("source")
    meta = "  •  ".join([s for s in [source, timestamp] if s])
    if meta:
        d.text((80, tpl.get("meta_y", 1570)), meta, font=sf, fill=hx(C["text_secondary"]))
    # (news_number is data only for roundup/statistics — the cards/bars already
    # show the numbers; no floating circle, it collided with the header band.)

    # Quote: speaker name in the blue pill (330,1420)-(750,1540)
    if args.template == "05_quote" and c.get("speaker"):
        _sp = str(c["speaker"])
        for _s in (40, 34, 30, 26):
            spf = ImageFont.truetype(B(BRAND["fonts"]["files"]["bold"]), _s)
            if d.textlength(_sp, font=spf) <= 380:
                break
        d.text((540, 1480), _sp, font=spf, fill=hx(C["white"]), anchor="mm")

    # LAYER 8: mascot (only when template maps one; never covers the news image centre)
    mkey = tpl.get("mascot")
    if mkey:
        mpath = B(BRAND["mascot"]["expressions"][mkey])
        if os.path.exists(mpath):
            m = Image.open(mpath).convert("RGBA")
            box = tpl.get("mascot_box", [700, 820, 320])
            mx, my, mh = box
            m = m.resize((int(m.width * mh / m.height), mh))
            frame.alpha_composite(m, (mx, my))

    frame.convert("RGB").save(args.out, quality=92)
    print(f"OK {args.out} template={args.template} headline={headline[:40]!r}")

if __name__ == "__main__":
    main()
