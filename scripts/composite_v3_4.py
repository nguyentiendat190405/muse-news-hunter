#!/usr/bin/env python3
"""composite_v3_4.py — V3.4 SHARPNESS FIX for NHIP TIN 24H (MUSE NEWS HUNTER).

V3.3 = composite_v3_2.py with ONLY the subtitle engine + locked assets
changed (15/11/2026, Olivia: V3.2 subs "dang bi bop chieu dai chu").
Everything else — audio, sync, Ken Burns, headline banner, photo stage,
ribbons (gold trophy kept: Olivia has not chosen gold/silver yet),
source tag, progress bar, outro, voice vdc_2561 — is UNTOUCHED.

WHAT CHANGED (vs V3.2):
  * CUE = WHOLE SENTENCE. 1 sentence = 1 cue = 1 line, NEVER split
    mid-sentence. Sentences split on . ! ? … in the narration words
    (timeline.json). Timing per cue = its words' audio span (start of
    first word -> end of last word + 20ms, clamped to the next cue).
  * NO libass TEXT anymore. V3.1 measured libass rendering Be Vietnam
    Pro 0.649x horizontally compressed; V3.2 compensated with
    ScaleX=154 — that IS the "bop chieu dai chu" Olivia sees. ScaleX
    is BANNED for V3.3. Subtitles are now rendered by Pillow drawtext
    into per-cue transparent overlay PNGs (WYSIWYG: the pixels ARE the
    measurement) and composited with ffmpeg overlay
    enable='between(t,...)'. No ScaleX anywhere in this file.
  * FONT LADDER 60 -> 56 -> 52 -> 48px (Be Vietnam Pro ExtraBold),
    measured with real Pillow getlength; the largest size whose advance
    fits the 952px inner width wins. A sentence that fits NO 1-line size
    falls back to TWO LINES (coordinator decision (b), 15/11/2026):
    balanced word-boundary wrap at 52px, else 48px; the pill grows
    UPWARD only (bottom fixed y1709, top ~y1540 at 52px / ~y1545 at
    48px), never touching the white banner (ends y1450) or the progress
    bar (y1724). A sentence that fits neither 1 line nor 2 lines at
    48px falls back to THREE LINES (coordinator decision, 15/11/2026):
    balanced word-boundary wrap at 52px, else 48px; pill top y1475 at
    52px (height 234) / y1485 at 48px (height 224), still clear of the
    banner (gap >= 25px). ONE exception: roundup/tin3 (the longest
    sentence) fits 3 lines at 48px ONLY in a widened pill x16-1064
    (padding 16px/side, inner 1016px, text centred x540); every other
    cue keeps the standard pill x40-1040. The sentence itself is NEVER
    split into two cues and NEVER shrunk below 48px. A sentence that
    fits neither 1, 2 nor 3 lines at 48px is STILL a blocker (renderer
    refuses, cue table flags it) — none remain in V3.3 (28/28 fit).
  * PILL (measured on Olivia's sample image-1): x40-1040 y1605-1709
    (1000x104, radius 20), fill dark navy (12,19,35) 94% opaque,
    red bar left (x76-88 y1623-1690, #FB3A3D), text WHITE only — the
    V3.2 yellow keyword/karaoke highlight is REMOVED (karaoke is now
    timing only: the whole sentence appears at once). Text centred
    in [red_bar_right, pill_right] (cx 564).
  * LOCKED ASSETS (prepared by the asset worker; referenced, not
    created here): branding/background_official.png (1080x1920 globe
    background, replaces the plain-navy background), branding/
    logo_lockup_official.png (top band + outro, fit width 443 = x81-524,
    top y125, height ~89 at the asset's native ratio 4.95),
    branding/badge_tin_nong_official.png (breaking top-right badge,
    fit height 60, right edge x1016, top y130). Roundup category badges stay
    TEXT as in V3.2 (no TIN NONG pill on non-hot stories).
  * The ASS file now carries ONLY the progress bar (vector rectangles
    — no text, so the libass quirk cannot touch it).
SYNC: unchanged — audio reused untouched; cue timing from timeline.json.
Usage:
  python3 composite_v3_4.py --video breaking
  python3 composite_v3_4.py --video roundup
  python3 composite_v3_4.py --video all
"""
# ---------------------------------------------------------------- V3.4
# V3.4 SHARPNESS FIX (15/11/2026, Olivia: V3.3 "chu hoi mo" — dau i/o
# khong sac, tag nguon nho mem, anh cau thu hoi mem; logo + badge tren
# top band thi net). CHI doi cach render cho net — KHONG doi noi dung,
# vi tri, co chu, mau sac, audio, timing/sync (audio V3 tai dung
# nguyen ven, cue timing tu timeline.json nhu V3.3).
#
# CHAN DOAN V3.3 (do bang so, xem bao cao v3.4 — khong doan):
#   * Chu (headline/phu de/logo/badge): render Pillow o native
#     1080x1920 (KHONG co buoc res thap) — nhung chi 1x, khong
#     supersample: canh glyph co ramp AA ~1-2px, dau tieng Viet nho
#     (~6-8px) bi mem. Encode CRF18 an them: headline LapVar
#     -4.7%, phu de -3.6%, logo -7.5%, badge -10.2% (PNG -> final).
#     NHUNG: do them 15/11 — 2x supersample + LANCZOS downscale
#     TRAN (khong USM) con do MEM HON 1x truc tiep (phu de 56px
#     LapVar 2459 vs 3170) vi FreeType hinting snap 1x; chi 2x +
#     USM (r1, p120, t2) moi that su net hon 1x (+31% LapVar).
#     => down2() bat buoc kem USM (xem ham).
#   * Tag nguon 28px Regular la nan nhan lon nhat cua encode:
#     LapVar -34.2% (16150 -> 10621), ramp canh rong them +35%.
#   * Anh: nguon mem san (hero u23_minh_tam LapVar goc chi 99.2) +
#     crop LANCZOS 1 lan + JPEG q92 + zoompan toi 1.07 + CRF18:
#     vung mat -20.4% LapVar (203.0 crop -> 161.5 final). Anh
#     720x480 (u23_celebration) bi upscale ~1.87x truoc zoompan
#     (tong ~2.0x) — mem nhat.
#   * Nen: chi upscale 1 lan LANCZOS 941x1672 -> 1080x1920 (da lam
#     san trong background_official.png); trong render KHONG upscale
#     lai. LapVar vung cau 49-57 — texture mem theo thiet ke, Olivia
#     khong phan nan; khong sua.
#   * Encode kep CRF18 (segment veryfast + assemble medium) chi an
#     them ~0.6% so voi encode 1 lan — thu pham chinh KHONG phai
#     encode kep ma la render 1x + CRF18 + upscale anh.
#
# THAY DOI V3.4 (chi tiet trong tung ham):
#   1. MOI layer chu/vector Pillow (headline banner, phu de, tag
#      nguon, ribbon, hot label, outro) ve o 2160x3840 (SS=2) roi
#      downscale LANCZOS 1 lan + UnsharpMask (r1, p120, t2) ve
#      1080x1920 (down2). Do layout (wrap, fit) van do o 1x —
#      line-break, vi tri, co chu KHONG doi. USM la bat buoc:
#      2x tran do mem hon 1x (xem CHAN DOAN).
#   2. Anh: LANCZOS + UnsharpMask nhe sau crop (radius 2, percent
#      70, threshold 3) + JPEG q95 (was q92); Ken Burns bi CAP theo
#      ti le upscale that: cover_scale<=1.15 -> 1.07; <=1.30 -> 1.03;
#      >1.30 -> 1.00 (khong zoom — dung format thay zoompan).
#   3. Nen: dung thang background_official.png 1080x1920, KHONG
#      resize trong render (assert size).
#   4. Encode: CRF 16 ca 2 pass (segment + assemble). Test A/B
#      seg00_hook: CRF16 nang hon CRF18 +36.7% (2,232,916 vs
#      1,633,145 bytes, video-only); full-video delta do o buoc
#      render (du kien +~30-40%, 13.4MB -> ~18MB).
#   5. Headline banner: doc tu branding/headline_banner_official.png
#      (2025x450) + luat dien chu tu output/v3.4-qa/
#      banner_geometry.json (DA CO 15/11, 15:03 — loader parse
#      placement + cong thuc canh white-field + auto-fit 76->48
#      step -2, lh 1.2, moi dong can giua theo row-center rieng);
#      neu file mat thi dung BANNER_FALLBACK do that + in canh bao
#      (renderer KHONG crash).
#
# RESIZE AUDIT (toan bo resize trong file nay — khong con
# resize-noi-resize):
#   * background_official.png: 0 resize (assert 1080x1920).
#   * logo_lockup_official.png 1965x397 -> 443w: 1x LANCZOS
#     downscale (paste_logo). badge 2038x419 -> h60: 1x LANCZOS
#     downscale (draw_top_band). Ca 2 la asset raster goc lon hon
#     hien thi — KHONG supersample (vo nghia).
#   * headline banner asset 2025x450 -> 1080x240: 1x LANCZOS
#     downscale (draw_headline_banner). Text tren banner ve rieng
#     o 2x, KHONG lay chu tu asset.
#   * text/vector layers (headline, sub pill, tag, ribbon, hot
#     label, outro): ve 2x -> 1x LANCZOS downscale + UnsharpMask
#     (r1, p120, t2) trong down2(). KHONG co buoc res nao khac.
#   * trophy vector: ve 4x -> 1x LANCZOS (trophy_layer, nhu V3.2).
#   * photo: cover resize LANCZOS 1x -> crop -> UnsharpMask (khong
#     resize) -> JPEG q95. zoompan: 1 scale/pass (bi cap, hoac bo
#     han khi zoom cap = 1.00). Mascot outro: ffmpeg scale 1x
#     downscale 1085x1345 -> h460.
#   * progress bar: vector ASS, khong resize. xfade assemble:
#     khong scale. cover_resize(): DEAD CODE (khong ai goi) — giu
#     lai de tham chieu, khong nam trong pipeline.

import argparse
import json
import math
import os
import re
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
LOGO_X, LOGO_Y, LOGO_W = 81, 125, 443  # V3.3 official lockup: fit width 443 (x81-524), top y125
LOGO_FILE = "logo_lockup_official.png"  # branding/logo_lockup_official.png (1965x397, ratio 4.95)
BG_FILE = "background_official.png"     # branding/background_official.png (1080x1920)
BADGE_FILE = "badge_tin_nong_official.png"  # branding/badge_tin_nong_official.png
BADGE_H = 60                            # badge fit height; right edge x1016, top y130
HOTLABEL_X_END = 1016               # "TIN NONG" right edge (sample x1016)
BANNER_Y0, BANNER_Y1 = 1196, 1450   # white headline banner (full-width)
HEADLINE_TEXT_X0, HEADLINE_TEXT_X1 = 70, 1010
# V3.3 SUBTITLES (15/11/2026, Olivia: V3.2 subs "dang bi bop chieu dai
# chu" — the width-aware chunking split the 7-word hook sentence in two,
# and libass ScaleX=154 squeezed the glyphs). V3.3 RULES:
#   * 1 sentence = 1 cue = 1 line, NEVER split mid-sentence (split on
#     . ! ? … only). Font ladder 60 -> 56 -> 52 -> 48px, measured with
#     REAL Pillow getlength (Be Vietnam Pro ExtraBold); largest size
#     whose advance fits the 952px inner width wins. A sentence that
#     fits at NO 1-line size falls back to TWO LINES (coordinator
#     decision (b)): balanced word-boundary wrap at 52px, else 48px —
#     the sentence stays ONE cue, shown on 2 lines, pill growing
#     upward (bottom fixed y1709). A sentence that fits neither 1 nor
#     2 lines at 48px is a BLOCKER (renderer refuses, cue table flags
#     it) — never split, never shrink below 48px.
#   * NO libass text: subtitles are Pillow-drawn overlay PNGs
#     (WYSIWYG — drawtext IS the render, no ScaleX anywhere).
#   * Pill geometry MEASURED on Olivia's sample image-1 (pill crop,
#     2x): pill x40-1040 y1605-1709 (1000x104, radius 20), fill dark
#     navy (12,19,35) at 94% opacity, red bar left (x76-88 y1623-1690,
#     #FB3A3D, inset like the sample), text WHITE only (V3.2 yellow
#     highlight REMOVED). Text is centred in [red_bar_right,
#     pill_right] (cx 564) — the sample centres the text in the space
#     right of the red bar, not in the full pill.
#   * Pill bottom y1709 UNCHANGED (progress bar y1724 untouched).
PILL_X0, PILL_X1 = 40, 1040          # subtitle pill (1000w, near full-width)
PILL_Y0, PILL_Y1 = 1605, 1709        # pill top/bottom (104px tall)
PILL_H = 104
PILL_PAD_X = 24                     # horizontal padding inside the pill
PILL_FILL = (12, 19, 35)            # dark navy, measured on sample image-1
PILL_ALPHA = 240                    # 240/255 = 94% opaque
RED_BAR = (76, 1623, 88, 1690)      # x0,y0,x1,y1 — measured on sample image-1
RED_BAR_COLOR = (251, 58, 61)       # #FB3A3D, measured on sample image-1
SUB_INNER_W = 952                   # 1040-88: text width available (cx 564)
SUB_TEXT_CX = 564                   # text centre x = (88+1040)/2
SUB_SIZES = (60, 56, 52, 48)        # font ladder (ExtraBold), largest fitting wins
SUB_SIZES_2LINE = (52, 48)          # 2-line fallback ladder (coordinator decision (b))
SUB_SIZES_3LINE = (52, 48)          # 3-line fallback ladder (coordinator decision, 15/11/2026)
SUB_LINE_H_FACTOR = 1.25            # line height = font_px * 1.25
# 2-line pill: bottom FIXED y1709; height = 1-line height (104) + one
# extra line height -> top y1540 at 52px (104+65=169), y1545 at 48px
# (104+60=164). Banner ends y1450 (gap >= 90px), progress bar y1724.
def pill_top_2line(font_px):
    return PILL_Y1 - (PILL_H + int(font_px * SUB_LINE_H_FACTOR))
# 3-line pill: bottom FIXED y1709; height = 104 + two extra line
# heights -> top y1475 at 52px (104+130=234, gap to banner 25px),
# y1485 at 48px (104+120=224, gap 35px). Banner ends y1450.
def pill_top_3line(font_px):
    return PILL_Y1 - (PILL_H + 2 * int(font_px * SUB_LINE_H_FACTOR))
# WIDENED PILL — exception for ONE cue only (coordinator decision):
# roundup/tin3, the longest sentence (28 words). Standard pill x40-1040
# (inner 952) cannot hold its 3-line wrap at 48px (max line 1001.9px);
# widened pill x16-1064, padding 16px/side -> inner 1016px, text
# centred x540 (centre of [32, 1048]). Red bar: the sample invariant
# is that text NEVER sits on the bar (text starts at the bar's right
# edge). With text centred x540 the widest line starts at x39, so the
# bar's usual 36px inset (x52-64) would put 434 white px ON the bar —
# measured on the first render. The bar position for the widened pill
# was not specified in the coordinator decision, so the renderer puts
# the bar at x27-39 (11px inset, right edge = widest line's left edge
# x39): pill geometry, inner width and text centring stay exactly as
# decided, and the no-overlap invariant holds (0 white px on the bar).
# No other cue uses this pill.
WIDE_PILL_X0, WIDE_PILL_X1 = 16, 1064
WIDE_INNER_W = 1016                 # 1064-16 - 2*16 padding
WIDE_TEXT_CX = 540                  # centre of [32, 1048]
WIDE_BAR_X0, WIDE_BAR_X1 = 27, 39  # right edge = widest line left (x39)
WIDE_PILL_TEXT = ("Đoàn Luật sư Hà Nội xóa tên Trịnh Văn Quyết và "
                  "Hương Trần Kiều Dung, vì chứng chỉ hành nghề bị "
                  "thu hồi sau khi bị kết án.")
PROG_Y0, PROG_Y1, PROG_X0, PROG_X1 = 1724, 1736, 87, 993
FPS = 30
SS = 2  # V3.4 supersample factor: text/vector layers drawn at 2160x3840
CRF_SEG = 16    # V3.4: was 18 (segment pass, preset veryfast kept)
CRF_FINAL = 16  # V3.4: was 18 (assemble pass, preset medium kept)


def ss_canvas():
    """Transparent 2160x3840 canvas for a supersampled text layer."""
    return Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))


def down2(img2x):
    """The ONLY resize a supersampled text layer ever goes through:
    single LANCZOS downscale 2160x3840 -> 1080x1920, PLUS a mild
    UnsharpMask. The USM is REQUIRED, not optional — measured
    15/11/2026: a 2x LANCZOS downscale alone measures SOFTER than
    1x direct Pillow rendering (subtitle 56px LapVar 2459 vs 3170;
    headline 74px 817 vs 1050) because FreeType hinting snaps 1x
    stems to the pixel grid while the downscale averages 2x2 blocks
    into 2px ramps. 2x + USM(r1, p120, t2) beats 1x on both metrics
    (subtitle 4142, headline 1371; +31% LapVar, mean edge grad
    185 vs 175) with true 2x glyph shapes (diacritics) and NO
    visible halo at 3x zoom (see output/v3.4-qa/ab/)."""
    assert img2x.size == (W * SS, H * SS), f"supersample canvas {img2x.size} != 2160x3840"
    out = img2x.resize((W, H), Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=1, percent=120,
                                              threshold=2))


def F2_XBOLD(s):
    return font("BeVietnamPro-ExtraBold.ttf", s * SS)


def F2_BOLD(s):
    return font("BeVietnamPro-Bold.ttf", s * SS)


def F2_BOLDIT(s):
    return font("BeVietnamPro-BoldItalic.ttf", s * SS)


def F2_REG(s):
    return font("BeVietnamPro-Regular.ttf", s * SS)


# ---------------------------------------------------------------- headline banner (V3.4)
BANNER_FILE = "headline_banner_official.png"  # branding/ (2025x450 RGBA)
BANNER_GEO_FILE = os.path.join(ROOT, "output", "v3.4-qa", "banner_geometry.json")


def _parse_linear(s, default):
    """Parse 'a*y + b' (banner edge formula) -> (a, b) floats."""
    m = re.match(r"\s*(-?[\d.]+)\*y\s*\+\s*(-?[\d.]+)\s*$", str(s))
    return (float(m.group(1)), float(m.group(2))) if m else default


# NORMALISED banner geometry (all coords display px on 1080x1920 unless
# noted). Source coords = the banner worker's 2172x724 image-4 frame;
# display = (src - crop_origin) * scale + (banner_x, banner_y).
# FALLBACK values are the SAME numbers as banner_geometry.json (measured
# 15/11/2026 from the asset + the worker's test render) — the fallback
# only differs by being hardcoded instead of read from the file.
BANNER_FALLBACK = {
    "banner_x": 0, "banner_y": 1203, "banner_w": 1080, "banner_h": 240,
    "scale": 0.5333333333, "crop_x0": 60, "crop_y0": 140,
    "white_mid_y": 1321.3, "lh_factor": 1.2,
    "xl_a": -0.4010, "xl_b": 453.7,   # white left edge (red stripe)
    "xr_a": -0.4300, "xr_b": 2104.6,  # white right edge (blue stripe)
    "xc_a": -0.4155, "xc_b": 1279.15,  # white centre (shifts left with y)
    "inset_src": 24, "start_px": 76, "step_px": 2, "floor_px": 48,
    "max_lines": 2,
    "source": "FALLBACK (measured, NOT the banner worker's geometry)",
}
_BANNER_GEO_CACHE = None


def load_banner_geometry():
    """Headline banner geometry, normalised: banner_geometry.json wins
    (parsed from its placement_decision / crop_box / text_box /
    white_body_edges / headline_test.auto_fit sections); without it
    use the measured BANNER_FALLBACK and warn loudly (never crash)."""
    global _BANNER_GEO_CACHE
    if _BANNER_GEO_CACHE is not None:
        return _BANNER_GEO_CACHE
    if os.path.exists(BANNER_GEO_FILE):
        g = json.load(open(BANNER_GEO_FILE, encoding="utf-8"))
        geo = dict(BANNER_FALLBACK)
        pl = g.get("placement_decision", {})
        pc = pl.get("placement_canvas_1080x1920", {})
        geo.update({
            "banner_x": pc.get("x", 0), "banner_y": pc.get("y", 1203),
            "banner_w": pc.get("width", 1080),
            "banner_h": pc.get("height", 240),
            "scale": pl.get("scale", 0.5333333333),
        })
        cb = g.get("crop_box_asset_coords", {})
        geo["crop_x0"] = cb.get("x0", 60)
        geo["crop_y0"] = cb.get("y0", 140)
        tb = g.get("text_box_display_coords", {})
        geo["white_mid_y"] = tb.get("white_body_mid_y", 1321.3)
        ht = g.get("headline_test", {})
        geo["lh_factor"] = ht.get("line_height_factor", 1.2)
        af = ht.get("auto_fit", {})
        geo["inset_src"] = af.get("inset_asset_px_per_side", 24)
        geo["start_px"] = af.get("start_px", 76)
        geo["step_px"] = af.get("step_px", 2)
        geo["floor_px"] = af.get("floor_px", 48)
        edges = g.get("white_body_edges_asset_coords", {})
        geo["xl_a"], geo["xl_b"] = _parse_linear(
            edges.get("x_left(y)", ""), (geo["xl_a"], geo["xl_b"]))
        geo["xr_a"], geo["xr_b"] = _parse_linear(
            edges.get("x_right(y)", ""), (geo["xr_a"], geo["xr_b"]))
        geo["xc_a"], geo["xc_b"] = _parse_linear(
            edges.get("x_center(y)", ""), (geo["xc_a"], geo["xc_b"]))
        geo["source"] = "banner_geometry.json"
        print("  [V3.4] headline banner geometry from banner_geometry.json "
              f"(banner {geo['banner_w']}x{geo['banner_h']} @ "
              f"({geo['banner_x']},{geo['banner_y']}), fit "
              f"{geo['start_px']}->{geo['floor_px']} step "
              f"{geo['step_px']}, lh {geo['lh_factor']})", flush=True)
        _BANNER_GEO_CACHE = (geo, "geometry_json")
    else:
        print("  [V3.4 WARNING] banner_geometry.json NOT FOUND "
              "(output/v3.4-qa/banner_geometry.json) — using MEASURED "
              "FALLBACK geometry (banner 1080x240 @ (0,1203), per-line "
              "row centres). Coordinator: get the file from the banner "
              "worker before the final render.", flush=True)
        _BANNER_GEO_CACHE = (dict(BANNER_FALLBACK), "fallback")
    return _BANNER_GEO_CACHE


def _banner_row_src_y(y_disp, geo):
    """Display row y -> source-image row y (for the edge formulas)."""
    return (y_disp - geo["banner_y"]) / geo["scale"] + geo["crop_y0"]


def _banner_inner_width(y_disp, geo):
    """Usable text width (display px) on the white field at row y_disp:
    white width at that row minus the per-side inset (source px)."""
    y_src = min(max(_banner_row_src_y(y_disp, geo), 160.0), 530.0)
    inner_src = ((geo["xr_a"] * y_src + geo["xr_b"])
                 - (geo["xl_a"] * y_src + geo["xl_b"])
                 - 2 * geo["inset_src"])
    return inner_src * geo["scale"]


def _banner_center_x(y_disp, geo):
    """White-field centre x (display px) at row y_disp. The
    parallelogram centre shifts left as y grows — each line MUST use
    its own row's centre, never a single shared centre."""
    y_src = min(max(_banner_row_src_y(y_disp, geo), 160.0), 530.0)
    x_src = geo["xc_a"] * y_src + geo["xc_b"]
    return (x_src - geo["crop_x0"]) * geo["scale"] + geo["banner_x"]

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


def fit_banner_headline(text, geo):
    """Banner auto-fit per banner_geometry.json auto_fit_general_rule:
    max 2 lines (word-boundary split, balanced); sizes start_px,
    step -step_px, floor floor_px; a size fits if EVERY line's Pillow
    width <= inner width at THAT line's own row; EACH line is centred
    on x_center(y) of its own row (parallelogram centre shifts left
    with y — never a single shared centre). Line-height factor from
    geometry (1.2). Block vertically centred on the white-body mid y.
    Returns (size, lines, [(cx, cy), ...] display centres).
    Never below floor_px, never squeezed; if nothing fits, floor_px
    with the best-balanced split + a warning (coordinator decides).
    Breaking headline -> 74px (76 fails: line2 859px > inner 848px),
    matching the banner worker's measured fit."""
    words = text.split()
    mid = geo["white_mid_y"]
    lh_factor = geo.get("lh_factor", 1.2)
    # json step_px is signed (-2); the ladder always descends.
    step = abs(geo.get("step_px", 2)) or 2
    sizes = list(range(geo["start_px"], geo["floor_px"] - 1, -step))
    if not sizes or sizes[-1] != geo["floor_px"]:
        sizes.append(geo["floor_px"])

    def line_centers_y(n, size):
        lh = size * lh_factor
        return [mid] if n == 1 else [mid - lh / 2, mid + lh / 2]

    def split_options():
        yield [text]  # 1 line
        for i in range(1, len(words)):
            yield [" ".join(words[:i]), " ".join(words[i:])]

    best = None  # (worst width/inner ratio, size, lines, centers_y)
    for size in sizes:
        fnt = F_XBOLD(size)
        for lines in split_options():
            centers_y = line_centers_y(len(lines), size)
            ok, worst = True, 0.0
            for ln, cy in zip(lines, centers_y):
                inner = _banner_inner_width(cy, geo)
                w = fnt.getlength(ln)
                worst = max(worst, w / inner)
                if w > inner:
                    ok = False
            if best is None or worst < best[0]:
                best = (worst, size, lines, centers_y)
            if ok:
                return size, lines, [(_banner_center_x(cy, geo), cy)
                                     for cy in centers_y]
    worst, size, lines, centers_y = best
    print(f"  [V3.4 WARNING] headline fits no size >= {geo['floor_px']}px "
          f"(best worst ratio {worst:.3f} at {size}px) — rendering at "
          f"floor size; coordinator: shorten the headline: {text}",
          flush=True)
    return size, lines, [(_banner_center_x(cy, geo), cy)
                         for cy in centers_y]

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
        "dir": "2026-11-15-breaking-v3.4",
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
        "dir": "2026-11-15-roundup-v3.4",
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
    """V3.4 headline banner: Olivia's banner asset
    (branding/headline_banner_official.png, white parallelogram +
    red diagonal left + blue diagonal right) pasted at the geometry
    from banner_geometry.json (or the measured fallback), with the
    headline text drawn SEPARATELY at 2x supersample (never baked
    into the asset): navy ExtraBold, per-story keyword colour
    (V3.3 hl_color: BLUE breaking/tin3/tin4, RED tin1/tin2 — the
    geometry's #168BFF agrees for BLUE stories), max 2 lines,
    auto-fit per the geometry's general rule (start 76, step -2,
    floor 48; each line centred on its OWN row centre). The photo
    overlay (y305-1202) covers the banner's top 6px, so the visible
    banner starts at y1202 — unchanged from V3.3."""
    geo, _geo_src = load_banner_geometry()
    bpath = os.path.join(BRANDING, BANNER_FILE)
    if os.path.exists(bpath):
        b = Image.open(bpath).convert("RGBA")
        bw, bh = geo["banner_w"], geo["banner_h"]
        if b.size != (bw, bh):  # single LANCZOS downscale 2025 -> 1080
            b = b.resize((bw, bh), Image.LANCZOS)
        img.paste(b, (geo["banner_x"], geo["banner_y"]), b)
    else:
        # Asset missing — V3.3 flat fallback (should not happen in V3.4).
        d0 = ImageDraw.Draw(img, "RGBA")
        d0.rectangle([0, BANNER_Y0, W, BANNER_Y1], fill=(255, 255, 255))
        d0.polygon([(0, BANNER_Y0), (54, BANNER_Y0), (28, BANNER_Y1),
                    (0, BANNER_Y1)], fill=hx(RED))
        d0.polygon([(W, BANNER_Y0), (1026, BANNER_Y0), (1052, BANNER_Y1),
                    (W, BANNER_Y1)], fill=hx(BLUE))
    size, lines, centers = fit_banner_headline(headline, geo)
    layer = ss_canvas()
    d = ImageDraw.Draw(layer, "RGBA")
    fnt = F2_XBOLD(size)
    for line, (cx, cy) in zip(lines, centers):
        # Draw word by word (keyword colouring), the whole line centred
        # on its own row centre; anchor 'lm' = left edge, vertical
        # middle of the line's em box at cy.
        total = fnt.getlength(line)
        x2 = cx * SS - total / 2
        words = line.split()
        for wi, word in enumerate(words):
            clean = word.strip(".,:;!?\"'\u201d")
            col = hl_color if clean in hl_words else "#0B1736"
            d.text((x2, cy * SS), word, font=fnt, fill=hx(col),
                   anchor="lm")
            adv = (fnt.getlength(word + " ") if wi < len(words) - 1
                   else fnt.getlength(word))
            x2 += adv
    base = img.convert("RGBA")
    base.alpha_composite(down2(layer))
    return base.convert("RGB")

def paste_logo(img):
    """V3.3 official lockup: fit by WIDTH 443 (x81-524), height auto
    (~89px at the asset's native ratio 4.95), top y125. NEVER stretch:
    the official asset is 1965x397 (ratio 4.95), so a 443x77 box fit
    would shrink it to 381w — the asset worker's own placement in
    output/v3.3-asset-test.png is 443w (icon x82-170, 24H pill ends
    x522), and this matches it."""
    p = os.path.join(BRANDING, LOGO_FILE)
    assert os.path.exists(p), f"missing official logo asset: {p}"
    logo = Image.open(p).convert("RGBA")
    w, h = logo.size
    sc = LOGO_W / w
    if abs(sc - 1.0) > 0.001:
        logo = logo.resize((LOGO_W, round(h * sc)), Image.LANCZOS)
    img.paste(logo, (LOGO_X, LOGO_Y), logo)
    return img


def draw_top_band(img, badge):
    """V3.4 BROADCAST top band: official logo lockup at (81,125) +
    breaking: official TIN NONG badge image (fit height 60, right
    edge x1016, top y130); roundup: category text label (white
    BoldItalic, right-aligned to x1016, red underline bar).
    Logo/badge are raster assets already larger than display — pasted
    at NATIVE res (single LANCZOS downscale each, unchanged from
    V3.3). ONLY the roundup text label is supersampled (2x layer)."""
    badge_text, is_hot = badge
    paste_logo(img)
    if is_hot:
        p = os.path.join(BRANDING, BADGE_FILE)
        assert os.path.exists(p), f"missing official badge asset: {p}"
        b = Image.open(p).convert("RGBA")
        sc = BADGE_H / b.height
        if abs(sc - 1.0) > 0.001:
            b = b.resize((round(b.width * sc), BADGE_H), Image.LANCZOS)
        img.paste(b, (HOTLABEL_X_END - b.width, 130), b)
        return img
    lsize, _lfnt1x = fit_hotlabel(badge_text)
    lfnt = F2_BOLDIT(lsize)
    tw2 = lfnt.getlength(badge_text)
    tx0_2 = HOTLABEL_X_END * SS - tw2
    layer = ss_canvas()
    d = ImageDraw.Draw(layer, "RGBA")
    d.text((tx0_2, 126 * SS), badge_text, font=lfnt, fill=(255, 255, 255))
    d.rectangle([(tx0_2 - 12 * SS), 179 * SS,
                 (HOTLABEL_X_END - 12) * SS, 185 * SS], fill=hx(RED))
    base = img.convert("RGBA")
    base.alpha_composite(down2(layer))
    return base.convert("RGB")

def base_frame(photo_path, badge, headline, hl_words, hl_color, outro=False,
               question=None):
    """Full 1080x1920 base frame (V3.4: official globe background —
    background_official.png is ALREADY 1080x1920, opened and used
    as-is with NO resize; assert guards any accidental re-upscale).
    News frames: top band (logo + hot label) + headline banner asset
    with 2x-supersampled text. Outro: same V3.1 content, all text +
    CTA drawn on a 2x layer (logo pasted native)."""
    bg_p = os.path.join(BRANDING, BG_FILE)
    assert os.path.exists(bg_p), f"missing official background asset: {bg_p}"
    img = Image.open(bg_p).convert("RGB")
    assert img.size == (W, H), f"official background {img.size} != 1080x1920"
    if outro:
        # V3.4: outro text/CTA on a 2x layer, downscaled once (down2).
        # Layout + sizes UNCHANGED from V3.3 (measured at 1x).
        paste_logo(img)
        layer = ss_canvas()
        d = ImageDraw.Draw(layer, "RGBA")
        if question:
            qsize = 56 if len(question) <= 30 else 46
            qf = F2_XBOLD(qsize)
            lines = wrap_words(d, question, F_XBOLD(qsize),
                               CONTENT_X1 - CONTENT_X0)
            lh2 = int(qsize * 1.25) * SS
            y2 = 400 * SS
            for ln in lines:
                d.text(((W * SS - qf.getlength(ln)) / 2, y2), ln, font=qf,
                       fill=(255, 255, 255))
                y2 += lh2
        # CTA button (flat broadcast: radius 16, not a full pill)
        cf = F2_BOLD(40)
        tw2 = cf.getlength(OUTRO_CTA)
        pw2 = int(tw2 + 72 * SS)
        d.rounded_rectangle([(W * SS - pw2) // 2, 620 * SS,
                             (W * SS + pw2) // 2, 704 * SS],
                            radius=16 * SS, fill=hx(RED))
        d.text(((W * SS - tw2) / 2, 620 * SS + (84 - 40) * SS // 2 - 2 * SS),
               OUTRO_CTA, font=cf, fill=(255, 255, 255))
        # short schedule line (text only — posting schedule NOT changed)
        sf = F2_BOLD(40)
        stxt = "12h00 & 20h00 mỗi ngày"
        d.text(((W * SS - sf.getlength(stxt)) / 2, 728 * SS), stxt, font=sf,
               fill=hx(CYAN))
        # full outro line
        lf = F2_REG(34)
        lines = wrap_words(d, OUTRO_LINE, F_REG(34), CONTENT_X1 - CONTENT_X0)
        y2 = 790 * SS
        for ln in lines:
            d.text(((W * SS - lf.getlength(ln)) / 2, y2), ln, font=lf,
                   fill=hx(TEXT2))
            y2 += int(34 * 1.3) * SS
        base = img.convert("RGBA")
        base.alpha_composite(down2(layer))
        img = base.convert("RGB")
    else:
        img = draw_top_band(img, badge)
        img = draw_headline_banner(img, headline, hl_words, hl_color)
    return img

def tag_png(text, path):
    """V3.4 source tag: transparent 1080x1920 overlay, source tag
    bottom-right INSIDE the full-bleed photo. Geometry UNCHANGED
    from V3.2/V3.3 (pill x862-1054 y1116-1163, white Regular 28px —
    the smallest text in the frame and the biggest CRF18 casualty:
    LapVar -34.2% in V3.3). Drawn at 2x (56px font, 2x coords) then
    downscaled once — the pill rect itself is vector, so it sharpens
    too."""
    img = ss_canvas()
    d = ImageDraw.Draw(img, "RGBA")
    fnt = F2_REG(28)
    tw = fnt.getlength(text)
    x0, y0 = int(1054 * SS - tw - 18 * SS), 1116 * SS  # photo bottom y1202
    x1, y1 = 1054 * SS, 1163 * SS
    d.rounded_rectangle([x0, y0, x1, y1], radius=8 * SS,
                        fill=(0, 0, 0, 170))
    d.text((x0 + 9 * SS, y0 + 7 * SS), text, font=fnt,
           fill=(255, 255, 255))
    down2(img).save(path)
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
    """V3.4 event ribbon: transparent 1080x1920 overlay at the
    top-right of the photo (x759-1080 y351-411, slanted left edge —
    geometry UNCHANGED from V3.1). Dark 3-stop gradient + thin bright
    top edge; breaking: gold vector trophy + "VTV CUP 2026" white
    Bold 28px; roundup: text only. Drawn at 2x (gradient, mask,
    trophy at 82x88 via trophy_layer's own 4x supersample, text at
    56px) then downscaled once."""
    img = ss_canvas()
    # gradient clipped to the slanted ribbon polygon (2x coords)
    grad = _hgrad(321 * SS, 60 * SS, RIBBON_STOPS).convert("RGBA")
    mask = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(mask).polygon([(799 * SS, 351 * SS), (1080 * SS, 351 * SS),
                                  (1080 * SS, 411 * SS), (759 * SS, 411 * SS)],
                                 fill=255)
    layer = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    layer.paste(grad, (759 * SS, 351 * SS))
    layer.putalpha(Image.composite(layer.split()[3],
                                   Image.new("L", (W * SS, H * SS), 0), mask))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img, "RGBA")
    # thin bright top edge + subtle red bottom edge (as in the sample)
    d.line([(799 * SS, 351 * SS), (1080 * SS, 351 * SS)],
           fill=(255, 255, 255, 70), width=2 * SS)
    d.line([(759 * SS, 410 * SS), (1080 * SS, 410 * SS)],
           fill=(255, 77, 94, 110), width=2 * SS)
    fnt = F2_BOLD(28)
    tw = fnt.getlength(text)
    # flat area at mid-height (y381): left edge interpolates 799->759,
    # so x_left(381) = 779; centre the trophy+text group in [779, 1080].
    x_left = 779 * SS
    if trophy:
        grp_w = (41 + 8) * SS + tw
        # Sample group is NOT centred: trophy x792, text glyphs end
        # x1038 (right padding 42px vs left padding 13px). Centring
        # alone puts the text ~14px too far right — shift the whole
        # group 14px left (V3.2 measurement, unchanged).
        gx = x_left + (1080 * SS - x_left - grp_w) / 2 - 14 * SS
        img.alpha_composite(trophy_layer(41 * SS, 44 * SS),
                            (int(round(gx)), 358 * SS))
        tx = gx + 41 * SS + 8 * SS
    else:
        tx = x_left + (1080 * SS - x_left - tw) / 2
    d.text((tx, 366 * SS), text, font=fnt, fill=(255, 255, 255))
    down2(img).save(path)
    return path

def crop_photo(src, dst):
    """V3.4 crop: centre-crop with a top-third bias (window at 25% of
    the vertical slack — V3 rule, unchanged: no face detection in
    this VM), LANCZOS cover-resize, then a LIGHT UnsharpMask at
    display res (radius 2, percent 70, threshold 3) + JPEG q95
    (was q92) to hold the detail the old pipeline softened.
    Returns (dst, zoom_cap): the Ken Burns zoom MUST NOT exceed the
    photo's true resolution — cap by cover scale s (display px per
    source px): s<=1.15 -> 1.07 (photo already >= display, e.g. hero
    1280x854 s=1.05); 1.15<s<=1.30 -> 1.03; s>1.30 -> 1.00 (no zoom:
    the photo is already upscaled just to fill 1080x897, e.g.
    u23_celebration 720x480 s=1.87). No stretching, no AI reframe."""
    img = Image.open(src).convert("RGB")
    iw, ih = img.size
    w, h = 1080, 897
    s = max(w / iw, h / ih)
    img = img.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = int((img.height - h) * 0.25)  # top-third bias
    crop = img.crop((x, y, x + w, y + h))
    crop = crop.filter(ImageFilter.UnsharpMask(radius=2, percent=70,
                                               threshold=3))
    crop.save(dst, quality=95)
    if s <= 1.15:
        zmax = 1.07
    elif s <= 1.30:
        zmax = 1.03
    else:
        zmax = 1.00
    print(f"    crop {os.path.basename(src)} {iw}x{ih} cover_scale={s:.3f} "
          f"zoom_cap={zmax:.2f}", flush=True)
    return dst, zmax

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


SENT_ENDERS = (".", "!", "?", "…")  # sentence terminators (V3.3 rule)


def split_sentences(words):
    """Group a block's ordered word list into sentences: a sentence ends
    at a word ending in . ! ? … . NEVER split mid-sentence (no comma /
    word-count / width split — a sentence that does not fit is a
    blocker, not a cue to split). A trailing fragment without a
    terminator is kept whole as its own cue."""
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if w["w"].endswith(SENT_ENDERS):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    return sents


def best_two_line(text, px):
    """Best balanced 2-line word-boundary wrap at font size px.

    Tries EVERY split point (words are never broken) and returns the
    split minimising the wider line: (max_line_width_px, [line1, line2]).
    This is the optimum — if its max width still exceeds SUB_INNER_W,
    NO 2-line wrap of this sentence fits at this size."""
    fnt = F_XBOLD(px)
    words = text.split()
    best = None
    for i in range(1, len(words)):
        l1 = " ".join(words[:i])
        l2 = " ".join(words[i:])
        m = max(fnt.getlength(l1), fnt.getlength(l2))
        if best is None or m < best[0]:
            best = (m, [l1, l2])
    return best


def best_three_line(text, px, max_w):
    """Best balanced 3-line word-boundary wrap at font size px.

    Tries EVERY pair of split points (words are never broken) and
    returns the split minimising the wider line (tie-break: most
    balanced, i.e. smallest sum of squared line widths). This is the
    optimum — if its max width still exceeds max_w, NO 3-line wrap of
    this sentence fits at this size in this pill."""
    import itertools
    fnt = F_XBOLD(px)
    words = text.split()
    best = None
    for i, j in itertools.combinations(range(1, len(words)), 2):
        lines = [" ".join(words[:i]), " ".join(words[i:j]),
                 " ".join(words[j:])]
        widths = [fnt.getlength(l) for l in lines]
        m = max(widths)
        key = (m, sum(w * w for w in widths))
        if best is None or key < best[0]:
            best = (key, m, lines)
    return best[1], best[2]


def fit_sentence(text, inner_w=SUB_INNER_W):
    """Coordinator decisions (b) + 3-line fallback — fit ONE whole
    sentence into the pill.

    1. One line: ladder 60 -> 56 -> 52 -> 48px, largest fitting wins.
    2. Fallback two lines: balanced word-boundary wrap at 52px, else
       48px (the sentence stays ONE cue; only its display wraps).
    3. Fallback three lines: balanced word-boundary wrap at 52px,
       else 48px (same rule; pill grows upward, bottom fixed y1709).
    Returns (font_px or None, lines list, measured_width_px, inner_w):
      * 1-line fit: lines == [text], measured width = the 1-line width.
      * 2/3-line fit: lines == wrapped lines, measured width = the
        wider line's width at the chosen size.
      * No fit: (None, [text], best 3-line max width at 48px, inner_w)
        — the blocker row shows how far over the pill the best wrap
        still is.
    NEVER splits the sentence into cues, NEVER goes below 48px,
    NEVER compresses horizontally (no ScaleX anywhere). The widened
    pill (inner_w=1016) is passed in ONLY for the roundup/tin3 cue —
    see sentence_cues(); every other cue uses SUB_INNER_W."""
    for px in SUB_SIZES:
        w = F_XBOLD(px).getlength(text)
        if w <= inner_w:
            return px, [text], w, inner_w
    for px in SUB_SIZES_2LINE:
        m, lines = best_two_line(text, px)
        if m <= inner_w:
            return px, lines, m, inner_w
    for px in SUB_SIZES_3LINE:
        m, lines = best_three_line(text, px, inner_w)
        if m <= inner_w:
            return px, lines, m, inner_w
    m, _ = best_three_line(text, SUB_SIZES_3LINE[-1], inner_w)
    return None, [text], m, inner_w


def sentence_cues(all_words):
    """Build the V3.3 cue list for one video: 1 sentence = 1 cue.

    Timing comes from the existing audio timeline (sync UNCHANGED):
    cue start = first word start_ms, cue end = last word end_ms + 20ms
    (the V3.2 tail), clamped to the next cue's start so cues never
    overlap. Words are already grouped per block in timeline.json;
    sentences never cross a block boundary. Display fit per
    fit_sentence(): 1 line if possible, else balanced 2 lines, else
    balanced 3 lines; a sentence fitting none is flagged (font_px None)
    and the build gate in build_video refuses — it is NEVER split to
    force a fit. The roundup/tin3 sentence alone is fitted against the
    WIDENED pill (inner 1016px, coordinator decision); all other cues
    use the standard pill (inner 952px)."""
    cues = []
    for blk_words in _words_by_block(all_words):
        block = blk_words[0]["block"]
        sents = split_sentences(blk_words)
        for si, sent in enumerate(sents):
            text = " ".join(w["w"] for w in sent)
            wide = (text == WIDE_PILL_TEXT)
            inner_w = WIDE_INNER_W if wide else SUB_INNER_W
            font_px, lines, width_px, _ = fit_sentence(text, inner_w)
            cues.append({
                "block": block,
                "text": text,
                "lines": lines,
                "lines_count": len(lines),
                "words": len(sent),
                "start_ms": sent[0]["start_ms"],
                "end_ms": sent[-1]["end_ms"] + 20,
                "font_px": font_px,
                "measured_width_px": round(width_px, 1),
                "fits_one_line": len(lines) == 1 and font_px is not None,
                "fits_two_lines": len(lines) == 2 and font_px is not None,
                "fits_three_lines": len(lines) == 3 and font_px is not None,
                "wide_pill": wide,
                "pill_x0": WIDE_PILL_X0 if wide else PILL_X0,
                "pill_x1": WIDE_PILL_X1 if wide else PILL_X1,
                "pill_inner_width_px": inner_w,
            })
        # clamp each cue's end to the next cue's start (same block)
        blk_cues = [c for c in cues if c["block"] == block]
        for a, b in zip(blk_cues, blk_cues[1:]):
            if a["end_ms"] > b["start_ms"]:
                a["end_ms"] = max(b["start_ms"], a["start_ms"] + 10)
    return cues


def _words_by_block(all_words):
    """all_words in timeline order -> list of per-block word lists."""
    out, cur = [], []
    for w in all_words:
        if cur and w["block"] != cur[0]["block"]:
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def cue_table_rows(vkey, cues):
    """Rows for output/v3.4-cue-table.json (one per cue, both videos)."""
    return [{
        "video": vkey,
        "block": c["block"],
        "text": c["text"],
        "lines": c["lines_count"],
        "line_texts": c["lines"],
        "words": c["words"],
        "font_px": c["font_px"],
        "measured_width_px": c["measured_width_px"],
        "pill_x0": c["pill_x0"],
        "pill_x1": c["pill_x1"],
        "pill_inner_width_px": c["pill_inner_width_px"],
        "wide_pill": c["wide_pill"],
        "fits_one_line": c["fits_one_line"],
        "fits_two_lines": c["fits_two_lines"],
        "fits_three_lines": c["fits_three_lines"],
        "start_ms": c["start_ms"],
        "end_ms": c["end_ms"],
    } for c in cues]


def pill_spec():
    """Pill geometry + fallback rule for the cue table (single source)."""
    return {"x0": PILL_X0, "x1": PILL_X1, "y0": PILL_Y0,
            "y1": PILL_Y1, "inner_width_px": SUB_INNER_W,
            "font_ladder_px": list(SUB_SIZES),
            "fallback_2line": {
                "rule": "1 sentence = 1 cue, whole sentence; "
                        "1 line at 60/56/52/48px, else balanced "
                        "2-line word wrap at 52px, else 48px; "
                        "never split a sentence, never <48px, "
                        "never ScaleX",
                "font_ladder_2line_px": list(SUB_SIZES_2LINE),
                "pill_bottom_y": PILL_Y1,
                "pill_top_y_2line_52px": pill_top_2line(52),
                "pill_top_y_2line_48px": pill_top_2line(48),
                "line_height_factor": SUB_LINE_H_FACTOR},
            "fallback_3line": {
                "rule": "If a sentence fits neither 1 line nor 2 lines "
                        "at 48px: balanced 3-line word wrap at 52px, "
                        "else 48px (every split pair tried, widest line "
                        "minimised); pill grows upward only, bottom "
                        "fixed y1709; never split a sentence, never "
                        "<48px, never ScaleX",
                "font_ladder_3line_px": list(SUB_SIZES_3LINE),
                "pill_bottom_y": PILL_Y1,
                "pill_top_y_3line_52px": pill_top_3line(52),
                "pill_top_y_3line_48px": pill_top_3line(48),
                "pill_height_3line_52px": PILL_Y1 - pill_top_3line(52),
                "pill_height_3line_48px": PILL_Y1 - pill_top_3line(48),
                "banner_bottom_y": 1450,
                "gap_to_banner_3line_52px": pill_top_3line(52) - 1450,
                "gap_to_banner_3line_48px": pill_top_3line(48) - 1450,
                "line_height_factor": SUB_LINE_H_FACTOR},
            "wide_pill_exception": {
                "cue": "roundup/tin3 only (28-word sentence)",
                "x0": WIDE_PILL_X0, "x1": WIDE_PILL_X1,
                "padding_px_each_side": 16,
                "inner_width_px": WIDE_INNER_W,
                "text_centre_x": WIDE_TEXT_CX,
                "red_bar_x": [WIDE_BAR_X0, WIDE_BAR_X1],
                "red_bar_note": "Bar at x27-39 (not the usual 36px "
                        "inset): the widest line starts at x39, so a "
                        "bar at x52-64 would put glyphs ON the bar "
                        "(434 white px measured on the first render); "
                        "x27-39 keeps 0 white px on the bar while pill "
                        "geometry and text centring stay as decided.",
                "rule": "Only this cue uses the widened pill; all other "
                        "cues keep the standard pill x40-1040. Fits "
                        "3 lines at 48px (max line 1001.9px <= 1016px, "
                        "14.1px spare); 3 lines at 52px do NOT fit "
                        "(1085.2px).",
            }}


def write_cue_table(vkey, rows):
    """Merge this video's rows into output/v3.4-cue-table.json."""
    path = os.path.join(ROOT, "output", "v3.4-cue-table.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = {"pill": pill_spec(), "cues": []}
    if os.path.exists(path):
        data = json.load(open(path, encoding="utf-8"))
        # always refresh the pill spec (an existing table keeps its old
        # pill dict otherwise — the fallback_2line keys would never land)
        data["pill"] = pill_spec()
    data["cues"] = [r for r in data.get("cues", []) if r["video"] != vkey] + rows
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def cue_overlay_png(cue, path):
    """V3.4 subtitle overlay: transparent 1080x1920 PNG with the pill +
    white text, drawn by Pillow drawtext at 2x supersample (2160x3840
    canvas, fonts at 2x px, ALL geometry x2) then LANCZOS-downscaled
    once to 1080x1920. Content, pill geometry, font ladder, line
    breaks and ink-centring are IDENTICAL to V3.3 — only the render
    resolution changes, so no cue re-measurement is needed.
    Pill (measured on sample image-1): navy (12,19,35) 94% opaque,
    radius 20; red bar left; text white ExtraBold, centred at x564
    (centre of [red_bar_right, pill_right]), ink vertically centred
    in the pill via a textbbox correction. 1 LINE: pill y1605-1709.
    2 LINES: pill grows UPWARD ONLY — bottom fixed y1709, top y1540
    at 52px / y1545 at 48px. 3 LINES: top y1475 at 52px / y1485 at
    48px. WIDENED PILL (roundup/tin3 cue only): pill x16-1064, text
    centred x540, red bar x27-39."""
    assert cue["font_px"] is not None,         f"cue has no fitting font size (blocker): {cue['text']}"
    assert cue["lines_count"] in (1, 2, 3), f"cue has {cue['lines_count']} lines (blocker): {cue['text']}"
    img = ss_canvas()
    d = ImageDraw.Draw(img, "RGBA")
    wide = cue.get("wide_pill", False)
    pill_x0 = WIDE_PILL_X0 if wide else PILL_X0
    pill_x1 = WIDE_PILL_X1 if wide else PILL_X1
    text_cx = WIDE_TEXT_CX if wide else SUB_TEXT_CX
    if wide:
        bar_x0, bar_x1 = WIDE_BAR_X0, WIDE_BAR_X1
    else:
        bar_x0 = pill_x0 + 36
        bar_x1 = pill_x0 + 48
    if cue["lines_count"] == 1:
        pill_y0 = PILL_Y0
    elif cue["lines_count"] == 2:
        pill_y0 = pill_top_2line(cue["font_px"])
    else:
        pill_y0 = pill_top_3line(cue["font_px"])
    d.rounded_rectangle([pill_x0 * SS, pill_y0 * SS, pill_x1 * SS,
                         PILL_Y1 * SS], radius=20 * SS,
                        fill=PILL_FILL + (PILL_ALPHA,))
    # red bar left, stretched vertically (18px top / 19px bottom insets)
    d.rounded_rectangle([bar_x0 * SS, (pill_y0 + 18) * SS,
                         bar_x1 * SS, (PILL_Y1 - 19) * SS],
                        radius=6 * SS, fill=RED_BAR_COLOR + (255,))
    fnt = F2_XBOLD(cue["font_px"])
    # Centre the INK (not the em box) in the pill: anchor='mm' centres
    # asc+desc, but Vietnamese descenders/diacritics shift the ink
    # ~5px low — measure the real ink bbox and shift so its centre
    # lands on the pill centre, as in V3.3 (all coords x2 here).
    pill_cy = (pill_y0 + PILL_Y1) * SS / 2
    lh = int(cue["font_px"] * SUB_LINE_H_FACTOR) * SS
    if cue["lines_count"] == 1:
        line_cys = [pill_cy]
    elif cue["lines_count"] == 2:
        line_cys = [pill_cy - lh / 2, pill_cy + lh / 2]
    else:
        line_cys = [pill_cy - lh, pill_cy, pill_cy + lh]
    for line, lcy in zip(cue["lines"], line_cys):
        bbox = d.textbbox((text_cx * SS, lcy), line, font=fnt, anchor="mm")
        dy = lcy - (bbox[1] + bbox[3]) / 2
        d.text((text_cx * SS, lcy + dy), line, font=fnt,
               fill=(255, 255, 255, 255), anchor="mm")
    down2(img).save(path)
    return path

def cues_for_segment(seg, cues):
    """Subtitle cues overlapping this segment, as (cue, rel_start_s,
    rel_end_s) in segment-output time (audio ms == output time, as in
    V3.2 build_ass). A sentence spanning a photo change appears in
    both segments, clipped to each — same as V3.2."""
    abs_start = seg["abs_start_ms"]
    rend = seg["rendered_s"]
    out = []
    for cue in cues:
        if cue["block"] != seg["block"]:
            continue
        rs = max(0.0, (cue["start_ms"] - abs_start) / 1000.0)
        re_ = min(rend, (cue["end_ms"] - abs_start) / 1000.0)
        if re_ - rs < 0.04:
            continue
        out.append((cue, rs, re_))
    return out


def add_cue_overlays(inputs, fc, last_label, seg, cues, workdir, tag):
    """Append one looped input + overlay step per subtitle cue of this
    segment (enable='between(t,...)' shows each cue only during its
    sentence). Returns the label carrying the composited frame."""
    n_in = inputs.count("-i")
    for ci, (cue, rs, re_) in enumerate(cues_for_segment(seg, cues)):
        op = os.path.join(workdir, f"{tag}_cue{ci}.png")
        cue_overlay_png(cue, op)
        inputs += ["-loop", "1", "-framerate", str(FPS),
                   "-t", f"{seg['rendered_s'] + 0.5:.3f}", "-i", op]
        fc.append(f"{last_label}[{n_in}:v]overlay=0:0:"
                  f"enable='between(t,{rs:.3f},{re_:.3f})'[cue{ci}]")
        last_label = f"[cue{ci}]"
        n_in += 1
    return last_label


def build_progress_ass(seg, spans, ass_path):
    """Progress-bar-only .ass for one segment (V3.3).

    V3.2's .ass carried the subtitle text (Default style) AND the
    progress bar. The text is gone — it now lives in Pillow overlay
    PNGs — so this file keeps ONLY the progress bar: the gray
    background track + the red fill rectangles at 0.1s steps. Vector
    rectangles have no glyphs, so the libass 0.649x text quirk cannot
    touch them; no ScaleX is involved anywhere in this file."""
    abs_start = seg["abs_start_ms"]
    rend = seg["rendered_s"]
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
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return len(prog)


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
def render_segment(vkey, cfg, seg, idx, workdir, photos, spans, all_words, cues):
    vdir = os.path.join(OUTROOT, cfg["dir"])
    rend = seg["rendered_s"]
    frames = seg["frames"]
    tag = f"seg{idx:02d}_{seg['block']}"
    if seg["photo"]:
        ph = photos[seg["photo"]]
        src_tag = SOURCE_OVERRIDES.get(seg["photo"], ph["source_name"])
        crop_p, zmax = crop_photo(ph["local_path"], os.path.join(workdir, tag + "_crop.jpg"))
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
    n_prog = build_progress_ass(seg, spans, ass_p)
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
        if zmax > 1.0:  # V3.4: Ken Burns capped by true photo resolution
            fc.append("[0:v]zoompan=z='min(%.2f,1+%.2f*on/%d)':d=1:s=1080x897"
                      ":fps=30,format=yuv420p[stage]"
                      % (zmax, zmax - 1.0, spanf - 1))
        else:  # zoom cap 1.00: skip the zoompan scale pass entirely
            fc.append("[0:v]format=yuv420p[stage]")
        fc.append("[1:v][stage]overlay=0:305[bg]")
        fc.append("[bg][2:v]overlay=0:0[tagged]")
        fc.append("[tagged][3:v]overlay=0:0[ribbon]")
        last = add_cue_overlays(inputs, fc, "[ribbon]", seg, cues, workdir, tag)
        fc.append("%ssubtitles=%s:fontsdir=%s[out]" % (last, ass_p, FONTS_DIR))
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
        last = add_cue_overlays(inputs, fc, "[v]", seg, cues, workdir, tag)
        fc.append("%ssubtitles=%s:fontsdir=%s[out]" % (last, ass_p, FONTS_DIR))
    cmd = (["ffmpeg", "-y", "-v", "error"] + inputs +
           ["-filter_complex", ";".join(fc),
            "-map", "[out]", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", str(CRF_SEG), "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-frames:v", str(frames), "-an", "-threads", "2", out_p])
    n_cues = len(cues_for_segment(seg, cues))
    print(f"  [{vkey}] {tag}: photo={seg['photo']} span={seg['span_ms']}ms "
          f"frames={frames} sub_cues={n_cues} prog_events={n_prog}", flush=True)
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
            "-c:v", "libx264", "-preset", "medium", "-crf", str(CRF_FINAL),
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
        for tag, src, t in (("v3_4", final, t2), ("v2", v1_final, t1)):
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
    # V3.3 cue table + BLOCKER GATE (coordinator decisions (b) + 3-line
    # fallback): a sentence that fits NEITHER 1 line NOR a balanced
    # 2-line wrap NOR a balanced 3-line wrap at 48px is reported and
    # rendering REFUSES — the sentence is never split, never shrunk
    # below 48px, never squeezed. (In V3.3 all 28 sentences fit.)
    cues = sentence_cues(all_words)
    rows = cue_table_rows(vkey, cues)
    table_path = write_cue_table(vkey, rows)
    blockers = [r for r in rows if r["font_px"] is None]
    n1 = sum(1 for r in rows if r["fits_one_line"])
    n2 = sum(1 for r in rows if r["fits_two_lines"])
    n3 = sum(1 for r in rows if r["fits_three_lines"])
    print(f"[{vkey}] cues: {len(rows)} sentences, {n1} fit 1 line, "
          f"{n2} fit 2 lines, {n3} fit 3 lines, {len(blockers)} BLOCKER(s) "
          f"-> {table_path}", flush=True)
    if blockers:
        for r in blockers:
            print(f"  BLOCKER [{r['block']}] {r['start_ms']}-{r['end_ms']}ms "
                  f"({r['words']}w, best 3-line wrap at 48px still "
                  f"{r['measured_width_px']}px > "
                  f"{r['pill_inner_width_px']}px): {r['text']}", flush=True)
        raise RuntimeError(
            f"[{vkey}] {len(blockers)} sentence(s) fit neither 1 line nor "
            f"2 lines nor 3 lines at 48px — see {table_path}. NOT split, "
            f"NOT shrunk, NOT squeezed; coordinator must decide "
            f"(re-record shorter sentences / widen pill).")
    print(f"[{vkey}] {len(segs)} segments, audio {timeline['total_ms']}ms, "
          f"news spans={spans}", flush=True)
    seg_paths = []
    for i, seg in enumerate(segs):
        seg_paths.append(render_segment(vkey, cfg, seg, i, workdir, photos,
                                        spans, all_words, cues))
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
