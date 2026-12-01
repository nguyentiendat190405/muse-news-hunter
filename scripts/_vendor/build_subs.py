#!/usr/bin/env python3
"""VENDORED copy of ~/workspace/youtube/tam-thuc-an-nhien/build_subs.py
(vendored 2026-11-15 for MUSE NEWS HUNTER portability - the original lives
outside this skill; this copy makes the skill self-contained so it can be
moved to another Muse account without the youtube/ workspace).

Only the DEFINITIONS section is used (build_v3_audio.py cuts the source at
the Tap-5 section divider and execs the part before it).
Do NOT edit the vendored logic without noting the change here; the upstream
file is the reference.
Original file: ~/workspace/youtube/tam-thuc-an-nhien/build_subs.py
Vendored: 2026-11-15
"""
#!/usr/bin/env python3
"""Build .srt and .ass subtitles for Jataka Tap 5 & 6 from silencedetect data.
Words are timed by distributing them uniformly across detected speech segments
(gaps >= 0.3s at -45dB). Cues are phrases split at punctuation; cue boundaries
therefore fall on real pauses. Text matches the approved narration 100%.
"""
import re

GOLD = r"{\c&H00D7FF&}"
WHITE = r"{\c&HFFFFFF&}"

def fmt_srt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def fmt_ass(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def speech_segments(silences, total):
    """silences: list of (start,end). Return list of (start,end) speech spans."""
    segs, cur = [], 0.0
    for s, e in silences:
        if s > cur:
            segs.append((cur, s))
        cur = max(cur, e)
    if cur < total:
        segs.append((cur, total))
    return segs

def word_times(phrases, segs):
    """Return list of (word, start, end) by uniform distribution over speech."""
    words = []
    for ph in phrases:
        words.extend(ph.split())
    total_speech = sum(e - s for s, e in segs)
    rate = len(words) / total_speech  # words per second of speech
    out, wi = [], 0
    for s, e in segs:
        n = int(round((e - s) * rate))
        n = max(0, min(n, len(words) - wi))
        for k in range(n):
            t0 = s + (e - s) * k / max(n, 1)
            t1 = s + (e - s) * (k + 1) / max(n, 1)
            out.append((words[wi], t0, t1))
            wi += 1
    # leftover words (rounding) -> append to last segment end
    while wi < len(words):
        out.append((words[wi], segs[-1][1] - 0.01, segs[-1][1]))
        wi += 1
    return out

def build(phrases, silences, total):
    segs = speech_segments(silences, total)
    wt = word_times(phrases, segs)
    cues, idx = [], 0
    for ph in phrases:
        n = len(ph.split())
        ws = wt[idx:idx + n]
        idx += n
        start = ws[0][1] - 0.05
        end = ws[-1][2] + 0.12
        cues.append((max(0.0, start), end, ph))
    # clamp overlaps: end must not pass next cue start
    for i in range(len(cues) - 1):
        if cues[i][1] > cues[i + 1][0]:
            cues[i] = (cues[i][0], cues[i + 1][0] - 0.02, cues[i][2])
    # last cue must end inside video duration
    if cues and cues[-1][1] > total:
        cues[-1] = (cues[-1][0], total - 0.05, cues[-1][2])
    return cues

def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (s, e, text) in enumerate(cues, 1):
            f.write(f"{i}\n{fmt_srt(s)} --> {fmt_srt(e)}\n{text}\n\n")

def goldify(text, keywords):
    """Wrap keyword occurrences (case-insensitive, keep original case) in gold."""
    # split keeping delimiters; match longest keywords first
    pat = re.compile("(" + "|".join(re.escape(k) for k in sorted(keywords, key=len, reverse=True)) + ")", re.I)
    def rep(m):
        return GOLD + m.group(0) + WHITE
    return pat.sub(rep, text)

def split_lines(text, maxlen=42):
    """Insert \\N at a space near the middle of the VISIBLE text.
    text is already goldified: never split inside a gold span (between the
    gold-open and gold-close tags) and never split inside a tag itself."""
    # parse into (gold?, chunk) segments
    segs = []
    i = 0
    gold = False
    buf = ""
    while i < len(text):
        if text.startswith("{\\c&H00D7FF&}", i):
            if buf:
                segs.append((gold, buf)); buf = ""
            gold = True
            i += len("{\\c&H00D7FF&}")
        elif text.startswith("{\\c&HFFFFFF&}", i):
            if buf:
                segs.append((gold, buf)); buf = ""
            gold = False
            i += len("{\\c&HFFFFFF&}")
        else:
            buf += text[i]
            i += 1
    if buf:
        segs.append((gold, buf))
    visible = "".join(t for _, t in segs)
    if len(visible) <= maxlen:
        return text
    # candidate split positions (visible index of a space NOT inside gold)
    mid = len(visible) // 2
    cands = []
    vpos = 0
    for g, t in segs:
        for j, ch in enumerate(t):
            if ch == " " and not g:
                cands.append(vpos + j)
        vpos += len(t)
    if not cands:
        return text
    vi = min(cands, key=lambda x: abs(x - mid))
    # map visible index -> raw index
    raw_i, v = 0, 0
    # rebuild raw while tracking visible positions
    out = []
    # simpler: walk raw text, counting visible chars, replace the space at vi
    res = []
    i = 0
    v = 0
    done = False
    while i < len(text):
        if text.startswith("{\\c&H00D7FF&}", i) or text.startswith("{\\c&HFFFFFF&}", i):
            tag = "{\\c&H00D7FF&}" if text.startswith("{\\c&H00D7FF&}", i) else "{\\c&HFFFFFF&}"
            res.append(tag)
            i += len(tag)
        else:
            if text[i] == " " and v == vi and not done:
                res.append("\\N")
                done = True
            else:
                res.append(text[i])
            v += 1
            i += 1
    return "".join(res)

def write_ass(cues, keywords, path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,60,60,110,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(header)
        for s, e, text in cues:
            disp = split_lines(goldify(text, keywords))
            f.write(f"Dialogue: 0,{fmt_ass(s)},{fmt_ass(e)},Default,,0,0,0,,{disp}\n")

# ---------------- Tập 5 ----------------
tap5_silences = [(0, 0.445417), (1.790833, 2.228708), (5.287583, 5.931917),
    (8.1825, 8.660292), (10.35725, 11.005333), (12.920417, 13.417125),
    (15.575917, 16.203917), (19.04525, 19.635875), (21.845792, 22.45475),
    (23.017, 23.546958), (24.853917, 25.499792), (27.35075, 27.988333),
    (28.596958, 29.0555), (30.510583, 31.042875), (32.72925, 33.480167),
    (34.087417, 34.566625), (35.589, 35.95225), (37.031917, 37.671333),
    (39.127, 39.656167), (40.232958, 40.793375), (42.504375, 42.84)]
tap5_phrases = [
    "Một đấu gạo nhỏ bé,",
    "vậy mà có kẻ đổi lấy cả năm trăm con ngựa quý.",
    "Vua tham lam đuổi Bồ-tát hiền trí,",
    "chọn một kẻ ngốc thế chỗ.",
    "Người buôn dắt năm trăm ngựa tới,",
    "kẻ ngốc định giá bằng một đấu gạo.",
    "Bồ-tát mách người buôn hỏi hắn trước vua:",
    "vậy một đấu gạo đáng giá bao nhiêu?",
    "Hắn đáp: cả thành Ba-la-nại!",
    "Vua xấu hổ,",
    "đuổi hắn.",
    "Phật dạy: trí tuệ thấy giá trị thật,",
    "tham lam chỉ thấy lợi trước mắt.",
    "Chúa dạy: kho tàng ở đâu,",
    "lòng ngươi ở đó.",
    "Từng định giá sai điều gì?",
    "Bình luận.",
    "Vậy thì hãy nhớ kỹ rằng",
]
tap5_keywords = ["một đấu gạo", "năm trăm con ngựa", "cả thành Ba-la-nại", "xấu hổ"]

# ---------------- Tập 6 ----------------
tap6_silences = [(2.199583, 2.585208), (4.444792, 4.879292), (6.049167, 6.360542),
    (7.501833, 8.034792), (10.689583, 11.240292), (12.837583, 13.207208),
    (14.467625, 14.804167), (15.815708, 16.282667), (17.801958, 18.234),
    (19.894042, 20.353708), (21.427792, 21.895208), (22.449375, 22.811042),
    (24.519208, 24.961875), (26.771667, 27.334167), (27.91425, 28.28475),
    (29.816958, 30.342625), (32.091583, 32.468917), (33.251083, 33.633),
    (34.77475, 35.16)]
tap6_phrases = [
    "Ba hoàng tử bước xuống hồ nước quỷ,",
    "chỉ người biết thiên pháp mới trở lên.",
    "Ba hoàng tử vào rừng,",
    "mẹ kế đòi vương quốc.",
    "Hồ quỷ bắt ăn thịt ai xuống",
    "mà không biết thiên pháp.",
    "Em út đáp mặt trời mặt trăng,",
    "em giữa đáp bốn phương,",
    "cả hai bị giam.",
    "Anh cả không xuống,",
    "đáp: biết hổ thẹn và sợ làm ác,",
    "quỷ thả cả hai.",
    "Phật dạy: tàm và quý chính là thiên pháp,",
    "biết hổ thẹn, sợ làm ác.",
    "Chúa dạy: phúc cho ai có lòng trong sạch.",
    "Điều gì khiến bạn biết hổ thẹn?",
    "Bình luận nhé.",
    "Và câu trả lời là",
]
tap6_keywords = ["thiên pháp", "tàm và quý", "hổ thẹn", "sợ làm ác"]

import sys
base5 = "/home/hatch/workspace/youtube/tam-thuc-an-nhien/tap5build"
base6 = "/home/hatch/workspace/youtube/tam-thuc-an-nhien/tap6build"

for name, phrases, sil, total, base, kw in [
    ("TAP5", tap5_phrases, tap5_silences, 42.84, base5, tap5_keywords),
    ("TAP6", tap6_phrases, tap6_silences, 35.16, base6, tap6_keywords),
]:
    cues = build(phrases, sil, total)
    # verify text matches narration 100%
    joined = " ".join(c[2] for c in cues)
    print(f"== {name}: {len(cues)} cues, words={len(joined.split())}")
    for i, (s, e, t) in enumerate(cues, 1):
        print(f"  {i:2d} {fmt_srt(s)} --> {fmt_srt(e)}  {t}")
    write_srt(cues, f"{base}/{name.lower()}-subs.srt")
    write_ass(cues, kw, f"{base}/{name.lower()}-subs.ass")
    print(f"  wrote {base}/{name.lower()}-subs.srt and .ass")
