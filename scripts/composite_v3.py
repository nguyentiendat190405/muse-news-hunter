#!/usr/bin/env python3
"""composite_v3.py — V3 renderer for NHIP TIN 24H (MUSE NEWS HUNTER).

V3 upgrade (15/11/2026, per Olivia's VTV24 x Theanh28 review of V2).
V2 files are NOT modified; this is a copy with the fixes below.

SYNC FIX (the V2 bug, measured by the Phase-1 sync worker):
  V2 plan_segments computed abs_start_ms from the SUM of audio spans,
  IGNORING the 0.25s pauses between blocks, so every transition ran early
  (roundup: tin1->tin2 ~108ms early, tin2->tin3 ~40ms, tin3->tin4 ~390ms,
  tin4->outro ~606ms early; breaking last boundary ~569ms early; the
  error grew exactly 250ms per boundary). V3 computes each segment's
  xfade offset DIRECTLY from the true audio start of the next block:
    block change : offset = audio_start(new block) - 0.25s
                   (transition runs wholly inside the pause, ends exactly
                   when the new block starts speaking)
    photo change inside a block: offset = span_start (no -0.25s)
  Segment rendered durations follow from the offsets, so the xfade chain
  total still equals the audio total. build_ass no longer groups words
  across a block boundary. Word timestamps are still estimates (uniform
  distribution over speech), so boundary truth is measured with
  silencedetect on the narration, never from timeline end_ms.
VOICE (pending Olivia's choice — NOT locked): vdc_2561 speed 102.
LAYOUT V3 (Golden Ratio 9:16): ident bar y55-130, headline y145-385,
  photo stage y405-1290, subtitles y1320-1520, progress bar y1565.
SUBTITLES: Be Vietnam Pro ExtraBold 64px, max 5-7 words/cue, last cue
  >=3 words, opaque-box background + strong outline/shadow, safe x60-910.
ROUNDUP: intro block DROPPED — video opens at 00:00 with Tin 1's
  headline + best photo; narration starts straight into Tin 1.
OUTRO: mascot TIN appears at outro second 0, centred under the CTA.
PAUSES: 0.3s after each news headline, 0.2s at sentence boundaries
  (built into the V3 audio; tin3 is a block-level render — see
  build_v3_audio.py — so its intra-block pauses are the TTS's own).
BED: News Beat bed -26dB with real sidechain ducking is already mixed
  into full.mp3 by build_bed_v3.py (PASS: 6.2/6.4dB depth) — never mixed
  again here. Whoosh + ident are in full.mp3 too.

Rebuild V2 (15/11/2026, per Olivia's review of the V1 samples):
  * 100% REAL press photos only, with in-frame source tag "Ảnh: {source}".
    NO AI images, NO "ẢNH MINH HỌA" label anywhere.
  * 3-layer 1080x1920 broadcast frame (see brand.json broadcast_frame_v2):
    L1 top band: logo + badge + fixed headline box (changes exactly on the
       audio start of each news item); L2 real-photo stage 850x905 with
       Ken Burns 1.00->1.07 + rounded corners + blurred-photo backdrop;
    L3 karaoke subtitles (word-level, from timeline.json word timestamps)
       + segmented progress bar.
  * AUDIO-FIRST LOCK: every photo/headline/badge/progress duration equals the
    exact duration_ms of its audio block from timeline.json. Never split time
    evenly. Slide-left 0.25s transitions sit inside the 0.25s audio pauses
    between blocks (V3: offset = audio_start - 0.25s, verified by
    silencedetect + frame sampling, gate <=100ms).
  * Mascot Đạt: V3 outro only, from outro second 0, centred under the CTA
    (exp10_ket_thuc). Ident/whoosh/bed already mixed into full.mp3 —
    never mixed again.

Pipeline (sequential, low-RAM: one ffmpeg invocation per segment):
  Pillow builds a static base frame + source-tag overlay per photo segment,
  ffmpeg renders each segment (zoompan Ken Burns + overlays + karaoke ASS
  + progress bar drawn as ASS vector rects), then an xfade slideleft chain
  joins the segments and full.mp3 is muxed. Total video duration == full.mp3.

Usage:
  python3 composite_v3.py --video breaking   # 2026-11-15-breaking-v3
  python3 composite_v3.py --video roundup
  python3 composite_v3.py --video all        # sequential, breaking first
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
STAGE = (60, 405, 850, 885)          # x, y, w, h of the photo stage (V3: y405-1290)
FPS = 30
TRANS = 0.25                          # slide_left transition seconds
PAUSE = 0.25                          # audio pause between blocks (seconds)
IDENT_S = 0.9
SUB_FONT_PX = 64  # V3 subtitles: Be Vietnam Pro ExtraBold 64px (62-66 range)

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
    """V3 headline auto-shrink 62 -> 56 -> 50, max 3 lines in y145-385."""
    for size in (62, 56, 50):
        fnt = F_XBOLD(size)
        lines = wrap_words(None, text, fnt, 798)
        if len(lines) <= 3 and len(lines) * int(size * 1.25) <= 235:
            return size, fnt, lines
    return 50, F_XBOLD(50), wrap_words(None, text, F_XBOLD(50), 798)


def fit_badge(text):
    """Badge text auto-shrink so it fits the 330px pill."""
    size = 32
    while size > 20 and F_BOLD(size).getlength(text) > 306:
        size -= 2
    return size, F_BOLD(size)


# ---------------------------------------------------------------- config
# Per-video editorial config. Timings/words come from timeline.json at
# runtime; only the editorial mapping (photo per block, headline, badge,
# highlight words, source-tag overrides) lives here.
VIDEOS = {
    "breaking": {
        "dir": "2026-11-15-breaking-v3",
        "blocks": {  # block id -> photos (split evenly), badge, headline
            "hook":        (["u23_minh_tam.jpg"], ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, CYAN),
            "context":     (["u23_celebration_group.jpg"], ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, CYAN),
            "development": (["u23_piggyback.jpg", "u23_celebration.jpg"],
                            ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, CYAN),
            "impact":      (["u23_team_cup.jpg"], ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, CYAN),
            "ending":      (["u23_team_cup.jpg"], ("TIN NÓNG", True),
                            "U23 Việt Nam vô địch Gia Lai VTV Cup 2026",
                            {"vô", "địch"}, CYAN),
        },
        "outro_question": "Minh Tâm có xứng đáng là cầu thủ hay nhất giải?",
        "news_spans": None,  # single news item: hook start -> ending end
        "caption_hashtags": "#U23VietNam #MinhTam #VTVcup #GiaLaiVTVCup #BongDaVietNam #U23 #TinNong #NhipTin24H #TheThao",
    },
    "roundup": {
        # V3: NO intro block — video opens at 00:00 with Tin 1 (hook).
        "dir": "2026-11-15-roundup-v3",
        "blocks": {
            "tin1":  (["aty_mugshot.jpg", "aty_tiktok.jpg"],
                      ("TIN 1/4 • PHÁP LUẬT", False),
                      "Khởi tố TikToker A Tý đăng video hướng dẫn mua bán ma túy",
                      {"Khởi", "tố"}, YELLOW),
            "tin2":  (["buivanba_rubble.jpg", "buivanba_blockade.jpg"],
                      ("TIN 2/4 • AN TOÀN", False),
                      "Nổ cửa hàng gas Bùi Văn Ba: 2 người tử vong",
                      {"2", "người", "tử", "vong"}, YELLOW),
            "tin3":  (["quyet_speaking.jpg", "quyet_mic.jpg"],
                      ("TIN 3/4 • KINH TẾ", False),
                      "Trịnh Văn Quyết bị xóa tên khỏi Đoàn Luật sư Hà Nội",
                      {"Trịnh", "Văn", "Quyết"}, CYAN),
            "tin4":  (["tolam_handshake.jpg", "tolam_meeting.jpg"],
                      ("TIN 4/4 • ĐỐI NGOẠI", False),
                      "Chủ tịch nước Tô Lâm hội kiến Hun Sen",
                      {"Tô", "Lâm", "Hun", "Sen"}, CYAN),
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


def draw_headline_box(img, headline, hl_words, hl_color, border_color):
    """V3 fixed headline box y145-385 with word highlights."""
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([60, 145, 910, 385], radius=16,
                        fill=NAVY_DARK + (224,))
    d.rounded_rectangle([60, 145, 69, 385], radius=4, fill=hx(border_color))
    size, fnt, lines = fit_headline(headline)
    lh = int(size * 1.25)
    y = 145 + (240 - len(lines) * lh) // 2
    for line in lines:
        x = 88
        for word in line.split():
            clean = word.strip(".,:;!?\"'”")
            col = hl_color if clean in hl_words else "#FFFFFF"
            d.text((x, y), word, font=fnt, fill=hx(col))
            x += fnt.getlength(word + " ")
        y += lh
    return img


def draw_top_band(img, badge_text, badge_red, headline, hl_words, hl_color):
    """Logo left + badge right + headline box (layer 1)."""
    logo = Image.open(os.path.join(BRANDING, "logo",
                                   "logo_horizontal_dark.png")).convert("RGBA")
    logo = logo.resize((340, round(340 * logo.height / logo.width)),
                       Image.LANCZOS)
    img.paste(logo, (60, 55), logo)  # V3 ident bar y55-130
    d = ImageDraw.Draw(img, "RGBA")
    bsize, bfnt = fit_badge(badge_text)
    bg = RED if badge_red else BLUE
    d.rounded_rectangle([580, 58, 910, 122], radius=12, fill=hx(bg))
    tw = bfnt.getlength(badge_text)
    d.text((580 + (330 - tw) / 2, 58 + (64 - bsize) / 2 - 2), badge_text,
           font=bfnt, fill=(255, 255, 255))
    return draw_headline_box(img, headline, hl_words, hl_color,
                             RED if badge_red else CYAN)


def base_frame(photo_path, badge, headline, hl_words, hl_color, outro=False,
               question=None):
    """Full 1080x1920 base frame (navy + blurred-photo backdrop + top band)."""
    img = Image.open(os.path.join(
        BRANDING, "backgrounds", "bg_plain_navy_1080x1920.jpg")).convert("RGB")
    if photo_path:
        ph = Image.open(photo_path).convert("RGB")
        blur = cover_resize(ph, W, H).filter(ImageFilter.GaussianBlur(35))
        navy = Image.new("RGB", (W, H), NAVY)
        blur = Image.blend(blur, navy, 0.55)
        img = Image.blend(img, blur, 0.45)
    if outro:
        # V3 outro: logo y55, question, CTA pill, "12h00 & 20h00 mỗi ngày"
        # line, full outro line; mascot TIN centred below (rendered as a
        # video overlay from outro second 0, not baked into the base frame).
        logo = Image.open(os.path.join(
            BRANDING, "logo", "logo_horizontal_dark.png")).convert("RGBA")
        logo = logo.resize((340, round(340 * logo.height / logo.width)),
                           Image.LANCZOS)
        img.paste(logo, (60, 55), logo)
        d = ImageDraw.Draw(img, "RGBA")
        if question:
            qsize = 56 if len(question) <= 30 else 46
            qf = F_XBOLD(qsize)
            lines = wrap_words(d, question, qf, 850)
            lh = int(qsize * 1.25)
            y = 400
            for ln in lines:
                d.text(((W - qf.getlength(ln)) / 2, y), ln, font=qf,
                       fill=(255, 255, 255))
                y += lh
        # CTA pill
        cf = F_BOLD(40)
        tw = cf.getlength(OUTRO_CTA)
        pw = int(tw + 72)
        d.rounded_rectangle([(W - pw) // 2, 620, (W + pw) // 2, 704],
                            radius=42, fill=hx(RED))
        d.text(((W - tw) / 2, 620 + (84 - 40) / 2 - 2), OUTRO_CTA, font=cf,
               fill=(255, 255, 255))
        # short schedule line (text only — posting schedule NOT changed)
        sf = F_BOLD(40)
        stxt = "12h00 & 20h00 mỗi ngày"
        d.text(((W - sf.getlength(stxt)) / 2, 728), stxt, font=sf,
               fill=hx(CYAN))
        # full outro line
        lf = F_REG(34)
        lines = wrap_words(d, OUTRO_LINE, lf, 850)
        y = 790
        for ln in lines:
            d.text(((W - lf.getlength(ln)) / 2, y), ln, font=lf,
                   fill=hx(TEXT2))
            y += int(34 * 1.3)
    else:
        badge_text, badge_red = badge
        draw_top_band(img, badge_text, badge_red, headline, hl_words, hl_color)
    return img


def tag_png(text, path):
    """Transparent 1080x1920 overlay: source tag bottom-right inside stage."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    fnt = F_REG(26)
    tw = fnt.getlength(text)
    x0, y0 = int(890 - tw - 16), 1240  # V3 stage bottom y1290
    x1, y1 = 898, 1278
    d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=(0, 0, 0, 166))
    d.text((x0 + 8, y0 + 6), text, font=fnt, fill=hx(TEXT2))
    img.save(path)
    return path


def shared_overlays(workdir):
    """Rounded-corner alpha mask (850x905) + cyan border overlay (1080x1920)."""
    mask_p = os.path.join(workdir, "stage_mask.png")
    if not os.path.exists(mask_p):
        m = Image.new("L", (850, 885), 0)  # V3 stage 850x885
        ImageDraw.Draw(m).rounded_rectangle([0, 0, 849, 884], radius=20,
                                            fill=255)
        m.save(mask_p)
    border_p = os.path.join(workdir, "stage_border.png")
    if not os.path.exists(border_p):
        b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(b, "RGBA").rounded_rectangle(
            [60, 405, 910, 1290], radius=20,
            outline=hx(CYAN) + (128,), width=2)
        b.save(border_p)
    return mask_p, border_p


def crop_photo(src, dst):
    """V3 crop: OpenCV and mediapipe are NOT installed in this VM, so no
    face detection is possible. Fallback (documented): centre-crop with a
    top-third bias — the crop window sits at 25% of the vertical slack
    instead of 50%, so heads/subjects in the upper third of a landscape
    press photo are not cut. No stretching, no AI reframe."""
    img = Image.open(src).convert("RGB")
    iw, ih = img.size
    w, h = 850, 885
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
    Total bar 850px, gap 10px between segments.
    """
    n = len(spans)
    seg_w = (850 - 10 * (n - 1)) / n
    out = []
    for (s, e) in spans:
        if audio_ms >= e:
            out.append(seg_w)
        elif audio_ms <= s:
            out.append(0.0)
        else:
            out.append(seg_w * (audio_ms - s) / (e - s))
    return out, seg_w


def chunk_words(words, max_words=7, min_last=3):
    """Split an ordered word list into cues of <=max_words words.

    V3 rule: the LAST cue of a phrase/segment must have >= min_last words.
    If it is short, pull words down from the previous cue (a [7,2] split
    becomes [6,3], [7,1] becomes [5,3]). A single cue shorter than
    min_last words (very short phrase) is kept as-is and reported by QA.
    """
    groups = [words[i:i + max_words] for i in range(0, len(words), max_words)]
    while len(groups) >= 2 and len(groups[-1]) < min_last:
        need = min_last - len(groups[-1])
        prev = groups[-2]
        take = min(need, len(prev) - 1)  # never empty the previous cue
        if take <= 0:
            break
        groups[-2] = prev[:-take]
        groups[-1] = prev[-take:] + groups[-1]
    return groups


def build_ass(seg, words, spans, ass_path):
    """Karaoke .ass for one segment (V3).

    seg: dict with abs_start_ms (output-time of local t=0), audio_start_ms,
         rendered_s, block (block id — words are NEVER grouped across a
         block boundary; this was the V2 subtitle-leak bug, e.g. "túy.
         Tin hai, an toàn..." showing 1s before "Tin hai" was spoken).
    words: ALL timeline words, each tagged with its block id.
    spans: news-item spans for the progress bar.
    Local time of an audio instant = (audio_ms - abs_start_ms) / 1000.
    Subtitles: Be Vietnam Pro ExtraBold 64px, opaque-box background,
    outline 4 + shadow 2, safe zone x60-910 (MarginL 60 / MarginR 170),
    subtitle zone y1320-1520 (MarginV 400). Highlight words (cyan) are
    marked per-word; the currently-sung word turns yellow (karaoke).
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
                # cyan highlight word (\c ... \c reset to white after it)
                parts.append("{\\kf%d}{\\c&HDBD223&}%s{\\c&HFFFFFF&}" % (cs, wtxt))
            else:
                parts.append("{\\kf%d}%s" % (cs, wtxt))
        events.append((start, end, " ".join(parts)))
    # --- progress-bar drawing events (0.1s steps, grouped while identical)
    n = len(spans)
    seg_w = (850 - 10 * (n - 1)) / n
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
                x0 = 60 + k * (seg_w + 10)
                rects.append("m %.0f 1565 l %.0f 1565 l %.0f 1573 l %.0f 1573"
                             % (x0, x0 + wd, x0 + wd, x0))
        if rects:
            txt = ("{\\an7\\pos(0,0)\\p1\\1c&HDBD223&\\1a&H00&}"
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
        # V3: ExtraBold 64px, BorderStyle 3 = opaque box behind the text,
        # Outline 4 + Shadow 2, MarginV 400 -> subtitle zone y1320-1520.
        # Primary=yellow (sung), Secondary=white (unsung) for karaoke fill.
        "Style: Default,Be Vietnam Pro ExtraBold,64,&H000B9EF5,&H00FFFFFF,&H00240F07,"
        "&HCC000000,0,0,0,0,100,100,0,0,3,4,2,2,60,170,400,1",
        "Style: Progress,Be Vietnam Pro,20,&H00FFFFFF,&H00FFFFFF,&H00000000,"
        "&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
        "Effect, Text",
        # background track: white 20% over the whole segment
        "Dialogue: 0,0:00:00.00,%s,Progress,,0,0,0,,{\\an7\\pos(0,0)\\p1"
        "\\1c&HFFFFFF&\\1a&HCC&}m 60 1565 l 910 1565 l 910 1573 l 60 1573{\\p0}"
        % ass_time(rend),
    ]
    for (st, en, txt) in sorted(prog, key=lambda e: e[0]):
        lines.append("Dialogue: 0,%s,%s,Progress,,0,0,0,,%s"
                     % (ass_time(st), ass_time(en), txt))
    for (st, en, txt) in events:
        lines.append("Dialogue: 0,%s,%s,Default,,0,0,0,,%s"
                     % (ass_time(st), ass_time(en), txt))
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
    else:
        base = base_frame(None, None, None, set(), CYAN, outro=True,
                          question=cfg["outro_question"])
        base_p = os.path.join(workdir, tag + "_base.png")
        base.save(base_p)
        tag_p = None
    mask_p, border_p = shared_overlays(workdir)
    ass_p = os.path.join(workdir, tag + ".ass")
    n_ev, n_prog = build_ass(seg, all_words, spans, ass_p)
    out_p = os.path.join(workdir, tag + ".mp4")

    inputs = []
    fc = []
    if seg["photo"]:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", crop_p]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", mask_p]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", base_p]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", tag_p]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{rend + 0.5:.3f}",
                   "-i", border_p]
        spanf = max(2, int(round(seg["span_ms"] / 1000.0 * FPS)))
        fc.append("[0:v]zoompan=z='min(1.07,1+0.07*on/%d)':d=1:s=850x885"
                  ":fps=30,format=yuva444p[stage]" % (spanf - 1))
        fc.append("[stage][1:v]alphamerge[staged]")
        fc.append("[2:v][staged]overlay=60:405[bg]")
        fc.append("[bg][3:v]overlay=0:0[tagged]")
        fc.append("[tagged][4:v]overlay=0:0[bord]")
        last = "[bord]"
        # V3: no intro mascot (roundup intro block is dropped)
        fc.append("[bord]null[v]")
        fc.append("[v]subtitles=%s:fontsdir=%s[out]" % (ass_p, FONTS_DIR))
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
    # name -> (t_v3, t_v2) ; v2 times stay inside the V2 durations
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
        for tag, src, t in (("v3", final, t2), ("v2", v1_final, t1)):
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
