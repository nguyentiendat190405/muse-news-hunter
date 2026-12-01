#!/usr/bin/env python3
"""composite_v3_2.py — V3.2 BROADCAST renderer for NHIP TIN 24H (MUSE NEWS HUNTER).

V3.2 = composite_v3_1.py with ONLY the labels fixed (15/11/2026, Olivia:
V3.1 "chua duoc hoan thien lam nhu cai nhan ten") PLUS the V3.2
subtitle fix (60px, wide pill, width-aware chunking — see the
V3.2 SUBTITLES note at PILL_X0 below). Audio, sync, Ken Burns,
headline banner, progress bar and outro are UNTOUCHED — same as V3.1.
The libass fixes (ScaleX=154 + cue-end clamp) are UNCHANGED.
Label changes (all measured on image-3, see scripts/build_labels_v3_2.py):
  * Logo lockup redrawn 443x77 (ratio 5.75) at (81,125): slanted blue
    icon + "NHIP TIN" BoldItalic 44px + slanted red "24H" pill.
    File branding/frames/logo_lockup_v3_2.png — old asset never stretched.
  * Event ribbon: dark 3-stop gradient (navy-purple -> purple -> deep
    red, measured on the sample) + vector gold trophy + "VTV CUP 2026"
    Bold 28px for breaking. Roundup ribbons: same dark gradient,
    TEXT ONLY (no trophy — a cup on a phap luat / kinh te story would
    be wrong; no AN TOAN / DOI NGOAI category icon exists either).
  * Source tag: y1116-1163, x_end 1054, Regular 28px, white text.
  * "TIN NONG" hot label: BoldItalic 44px, right edge x1016, underline
    y179-185 shifted 12px left of the text (as in the sample).
"""
"""composite_v3_1.py — V3.1 BROADCAST renderer for NHIP TIN 24H (MUSE NEWS HUNTER).

V3.1 LAYOUT (15/11/2026, per Olivia's second reference frame image-3:
"ban co the lam thanh kieu nay khong, no chuyen nghiep ma khong bi AI a").
Reference: ~/workspace/user/media_library/image/image-3.png (941x1672),
coordinates re-measured on a 1080x1920 canvas (see brand.json
broadcast_frame_v3_1). V3 files are NOT modified; this is a copy of
composite_v3.py with ONLY the layout changed — same stories, same V3
audio (full.mp3 reused untouched), same sync lock, same subtitle
chunking rules, same Ken Burns.

NOTE: an earlier V3.1 pass followed Olivia's FIRST frame (image-2) and
rendered breaking-v3.1 with it; that version is SUPERSEDED by this
broadcast layout and its final.mp4/stills are overwritten by this run.

V3.1 BROADCAST layout (all px on 1080x1920):
  * Top navy band y0-305 (plain navy, NO blurred-photo backdrop):
    logo lockup fit to height 77px (357w, x81 y125 — source logo is
    681x147 aspect 4.63, so it ends at x438, short of the sample's
    x524; fitting by height avoids distortion). "TIN NONG" is NOT a
    pill — white BoldItalic text, right-aligned to x1021, with a red
    underline bar (48px for TIN NONG; 32-36px for long category
    labels, right-aligned to the same edge).
  * Photo stage FULL-BLEED: x0-1080, y305-1202 (1080x897), NO rounded
    corners, NO glow border, NO side margins. Event ribbon top-right
    of the photo (x759-1080 y351-411, flat red parallelogram, white
    Bold 32px): breaking "VTV CUP 2026" (trophy emoji not renderable
    in Pillow text — text only), roundup = category per tin.
    Source tag bottom-right INSIDE the photo (x_end 1068, y1152-1190).
  * Headline: WHITE BANNER full-width x0-1080 y1196-1450, navy
    ExtraBold text, red diagonal stripe at the left edge + blue
    diagonal at the right edge (flat TV lower-third). Highlight
    keywords BLUE #168BFF or RED #F42F45 (cyan would sink on white —
    never cyan on the banner). Auto-shrink 80->50px, max 2 lines
    (breaking 80, tin1 56, tin2 72, tin3 64, tin4 80).
  * Subtitles (V3.2 fix): dark pill WIDE x60-1020, drawn PER CUE in the
    ASS (rounded-rect vector path, flat navy, alpha 0x10 = 94% opaque):
    every cue is 1 line (width-aware chunking, max 5 words AND width
    <= 912px) -> pill y1605-1709 (104px). Font 60px ExtraBold. White
    text, keyword highlight YELLOW #F59E0B, karaoke sung word yellow.
    Chunking unchanged in spirit (max 5-7 words/cue, last cue >=3
    words) but now enforced by MEASURED WIDTH, not word count.
  * Progress bar: x87-993 y1724-1736 (12px), segmented, RED done /
    gray upcoming. No player scrubber baked in.
  * Outro: same V3 content (mascot TIN from second 0 + CTA + 12h00 &
    20h00 line) in broadcast dress: flat CTA (radius 16, not a full
    pill), full-width column, plain navy, per-cue subtitle pill.
WHY IT LOOKS "KHONG BI AI": real photos + flat broadcast graphics
(flat banner, no glow/AI effects). No blurred-photo backdrop, no
glow borders, no opaque headline box.
SYNC: unchanged — offsets still from true audio starts
  (block change: audio_start - 0.25s; intra-block: span_start).

Usage:
  python3 composite_v3_1.py --video breaking   # 2026-11-15-breaking-v3.1
  python3 composite_v3_1.py --video roundup
  python3 composite_v3_1.py --video all        # sequential, breaking first
"""
import argparse
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))          # scripts/
ROOT = os.path.dirname(HERE)                               # news-hunter/
BRANDING = os.path.join(ROOT, "branding")
OUTROOT = os.path.join(ROOT, "output", "videos")
FONTS_DIR = os.path.expanduser("~/.fonts")
BRAND = json.load(open(os.path.join(BRANDING, "brand.json"), encoding="utf-8"))

W, H = 1080, 1920
# V3.1 BROADCAST geometry (measured from Olivia's image-3, 1080x1920).
STAGE = (0, 305, 1080, 897)          # full-bleed photo stage (y305-1202)
CONTENT_X0, CONTENT_X1 = 52, 1023   # full-width text column (outro wraps)
LOGO_X, LOGO_Y, LOGO_W, LOGO_H = 81, 125, 443, 77  # V3.2 redrawn lockup
LOGO_FILE = "logo_lockup_v3_2.png"  # 443x77, ratio 5.75 (sample x81-524)
HOTLABEL_X_END = 1016               # "TIN NONG" right edge (sample x1016)
BANNER_Y0, BANNER_Y1 = 1196, 1450   # white headline banner (full-width)
HEADLINE_TEXT_X0, HEADLINE_TEXT_X1 = 70, 1010
# V3.2 SUBTITLES (15/11/2026, Olivia: V3.1 subs "hoi kho doc" — 48px,
# 2-line cues, narrow 688px pill). Measured with REAL Pillow text width
# at the render size (libass ScaleX=154 restores true width, so Pillow
# width == rendered width): the longest 5-word cue in this batch is
# 897px at 60px ("khong, Singapore mot khong. Minh Tam ghi", breaking
# development) and 823px in roundup — both fit a 912px wrap with slack.
# So: font 60px (top of the 56-60px target), pill widened to x60-1020
# (960w, padding 24px/side -> wrap 912px, MarginL/R 84), and cues are
# chunked BY MEASURED WIDTH (max 5 words AND width <= 912px), NOT by a
# fixed word count — a fixed 5-word cap still leaves 1 cue >912px at
# 56px (986px) and 13/24 cues over at 60px. Result: 33 cues breaking /
# 31 roundup, ALL 1 line, 0 short last cues. See brand.json
# broadcast_frame_v3_2.subtitles for the full measurement table.
PILL_X0, PILL_X1 = 60, 1020          # subtitle pill (960w, centred)
PILL_Y1 = 1709                      # pill bottom (unchanged from V3.1)
PILL_PAD_X = 24                     # horizontal padding inside the pill
SUB_WRAP_W = PILL_X1 - PILL_X0 - 2 * PILL_PAD_X  # 912px text width
SUB_FONT_PX = 60  # V3.2 subtitles: 60px ExtraBold (was 48px in V3.1)
SUB_LINE_H = 72   # 60px * 1.2
PILL_H = 104      # 1-line pill: line 72px + 32px vertical padding
PROG_Y0, PROG_Y1, PROG_X0, PROG_X1 = 1724, 1736, 87, 993
FPS = 30
TRANS = 0.25                          # slide_left transition seconds
PAUSE = 0.25                          # audio pause between blocks (seconds)
IDENT_S = 0.9

COL = BRAND["colors"]
NAVY = (11, 23, 54)
NAVY_DARK = (7, 15, 36)
CYAN = "#23D2DB"
YELLOW = "#F59E0B"
RED = "#F42F45"
BLUE = "#168BFF"
TEXT2 = "#C8DCFF"


def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS_DIR, name), size)


F_XBOLD = lambda s: font("BeVietnamPro-ExtraBold.ttf", s)
F_BOLD = lambda s: font("BeVietnamPro-Bold.ttf", s)
F_BOLDIT = lambda s: font("BeVietnamPro-BoldItalic.ttf", s)
F_REG = lambda s: font("BeVietnamPro-Regular.ttf", s)


def wrap_words(draw, text, fnt, max_w):
    """Greedy word wrap -> list of lines (strings)."""
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if fnt.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_headline(text):
    """V3.1 headline auto-shrink 80 -> 72 -> 64 -> 56 -> 50, max 2 lines
    in the white banner y1196-1450 (254px, text x70-1010, width 940).
    Measured: breaking 80, tin1 56, tin2 72, tin3 64, tin4 80."""
    for size in (80, 72, 64, 56, 50):
        fnt = F_XBOLD(size)
        lines = wrap_words(None, text, fnt, HEADLINE_TEXT_X1 - HEADLINE_TEXT_X0)
        if len(lines) <= 2 and len(lines) * int(size * 1.25) <= 254:
            return size, fnt, lines
    return 50, F_XBOLD(50), wrap_words(None, text, F_XBOLD(50), HEADLINE_TEXT_X1 - HEADLINE_TEXT_X0)


def fit_hotlabel(text):
    """Hot label ("TIN NONG" / "TIN n/4 • CATEGORY"): white BoldItalic,
    right-aligned to x1016. Largest size whose width fits 340px.
    V3.2 measured: TIN NONG is BoldItalic 44px (advance 223w, glyph
    span 219w = sample x797-1016); V3.1 used 48px (235w, too wide).
    Long category labels -> 40px or smaller."""
    for size in (44, 40, 36, 32, 28):
        fnt = F_BOLDIT(size)
        if fnt.getlength(text) <= 340:
            return size, fnt
    return 28, F_BOLDIT(28)


# ---------------------------------------------------------------- config
# Per-video editorial config. Timings/words come from timeline.json at
# runtime; only the editorial mapping (photo per block, headline, badge,
# highlight words, source-tag overrides) lives here.
VIDEOS = {
    "breaking": {
        "dir": "2026-11-15-breaking-v3.2",
        "blocks": {  # block id -> photos (split evenly), badge, headline
            "hook":        (["u23_minh_tam.jpg"], ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, BLUE),
            "context":     (["u23_celebration_group.jpg"], ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, BLUE),
            "development": (["u23_piggyback.jpg", "u23_celebration.jpg"],
                            ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, BLUE),
            "impact":      (["u23_team_cup.jpg"], ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, BLUE),
            "ending":      (["u23_team_cup.jpg"], ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, BLUE),
        },
        "outro_question": "Minh Tâm có xứng đáng là cầu thủ hay nhất giải?",
        "news_spans": None,  # single news item: hook start -> ending end
        "caption_hashtags": "#U23VietNam #MinhTam #VTVcup #GiaLaiVTVCup #BongDaVietNam #U23 #TinNong #NhipTin24H #TheThao",
    },
    "roundup": {
        # V3: NO intro block — video opens at 00:00 with Tin 1 (hook).
        "dir": "2026-11-15-roundup-v3.2",
        "blocks": {
            "tin1":  (["aty_mugshot.jpg", "aty_tiktok.jpg"],
                      ("TIN 1/4 • PHÁP LUẬT", False),
                      "Khởi tố TikToker A Tý đăng video hướng dẫn mua bán ma túy",
                      {"Khởi", "tố"}, RED),
            "tin2":  (["buivanba_rubble.jpg", "buivanba_blockade.jpg"],
                      ("TIN 2/4 • AN TOÀN", False),
                      "Nổ cửa hàng gas Bùi Văn Ba: 2 người tử vong",
                      {"2", "người", "tử", "vong"}, RED),
            "tin3":  (["quyet_speaking.jpg", "quyet_mic.jpg"],
                      ("TIN 3/4 • KINH TẾ", False),
                      "Trịnh Văn Quyết bị xóa tên khỏi Đoàn Luật sư Hà Nội",
                      {"Trịnh", "Văn", "Quyết"}, BLUE),
            "tin4":  (["tolam_handshake.jpg", "tolam_meeting.jpg"],
                      ("TIN 4/4 • ĐỐI NGOẠI", False),
                      "Chủ tịch nước Tô Lâm hội kiến Hun Sen",
                      {"Tô", "Lâm", "Hun", "Sen"}, BLUE),
        },
        "outro_question": "Tin nào bạn quan tâm nhất?",
        "news_spans": None,  # filled at runtime from tin1..tin4 blocks
        "caption_hashtags": "#NhipTin24H #TinNong #TinTuc #ThoiSu #ATyTikTok #BuiVanBa #TrinhVanQuyet #ToLam #HunSen #TinTuc24h #Vietnam",
    },
}

# Source-tag overrides: (story key) -> exact tag text after "Ảnh: ".
# Default: manifest source_name. Tin 3 photos are archive photos.
SOURCE_OVERRIDES = {
    "quyet_speaking.jpg": "Tuổi Trẻ (tư liệu)",
    "quyet_mic.jpg": "Tuổi Trẻ (tư liệu)",
    "quyet_seated.jpg": "Tuổi Trẻ (tư liệu)",
    "tolam_handshake.jpg": "Thống Nhất/TTXVN",
    "tolam_meeting.jpg": "Thống Nhất/TTXVN",
}

# Event ribbon text per block (top-right of the photo, V3.2 dark
# gradient ribbon). Breaking: the tournament (gold trophy icon);
# roundup: the category of each tin (text only, no trophy).
RIBBONS = {
    "hook": "VTV CUP 2026", "context": "VTV CUP 2026",
    "development": "VTV CUP 2026", "impact": "VTV CUP 2026",
    "ending": "VTV CUP 2026",
    "tin1": "PHÁP LUẬT", "tin2": "AN TOÀN",
    "tin3": "KINH TẾ", "tin4": "ĐỐI NGOẠI",
}

OUTRO_LINE = "Hẹn gặp lại bạn lúc 12h trưa và 20h tối mỗi ngày trên Nhịp Tin 24H"
OUTRO_CTA = "THEO DÕI NHỊP TIN 24H"


def run(cmd, what):
    print("  $", " ".join(cmd[:6]), "...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:])
        print(r.stderr[-3000:])
        raise RuntimeError(f"{what} failed (exit {r.returncode})")
    return r


def ffprobe_dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

# ---------------------------------------------------------------- Pillow frames
def cover_resize(img, w, h):
    """Cover-resize (centre crop, no stretch) to exactly w x h."""
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def draw_headline_banner(img, headline, hl_words, hl_color):
    """V3.1 BROADCAST white banner: full-width x0-1080 y1196-1450, navy
    ExtraBold text, red diagonal stripe at the left edge + blue
    diagonal at the right edge (flat TV lower-third). Highlight words
    BLUE #168BFF or RED #F42F45 — never cyan on white. The photo
    overlay (y305-1202) covers the banner's top 6px, so the visible
    banner starts at y1202."""
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, BANNER_Y0, W, BANNER_Y1], fill=(255, 255, 255))
    d.polygon([(0, BANNER_Y0), (54, BANNER_Y0), (28, BANNER_Y1),
               (0, BANNER_Y1)], fill=hx(RED))
    d.polygon([(W, BANNER_Y0), (1026, BANNER_Y0), (1052, BANNER_Y1),
               (W, BANNER_Y1)], fill=hx(BLUE))
    size, fnt, lines = fit_headline(headline)
    lh = int(size * 1.25)
    y = BANNER_Y0 + (254 - len(lines) * lh) // 2
    for line in lines:
        x = HEADLINE_TEXT_X0
        for word in line.split():
            clean = word.strip(".,:;!?\"'\u201d")
            col = hl_color if clean in hl_words else "#0B1736"
            d.text((x, y), word, font=fnt, fill=hx(col))
            x += fnt.getlength(word + " ")
        y += lh
    return img


def draw_top_band(img, hotlabel_text):
    """V3.2 BROADCAST top band: redrawn logo lockup 443x77 at (81,125)
    (pasted at native size — never stretched) + hot label (white
    BoldItalic, right-aligned to x1016, red underline bar). NO badge
    pill, NO headline here — the headline lives in the white banner
    below the photo.
    V3.2 hot label (measured on image-3): text glyph top y126;
    underline y179-185, shifted 12px LEFT of the text (sample:
    text x797-1016, underline x785-1004). V3.1 drew the underline at
    y190-198, 11px too low and unshifted."""
    logo = Image.open(os.path.join(BRANDING, "frames",
                                   LOGO_FILE)).convert("RGBA")
    assert logo.size == (LOGO_W, LOGO_H), f"lockup {logo.size} != 443x77"
    img.paste(logo, (LOGO_X, LOGO_Y), logo)
    d = ImageDraw.Draw(img, "RGBA")
    lsize, lfnt = fit_hotlabel(hotlabel_text)
    tw = lfnt.getlength(hotlabel_text)
    tx0 = HOTLABEL_X_END - tw
    d.text((tx0, 126), hotlabel_text, font=lfnt, fill=(255, 255, 255))
    d.rectangle([tx0 - 12, 179, HOTLABEL_X_END - 12, 185], fill=hx(RED))
    return img


def base_frame(photo_path, badge, headline, hl_words, hl_color, outro=False,
               question=None):
    """Full 1080x1920 base frame (plain navy — NO blurred-photo backdrop
    in the broadcast layout; the flat look is the point). News frames:
    top band (logo + hot label) + white headline banner. The photo
    itself is overlaid by ffmpeg at y305-1202 (full-bleed)."""
    img = Image.open(os.path.join(
        BRANDING, "backgrounds", "bg_plain_navy_1080x1920.jpg")).convert("RGB")
    if outro:
        # V3.1 BROADCAST outro: same V3 content (logo, question, flat
        # CTA, "12h00 & 20h00" line, full outro line, mascot TIN
        # centred below as a video overlay from outro second 0), plain
        # navy, full-width column x52-1023, flat CTA radius 16.
        logo = Image.open(os.path.join(
            BRANDING, "frames", LOGO_FILE)).convert("RGBA")
        assert logo.size == (LOGO_W, LOGO_H), f"lockup {logo.size} != 443x77"
        img.paste(logo, (LOGO_X, LOGO_Y), logo)
        d = ImageDraw.Draw(img, "RGBA")
        if question:
            qsize = 56 if len(question) <= 30 else 46
            qf = F_XBOLD(qsize)
            lines = wrap_words(d, question, qf, CONTENT_X1 - CONTENT_X0)
            lh = int(qsize * 1.25)
            y = 400
            for ln in lines:
                d.text(((W - qf.getlength(ln)) / 2, y), ln, font=qf,
                       fill=(255, 255, 255))
                y += lh
        # CTA button (flat broadcast: radius 16, not a full pill)
        cf = F_BOLD(40)
        tw = cf.getlength(OUTRO_CTA)
        pw = int(tw + 72)
        d.rounded_rectangle([(W - pw) // 2, 620, (W + pw) // 2, 704],
                            radius=16, fill=hx(RED))
        d.text(((W - tw) / 2, 620 + (84 - 40) / 2 - 2), OUTRO_CTA, font=cf,
               fill=(255, 255, 255))
        # short schedule line (text only — posting schedule NOT changed)
        sf = F_BOLD(40)
        stxt = "12h00 & 20h00 mỗi ngày"
        d.text(((W - sf.getlength(stxt)) / 2, 728), stxt, font=sf,
               fill=hx(CYAN))
        # full outro line
        lf = F_REG(34)
        lines = wrap_words(d, OUTRO_LINE, lf, CONTENT_X1 - CONTENT_X0)
        y = 790
        for ln in lines:
            d.text(((W - lf.getlength(ln)) / 2, y), ln, font=lf,
                   fill=hx(TEXT2))
            y += int(34 * 1.3)
    else:
        badge_text, _badge_red = badge
        draw_top_band(img, badge_text)
        draw_headline_banner(img, headline, hl_words, hl_color)
    return img


def tag_png(text, path):
    """Transparent 1080x1920 overlay: source tag bottom-right INSIDE the
    full-bleed photo. V3.2 (measured on image-3): pill x862-1054
    y1116-1163 (192x47 for "Anh: Tuoi Tre"), i.e. 39px above the photo
    bottom (y1202), right edge x1054, white Regular 28px text.
    V3.1 drew y1152-1190 (27px too low), x_end 1068, 26px in
    light-blue #C8DCFF."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    fnt = F_REG(28)
    tw = fnt.getlength(text)
    x0, y0 = int(1054 - tw - 18), 1116  # photo bottom y1202
    x1, y1 = 1054, 1163
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=(0, 0, 0, 170))
    d.text((x0 + 9, y0 + 7), text, font=fnt, fill=(255, 255, 255))
    img.save(path)
    return path


# V3.2 ribbon gradient stops (measured along the sample ribbon's
# mid-row: navy-purple left -> purple -> deep red right).
RIBBON_STOPS = [(0.00, (28, 10, 46)), (0.35, (74, 23, 69)),
                (1.00, (168, 18, 31))]
GOLD, GOLD_DARK, GOLD_DEEP = (255, 211, 77), (232, 168, 0), (185, 127, 0)


def _hgrad(w, h, stops):
    """Horizontal multi-stop gradient (RGB)."""
    img = Image.new("RGB", (w, 1))
    px = img.load()
    for x in range(w):
        t = x / max(1, w - 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                f = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
                px[x, 0] = tuple(round(c0[j] + (c1[j] - c0[j]) * f)
                                 for j in range(3))
                break
        else:
            px[x, 0] = stops[-1][1]
    return img.resize((w, h))


def trophy_layer(w=41, h=44):
    """Vector gold trophy (bowl + 2 handles + stem + base), drawn at 4x
    and downscaled — crisp at 40px, no emoji font needed. Pillow CAN
    render U+1F3C6 from NotoColorEmoji at strike size 109 in a test,
    but CBDT output is strike-limited and blurs on scale, and the
    brief asks for a drawn gold cup (#FFD34D). Sample trophy box:
    x792-833 y358-402 (41x44)."""
    ss = 4
    L = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(L, "RGBA")
    gold, dark, deep = GOLD + (255,), GOLD_DARK + (255,), GOLD_DEEP + (255,)
    hi = (255, 233, 138, 255)
    # handles (behind the bowl): open arcs left/right
    d.arc([1 * ss, 4 * ss, 14 * ss, 22 * ss], 90, 270, fill=dark, width=3 * ss)
    d.arc([(w - 14) * ss, 4 * ss, (w - 1) * ss, 22 * ss], -90, 90,
          fill=dark, width=3 * ss)
    # bowl: trapezoid + rim ellipse; right half shaded darker
    d.polygon([(4 * ss, 2 * ss), ((w - 4) * ss, 2 * ss),
               ((w - 9) * ss, 20 * ss), (9 * ss, 20 * ss)], fill=gold)
    d.polygon([((w // 2) * ss, 2 * ss), ((w - 4) * ss, 2 * ss),
               ((w - 9) * ss, 20 * ss), ((w // 2) * ss, 20 * ss)],
              fill=(242, 183, 38, 255))
    d.ellipse([3 * ss, 0, (w - 3) * ss, 7 * ss], fill=gold)
    d.ellipse([6 * ss, 1 * ss, (w - 6) * ss, 5 * ss], fill=dark)
    # highlight stripe on the bowl's left
    d.polygon([(8 * ss, 3 * ss), (12 * ss, 3 * ss), (11 * ss, 19 * ss),
               (9 * ss, 19 * ss)], fill=hi)
    # stem + foot + plinth
    d.rectangle([(w // 2 - 3) * ss, 20 * ss, (w // 2 + 3) * ss, 29 * ss],
                fill=dark)
    d.polygon([(w // 2 - 8) * ss, 29 * ss, (w // 2 + 8) * ss, 29 * ss,
               (w // 2 + 11) * ss, 36 * ss, (w // 2 - 11) * ss, 36 * ss],
              fill=gold)
    d.rounded_rectangle([(w // 2 - 13) * ss, 36 * ss, (w // 2 + 13) * ss,
                         (h - 1) * ss], radius=2 * ss, fill=deep)
    return L.resize((w, h), Image.LANCZOS)


def ribbon_png(text, path, trophy=False):
    """Transparent 1080x1920 overlay: event ribbon at the top-right of
    the photo (x759-1080 y351-411, slanted left edge — geometry
    UNCHANGED from V3.1, measured x760-1079 y352-411 on the V3.1
    still). V3.2 style (measured on image-3): DARK 3-stop gradient
    (navy-purple -> purple -> deep red) with a thin bright top edge,
    NOT flat red. Breaking: gold vector trophy (41x44 at x792 y358,
    as in the sample) + "VTV CUP 2026" white Bold 28px (sample glyph
    span 197w; V3.1 used Bold 32px, too wide). Roundup (trophy=False):
    same dark gradient, TEXT ONLY, centred in the flat area — a cup
    on a phap luat / kinh te / an toan / doi ngoai story would be
    wrong, and no AN TOAN / DOI NGOAI category icon exists."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # gradient clipped to the slanted ribbon polygon
    grad = _hgrad(321, 60, RIBBON_STOPS).convert("RGBA")
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(799, 351), (1080, 351), (1080, 411),
                                  (759, 411)], fill=255)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.paste(grad, (759, 351))
    layer.putalpha(Image.composite(layer.split()[3], Image.new("L", (W, H), 0), mask))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img, "RGBA")
    # thin bright top edge + subtle red bottom edge (as in the sample)
    d.line([(799, 351), (1080, 351)], fill=(255, 255, 255, 70), width=2)
    d.line([(759, 410), (1080, 410)], fill=(255, 77, 94, 110), width=2)
    fnt = F_BOLD(28)
    tw = fnt.getlength(text)
    # flat area at mid-height (y381): left edge interpolates 799->759,
    # so x_left(381) = 779; centre the trophy+text group in [779, 1080].
    x_left = 779
    if trophy:
        grp_w = 41 + 8 + tw
        # Sample group is NOT centred: trophy x792, text glyphs end
        # x1038 (right padding 42px vs left padding 13px). Centring
        # alone puts the text ~14px too far right, nearly touching the
        # ribbon's right edge — shift the whole group 14px left.
        gx = x_left + (1080 - x_left - grp_w) / 2 - 14
        img.alpha_composite(trophy_layer(), (int(round(gx)), 358))
        tx = gx + 41 + 8
    else:
        tx = x_left + (1080 - x_left - tw) / 2
    d.text((tx, 366), text, font=fnt, fill=(255, 255, 255))
    img.save(path)
    return path


def crop_photo(src, dst):
    """V3 crop: OpenCV and mediapipe are NOT installed in this VM, so no
    face detection is possible. Fallback (documented): centre-crop with a
    top-third bias — the crop window sits at 25% of the vertical slack
    instead of 50%, so heads/subjects in the upper third of a landscape
    press photo are not cut. No stretching, no AI reframe."""
    img = Image.open(src).convert("RGB")
    iw, ih = img.size
    w, h = 1080, 897
    s = max(w / iw, h / ih)
    img = img.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = int((img.height - h) * 0.25)  # top-third bias
    img.crop((x, y, x + w, y + h)).save(dst, quality=92)
    return dst


# ---------------------------------------------------------------- ASS karaoke
def ass_time(t_s):
    t_s = max(0.0, t_s)
    h = int(t_s // 3600)
    m = int((t_s % 3600) // 60)
    s = int(t_s % 60)
    cs = int(round((t_s - int(t_s)) * 100))
    if cs == 100:
        cs, s = 0, s + 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def bar_widths(audio_ms, spans):
    """Progress-bar segment widths (px) at a given audio time (ms).

    spans: list of (start_ms, end_ms) news items. Returns list of widths.
    Total bar 906px (x87-993), gap 10px between segments.
    """
    n = len(spans)
    seg_w = (906 - 10 * (n - 1)) / n  # V3.1 progress bar x87-993 (906w)
    out = []
    for (s, e) in spans:
        if audio_ms >= e:
            out.append(seg_w)
        elif audio_ms <= s:
            out.append(0.0)
        else:
            out.append(seg_w * (audio_ms - s) / (e - s))
    return out, seg_w


def chunk_words(words, max_words=5, min_last=3):
    """Split an ordered word list into cues of <=max_words words AND
    measured width <= SUB_WRAP_W (912px at 60px ExtraBold).

    V3.2 WIDTH-AWARE CHUNKING (replaces V3/V3.1 fixed-count chunking):
    a fixed word count cannot guarantee 1 line — Vietnamese words vary
    wildly in width, e.g. the 5-word cue "không, Singapore một không.
    Minh" measures 986px at 56px, so even max_words=5 + a 960px pill
    still wraps. Greedy by real Pillow width instead (Pillow width ==
    rendered width because libass ScaleX=154 restores the true glyph
    width — see the libass quirk note in build_ass). A single word
    wider than the wrap is kept alone (never split mid-word).
    V3 rule kept: the LAST cue of a phrase/segment must have
    >= min_last words — pull words down from the previous cue, but
    ONLY if the enlarged last cue still fits the wrap; if it cannot
    fit, the short last cue is kept as-is (still 1 line — a 2-word
    last cue is a smaller defect than a 2-line cue).
    Measured on this batch at 60px/wrap 912: breaking 33 cues, roundup
    31 cues, longest 897px / 823px, 0 cues over wrap, 0 short lasts.
    """
    fnt = F_XBOLD(SUB_FONT_PX)
    groups, cur = [], []
    for wd in words:
        w = wd["w"] if isinstance(wd, dict) else wd
        t = " ".join([x["w"] if isinstance(x, dict) else x for x in cur] + [w])
        if cur and (len(cur) >= max_words or fnt.getlength(t) > SUB_WRAP_W):
            groups.append(cur)
            cur = [wd]
        else:
            cur.append(wd)
    if cur:
        groups.append(cur)
    while len(groups) >= 2 and len(groups[-1]) < min_last:
        need = min_last - len(groups[-1])
        prev = groups[-2]
        pulled, ok = [], True
        for _ in range(need):
            if len(prev) - 1 < 1:
                ok = False
                break
            cand = [prev[-1]] + pulled
            txt = " ".join((x["w"] if isinstance(x, dict) else x)
                           for x in cand + groups[-1])
            if fnt.getlength(txt) > SUB_WRAP_W:
                ok = False
                break
            pulled = cand
            prev = prev[:-1]
        if not ok:
            break
        groups[-2] = prev
        groups[-1] = pulled + groups[-1]
    return groups


def cue_lines(words):
    """Estimate how many ASS lines a cue wraps to (libass wraps at
    PlayResX - MarginL - MarginR = 1080-84-84 = 912px, 60px ExtraBold).
    With width-aware chunking this is always 1; the 2-line branch in
    build_ass is kept only as a safety net (pill grows upward).
    """
    fnt = F_XBOLD(SUB_FONT_PX)
    lines, cur = 1, ""
    for w in words:
        t = (cur + " " + w).strip()
        if fnt.getlength(t) <= SUB_WRAP_W or not cur:
            cur = t
        else:
            lines += 1
            cur = w
    return lines


def rounded_rect_path(x0, y0, x1, y1, r):
    """ASS p1 drawing path for a rounded rectangle (libass drawing
    commands; k = 0.5523 arc approximation). Coordinates are integers.
    """
    k = int(round(r * 0.5523))
    return ("m %d %d l %d %d b %d %d %d %d %d %d l %d %d b %d %d %d %d %d %d "
            "l %d %d b %d %d %d %d %d %d l %d %d b %d %d %d %d %d %d" % (
                x0 + r, y0, x1 - r, y0,
                x1 - r + k, y0, x1, y0 + r - k, x1, y0 + r,
                x1, y1 - r,
                x1, y1 - r + k, x1 - r + k, y1, x1 - r, y1,
                x0 + r, y1,
                x0 + r - k, y1, x0, y1 - r + k, x0, y1 - r,
                x0, y0 + r,
                x0, y0 + r - k, x0 + r - k, y0, x0 + r, y0))


def build_ass(seg, words, spans, ass_path):
    """Karaoke .ass for one segment (V3.2 SUBTITLES — layout/labels/sync
    unchanged from V3.1).

    V3.2 subtitle spec (measured, see brand.json broadcast_frame_v3_2):
    Be Vietnam Pro ExtraBold 60px, pill x60-1020 (960w) y1605-1709
    (104px, 1 line — pill bottom y1709 unchanged), padding 24px/side,
    wrap width 912px, cues chunked BY MEASURED WIDTH (max 5 words AND
    width <= 912px) so EVERY cue is 1 line. Pill fill navy (10,20,50)
    at alpha 0x10 (94% opaque, was 0x20/87.5% in V3.1): white text
    contrast 18.1:1, yellow #F59E0B 8.4:1 (WCAG AAA); even composited
    over a pure-white photo the ratios stay 15.7:1 / 7.3:1. Outline 4
    + Shadow 2, keyword highlight YELLOW #F59E0B, karaoke sung word
    yellow. ScaleX=154 + cue-end clamp UNCHANGED (libass quirks, V3.1).
    """
    abs_start = seg["abs_start_ms"]
    rend = seg["rendered_s"]
    # --- subtitle events: only THIS block's words overlapping this segment
    seg_words = [w for w in words
                 if w.get("block") == seg["block"]
                 and w["end_ms"] >= abs_start
                 and w["start_ms"] <= abs_start + rend * 1000]
    events = []
    for grp in chunk_words(seg_words):
        start = (grp[0]["start_ms"] - abs_start) / 1000.0
        end = (grp[-1]["end_ms"] - abs_start) / 1000.0 + 0.02
        if end <= 0 or start >= rend:
            continue
        start = max(0.0, start)
        end = min(rend, end)
        parts = []
        for wd in grp:
            cs = max(1, int(round((wd["end_ms"] - wd["start_ms"]) / 10.0)))
            wtxt = wd["w"]
            if wd.get("hl"):
                # yellow highlight word (\c ... \c reset to white after it)
                parts.append("{\\kf%d}{\\c&H0B9EF5&}%s{\\c&HFFFFFF&}" % (cs, wtxt))
            else:
                parts.append("{\\kf%d}%s" % (cs, wtxt))
        # pill geometry for this cue: line height 72px (60px * 1.2),
        # pill bottom fixed at y1709, height 104 (1 line) — safety net:
        # a 2-line cue (should not happen with width-aware chunking)
        # grows the pill upward by one line height.
        nlines = cue_lines([wd["w"] for wd in grp])
        pill_h = PILL_H + (nlines - 1) * SUB_LINE_H
        pill_y0 = PILL_Y1 - pill_h
        pill = rounded_rect_path(PILL_X0, pill_y0, PILL_X1, PILL_Y1, 20)
        # centre the text vertically in the pill
        pad = (pill_h - nlines * SUB_LINE_H) / 2
        margin_v = int(round(1920 - (PILL_Y1 - pad)))
        events.append((start, end, margin_v, pill, " ".join(parts)))
    # LIBASS COLLISION FIX (found 15/11/2026): consecutive cues overlapped
    # by ~0.02s (TTS word timestamps overlap slightly + the +0.02s tail
    # above). libass treats ANY time overlap as a collision and shifts the
    # later cue up ~100px for its WHOLE duration — e.g. roundup tin3 cue 2
    # "Hà Nội xóa tên Trịnh Văn" rendered at y1564 instead of y1668,
    # above its pill. Clamp each cue's end to the next cue's start so cues
    # never overlap (end == next start is fine: [start, end) intervals).
    for i in range(len(events) - 1):
        st, en, mv, pill, txt = events[i]
        nxt = events[i + 1][0]
        if en > nxt:
            events[i] = (st, max(nxt, st + 0.01), mv, pill, txt)
    # --- progress-bar drawing events (0.1s steps, grouped while identical)
    n = len(spans)
    seg_w = (906 - 10 * (n - 1)) / n
    prog = []
    step = 0.1
    t = 0.0
    cur = None  # (widths tuple, start)
    def flush(end_t):
        nonlocal cur
        if cur is None:
            return
        widths, st = cur
        rects = []
        for k, wd in enumerate(widths):
            if wd >= 1:
                x0 = PROG_X0 + k * (seg_w + 10)
                rects.append("m %.0f %d l %.0f %d l %.0f %d l %.0f %d"
                             % (x0, PROG_Y0, x0 + wd, PROG_Y0,
                                x0 + wd, PROG_Y1, x0, PROG_Y1))
        if rects:
            txt = ("{\\an7\\pos(0,0)\\p1\\1c&H4542F4&\\1a&H00&}"
                   + " ".join(rects) + "{\\p0}")
            prog.append((st, end_t, txt))
        cur = None
    while t < rend:
        audio_ms = abs_start + t * 1000
        widths, _ = bar_widths(audio_ms, spans)
        key = tuple(round(x) for x in widths)
        if cur is None:
            cur = (key, t)
        elif cur[0] != key:
            flush(t)
            cur = (key, t)
        t = round(t + step, 3)
    flush(rend)

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        # V3.2 BROADCAST: ExtraBold 60px, BorderStyle 1 = no per-cue box
        # (the pill is drawn per cue as a vector event), Outline 4 +
        # Shadow 2, MarginL 84 / MarginR 84 (wrap width 912, centred
        # in the pill x60-1020), MarginV 227 default (per-event
        # override centres each cue in its pill). Primary=yellow (sung),
        # Secondary=white (unsung) for karaoke fill.
        # LIBASS QUIRK (measured 15/11/2026): ffmpeg's subtitles/libass
        # renders Be Vietnam Pro horizontally compressed by exactly
        # 0.649x (verified at 48px: 504px vs Pillow/drawtext 776px, and
        # at 64px in V3: 672px vs 1035px; drawtext/FreeType is correct,
        # so it is libass-specific, not the font). ScaleX=154
        # (= 100/0.649) restores the true glyph width, so Pillow-based
        # wrap/line predictions match the render again.
        "Style: Default,Be Vietnam Pro ExtraBold,60,&H000B9EF5,&H00FFFFFF,&H00240F07,"
        "&H00000000,0,0,0,0,154,100,0,0,1,4,2,2,84,84,227,1",
        "Style: Progress,Be Vietnam Pro,20,&H00FFFFFF,&H00FFFFFF,&H00000000,"
        "&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
        "Effect, Text",
        # background track: gray over the whole segment (V3.1 y1724-1736)
        "Dialogue: 0,0:00:00.00,%s,Progress,,0,0,0,,{\\an7\\pos(0,0)\\p1"
        "\\1c&H846B5A&\\1a&H00&}m 87 1724 l 993 1724 l 993 1736 l 87 1736{\\p0}"
        % ass_time(rend),
    ]
    for (st, en, txt) in sorted(prog, key=lambda e: e[0]):
        lines.append("Dialogue: 0,%s,%s,Progress,,0,0,0,,%s"
                     % (ass_time(st), ass_time(en), txt))
    for (st, en, mv, pill, txt) in events:
        # pill background (Layer 0) + karaoke text (Layer 1), same window.
        # V3.2: pill alpha 0x10 = 94% opaque (was 0x20/87.5% in V3.1).
        lines.append("Dialogue: 0,%s,%s,Progress,,0,0,0,,{\\an7\\pos(0,0)"
                     "\\p1\\1c&H32140A&\\1a&H10&}%s{\\p0}"
                     % (ass_time(st), ass_time(en), pill))
        lines.append("Dialogue: 1,%s,%s,Default,,84,84,%d,,%s"
                     % (ass_time(st), ass_time(en), mv, txt))
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return len(events), len(prog)

# ---------------------------------------------------------------- planning
def plan_segments(vkey, cfg, timeline, manifest):
    """Split timeline blocks into photo sub-segments (audio-first, V3).

    SYNC FIX vs V2: V2 computed each segment's output start as the running
    sum of SPANS, ignoring the 0.25s pauses between blocks — every
    transition ran early, worse by exactly 250ms per boundary. V3 derives
    every xfade offset directly from the TRUE audio start of the next
    segment (timeline block start_ms, which in V3 is the first-speech
    instant because phrase audios are silence-trimmed):
      * block change : offset = audio_start_ms/1000 - 0.25
                       (transition runs wholly inside the pause and ends
                       exactly when the new block starts speaking)
      * photo change inside a block: offset = span_start (no -0.25s)
    Rendered durations follow from the offsets:
      rendered[i] = (offset[i+1] + 0.25) - offset[i]; last = total - offset[-1]
    so the xfade chain total still equals the audio total. Frame rounding
    (Bresenham) keeps the error under half a frame (~17ms).
    Returns list of segment dicts with audio spans, ideal rendered
    durations and frame counts.
    """
    vdir = os.path.join(OUTROOT, cfg["dir"])
    photos = {p["file"]: p for p in manifest["photos"]}
    blocks = timeline["blocks"]
    total_ms = timeline["total_ms"]
    total_s = total_ms / 1000.0
    segs = []
    for bi, blk in enumerate(blocks):
        bid = blk["id"]
        if bid == "outro":
            segs.append({
                "block": bid, "bi": bi, "photo": None,
                "audio_start_ms": blk["start_ms"],
                "span_ms": blk["duration_ms"],
                "badge": None, "headline": None,
                "hl_words": set(), "hl_color": CYAN,
                "is_last": True, "b": bi,
            })
            continue
        ph_list, badge, headline, hl_words, hl_color = cfg["blocks"][bid]
        n = len(ph_list)
        base_span = blk["duration_ms"] // n
        for k, ph in enumerate(ph_list):
            span = (blk["duration_ms"] - base_span * (n - 1)
                    if k == n - 1 else base_span)
            segs.append({
                "block": bid, "bi": bi, "photo": ph,
                "audio_start_ms": blk["start_ms"] + base_span * k,
                "span_ms": span,
                "badge": badge, "headline": headline,
                "hl_words": hl_words, "hl_color": hl_color,
                "ribbon": RIBBONS.get(bid),
                "is_last": False, "b": bi,
            })
    # --- V3 offsets from TRUE audio starts (not from span sums) ---
    offsets = [0.0]
    for i in range(1, len(segs)):
        a_s = segs[i]["audio_start_ms"] / 1000.0
        if segs[i]["block"] != segs[i - 1]["block"]:
            offsets.append(a_s - TRANS)   # block change: inside the pause
        else:
            offsets.append(a_s)           # intra-block photo change
    for i, s in enumerate(segs):
        if i < len(segs) - 1:
            s["rendered_ideal"] = (offsets[i + 1] + TRANS) - offsets[i]
        else:
            s["rendered_ideal"] = total_s - offsets[i]
        assert s["rendered_ideal"] > 0.5,             f"segment {i} ({s['block']}) rendered_ideal {s['rendered_ideal']:.3f}s"
    # Bresenham frame allocation over cumulative ideal ends
    cum = 0.0
    prev_frames = 0
    for s in segs:
        cum += s["rendered_ideal"]
        tot_frames = int(round(cum * FPS))
        s["frames"] = tot_frames - prev_frames
        prev_frames = tot_frames
        s["rendered_s"] = s["frames"] / FPS
    # actual output-time start of each segment (xfade offsets)
    acc = 0
    for i, s in enumerate(segs):
        s["abs_start_ms"] = acc * 1000.0 / FPS - 1000.0 * TRANS * i
        acc += s["frames"]
    # sanity: frame-derived offsets must match the audio-derived ones
    for i, s in enumerate(segs):
        assert abs(s["abs_start_ms"] / 1000.0 - offsets[i]) < 0.05, \
            f"segment {i} abs_start {s['abs_start_ms']:.0f}ms != offset {offsets[i]*1000:.0f}ms"
    s_total = sum(s["frames"] for s in segs) / FPS - TRANS * (len(segs) - 1)
    assert abs(s_total - total_ms / 1000.0) < 0.05, \
        f"planned video {s_total:.3f}s != audio {total_ms/1000:.3f}s"
    return segs, photos


# ---------------------------------------------------------------- rendering
def render_segment(vkey, cfg, seg, idx, workdir, photos, spans, all_words):
    vdir = os.path.join(OUTROOT, cfg["dir"])
    rend = seg["rendered_s"]
    frames = seg["frames"]
    tag = f"seg{idx:02d}_{seg['block']}"
    if seg["photo"]:
        ph = photos[seg["photo"]]
        src_tag = SOURCE_OVERRIDES.get(seg["photo"], ph["source_name"])
        crop_p = crop_photo(ph["local_path"], os.path.join(workdir, tag + "_crop.jpg"))
        base = base_frame(ph["local_path"], seg["badge"], seg["headline"],
                          seg["hl_words"], seg["hl_color"])
        base_p = os.path.join(workdir, tag + "_base.png")
        base.save(base_p)
        tag_p = tag_png("Ảnh: " + src_tag, os.path.join(workdir, tag + "_tag.png"))
        ribbon_p = ribbon_png(seg["ribbon"],
                              os.path.join(workdir, tag + "_ribbon.png"),
                              trophy=(vkey == "breaking"))
    else:
        base = base_frame(None, None, None, set(), CYAN, outro=True,
                          question=cfg["outro_question"])
        base_p = os.path.join(workdir, tag + "_base.png")
        base.save(base_p)
        tag_p = None
        ribbon_p = None
    ass_p = os.path.join(workdir, tag + ".ass")
    n_ev, n_prog = build_ass(seg, all_words, spans, ass_p)
    out_p = os.path.join(workdir, tag + ".mp4")

    inputs = []
    fc = []
    if seg["photo"]:
        # V3.1 BROADCAST: full-bleed photo (no mask, no glow border).
        # Inputs: 0=crop, 1=base, 2=source tag, 3=event ribbon.
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", crop_p]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", base_p]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", tag_p]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", ribbon_p]
        spanf = max(2, int(round(seg["span_ms"] / 1000.0 * FPS)))
        fc.append("[0:v]zoompan=z='min(1.07,1+0.07*on/%d)':d=1:s=1080x897"
                  ":fps=30,format=yuv420p[stage]" % (spanf - 1))
        fc.append("[1:v][stage]overlay=0:305[bg]")
        fc.append("[bg][2:v]overlay=0:0[tagged]")
        fc.append("[tagged][3:v]overlay=0:0[ribbon]")
        fc.append("[ribbon]subtitles=%s:fontsdir=%s[out]" % (ass_p, FONTS_DIR))
    else:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", base_p]
        masc = os.path.join(BRANDING, "mascot", "expressions",
                            "exp10_ket_thuc.png")
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", masc]
        # V3 outro: mascot TIN appears at outro second 0, centred under
        # the CTA pill (x centred, y 880, height 460).
        fc.append("[1:v]scale=-2:460[masc]")
        fc.append("[0:v][masc]overlay='(W-w)/2':880[v]")
        fc.append("[v]subtitles=%s:fontsdir=%s[out]" % (ass_p, FONTS_DIR))
    cmd = (["ffmpeg", "-y", "-v", "error"] + inputs +
           ["-filter_complex", ";".join(fc),
            "-map", "[out]", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-frames:v", str(frames), "-an", "-threads", "2", out_p])
    print(f"  [{vkey}] {tag}: photo={seg['photo']} span={seg['span_ms']}ms "
          f"frames={frames} ass_events={n_ev} prog_events={n_prog}", flush=True)
    run(cmd, f"segment {tag}")
    got = ffprobe_dur(out_p)
    assert abs(got - rend) < 0.06, f"{tag} duration {got} != {rend}"
    return out_p


def assemble(vkey, cfg, seg_paths, segs, total_s):
    vdir = os.path.join(OUTROOT, cfg["dir"])
    n = len(seg_paths)
    inputs = []
    for p in seg_paths:
        inputs += ["-i", p]
    audio = os.path.join(vdir, "audio", "full.mp3")
    inputs += ["-i", audio]
    fc = []
    prev = "[0:v]"
    for i in range(1, n):
        off = segs[i]["abs_start_ms"] / 1000.0
        out = f"[x{i}]" if i < n - 1 else "[xf]"
        fc.append(f"{prev}[{i}:v]xfade=transition=slideleft:duration=0.25"
                  f":offset={off:.3f}{out}")
        prev = out
    fc.append("[xf]tpad=stop_duration=0.2:stop_mode=clone,format=yuv420p[vout]")
    final = os.path.join(vdir, "final.mp4")
    cmd = (["ffmpeg", "-y", "-v", "error"] + inputs +
           ["-filter_complex", ";".join(fc),
            "-map", "[vout]", "-map", f"{n}:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-t", f"{total_s:.3f}",
            "-movflags", "+faststart", "-threads", "2", final])
    print(f"  [{vkey}] assembling {n} segments -> {final}", flush=True)
    run(cmd, f"assemble {vkey}")
    return final


# ---------------------------------------------------------------- outputs
def write_timeline_visual(vkey, cfg, timeline, segs, photos, path):
    blocks = []
    for blk in timeline["blocks"]:
        bid = blk["id"]
        bsegs = [s for s in segs if s["block"] == bid]
        phs = []
        for s in bsegs:
            if not s["photo"]:
                continue
            ph = photos[s["photo"]]
            phs.append({
                "file": s["photo"],
                "source_tag": "Ảnh: " + SOURCE_OVERRIDES.get(
                    s["photo"], ph["source_name"]),
                "caption": ph.get("caption", ""),
                "start_ms": s["audio_start_ms"],
                "end_ms": s["audio_start_ms"] + s["span_ms"],
            })
        if bid == "outro":
            headline, badge = None, None
        else:
            _, badge, headline, _, _ = cfg["blocks"][bid]
        blocks.append({
            "id": bid, "start_ms": blk["start_ms"], "end_ms": blk["end_ms"],
            "duration_ms": blk["duration_ms"],
            "headline": headline, "badge": badge[0] if badge else None,
            "photos": phs,
        })
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"video": vkey, "total_ms": timeline["total_ms"],
                   "total_s": timeline["total_ms"] / 1000.0,
                   "blocks": blocks}, f, ensure_ascii=False, indent=2)


CAPTIONS = {
    "breaking": """🔴 TIN NÓNG: U23 VIỆT NAM VÔ ĐỊCH GIẢI U23 GIA LAI VTV CUP 2026! 🏆

Phút 48, sân Pleiku như nổ tung: Minh Tâm sút căng gỡ hòa 1-1 trước U23 Qatar. Chỉ cần hòa là vô địch — và thầy trò HLV Đinh Hồng Vinh đã làm được!

🇻🇳 Hành trình vô địch:
✅ Thắng Thái Lan 3-0
✅ Thắng Singapore 1-0
🤝 Hòa Qatar 1-1
🏆 Vô địch với 7 điểm, hơn Qatar 2 điểm

⭐ Minh Tâm ghi 3 trong 5 bàn của đội — và nhận thưởng 100.000 USD (khoảng 2,6 tỉ đồng) cho chức vô địch.

HLV Đinh Hồng Vinh gọi đây là bước đệm cho tương lai của U23 Việt Nam.

👉 Theo bạn, Minh Tâm có xứng đáng là cầu thủ hay nhất giải? Bình luận bên dưới! 👇

📌 Nguồn: Tuổi Trẻ, VnExpress, VTC News (14/11/2026)
📷 Ảnh trong video là ảnh thật từ báo chí (xem tag nguồn trong từng khung hình).

#U23VietNam #MinhTam #VTVcup #GiaLaiVTVCup #BongDaVietNam #U23 #TinNong #NhipTin24H #TheThao""",
    "roundup": """4 TIN TỐI 14/11 — TÓM TẮT TRONG 41 GIÂY ⏱️

1️⃣ Pháp luật: Công an TP.HCM khởi tố TikToker "A Tý TikTok" vì đăng video hướng dẫn mua bán, sử dụng ma túy.
2️⃣ An toàn: Nổ cửa hàng gas đường Bùi Văn Ba (TP.HCM) trưa 13/11 — 2 người tử vong, 10 người bị thương, 2 căn nhà sập hoàn toàn. Đường vẫn phong tỏa để di dời bình gas.
3️⃣ Kinh tế: Đoàn Luật sư Hà Nội xóa tên ông Trịnh Văn Quyết và bà Hương Trần Kiều Dung vì chứng chỉ hành nghề bị thu hồi sau khi bị kết án.
4️⃣ Đối ngoại: Chủ tịch nước Tô Lâm hội kiến Chủ tịch Thượng viện Campuchia Hun Sen.

Tin nào bạn quan tâm nhất? Bình luận bên dưới nhé 👇

Nguồn: Tuổi Trẻ • Dân Trí • Thanh Niên • Công an TP.HCM
📷 Ảnh trong video là ảnh thật từ báo chí (xem tag nguồn trong từng khung hình).
Tin nóng, chuẩn xác — theo dõi NHỊP TIN 24H để cập nhật 2 Reels mỗi ngày, lúc 12h trưa và 20h tối.

#NhipTin24H #TinNong #TinTuc #ThoiSu #ATyTikTok #BuiVanBa #TrinhVanQuyet #ToLam #HunSen #TinTuc24h #Vietnam""",
}

STILLS = {
    # name -> (t_v3_1, t_v2) ; v2 times stay inside the V2 durations
    "breaking": [("hook_00s", 0.1, 0.1), ("development_mid", 25.0, 30.0),
                 ("outro", 42.0, 54.0)],
    "roundup": [("tin1", 4.0, 8.0), ("tin2", 15.0, 22.0),
                ("tin3", 24.0, 35.0), ("tin4", 31.0, 44.0),
                ("outro", 38.0, 54.0)],
}

V1_DIR = {"breaking": "2026-11-15-breaking-v2", "roundup": "2026-11-15-roundup-v2"}


def grab_stills(vkey, final, stills_dir):
    os.makedirs(stills_dir, exist_ok=True)
    v1_final = os.path.join(OUTROOT, V1_DIR[vkey], "final.mp4")
    for name, t2, t1 in STILLS[vkey]:
        for tag, src, t in (("v3_2", final, t2), ("v2", v1_final, t1)):
            out = os.path.join(stills_dir, f"{tag}_{name}.png")
            run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.1f}", "-i", src,
                 "-frames:v", "1", out], f"still {tag}_{name}")
    return sorted(os.listdir(stills_dir))


def build_video(vkey):
    cfg = VIDEOS[vkey]
    vdir = os.path.join(OUTROOT, cfg["dir"])
    workdir = os.path.join(vdir, "work")
    os.makedirs(workdir, exist_ok=True)
    timeline = json.load(open(os.path.join(vdir, "audio", "timeline.json"),
                              encoding="utf-8"))
    manifest = json.load(open(os.path.join(vdir, "photos", "photos_manifest.json"),
                              encoding="utf-8"))
    segs, photos = plan_segments(vkey, cfg, timeline, manifest)
    # news-item spans for the progress bar
    blocks = {b["id"]: b for b in timeline["blocks"]}
    if vkey == "breaking":
        spans = [(blocks["hook"]["start_ms"], blocks["ending"]["end_ms"])]
    else:
        spans = [(blocks[f"tin{i}"]["start_ms"], blocks[f"tin{i}"]["end_ms"])
                 for i in (1, 2, 3, 4)]
    all_words = []
    for b in timeline["blocks"]:
        _, _, _, hl_words, _ = cfg["blocks"][b["id"]] if b["id"] != "outro" else (None, None, None, set(), None)
        for w in b.get("words", []):
            ww = dict(w)
            ww["block"] = b["id"]
            ww["hl"] = w["w"].strip(".,:;!?\"'\u201d") in hl_words
            all_words.append(ww)
    print(f"[{vkey}] {len(segs)} segments, audio {timeline['total_ms']}ms, "
          f"news spans={spans}", flush=True)
    seg_paths = []
    for i, seg in enumerate(segs):
        seg_paths.append(render_segment(vkey, cfg, seg, i, workdir, photos,
                                        spans, all_words))
    final = assemble(vkey, cfg, seg_paths, segs, timeline["total_ms"] / 1000.0)
    write_timeline_visual(vkey, cfg, timeline, segs, photos,
                          os.path.join(vdir, "timeline_visual.json"))
    with open(os.path.join(vdir, "caption.txt"), "w", encoding="utf-8") as f:
        f.write(CAPTIONS[vkey] + "\n")
    stills = grab_stills(vkey, final, os.path.join(vdir, "stills"))
    print(f"[{vkey}] DONE -> {final}  stills: {len(stills)}", flush=True)
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", choices=["breaking", "roundup", "all"],
                    required=True)
    args = ap.parse_args()
    keys = ["breaking", "roundup"] if args.video == "all" else [args.video]
    for k in keys:  # sequential on purpose (low free RAM)
        build_video(k)


if __name__ == "__main__":
    main()
