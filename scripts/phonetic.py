#!/usr/bin/env python3
"""Phonetic dictionary for MUSE NEWS HUNTER / NHIP TIN 24H (V3, 15/11/2026).

normalize_for_tts() rewrites text ONLY for the TTS input. Subtitles,
headlines and on-screen text keep the original standard spelling.

Rules applied:
  - Pleiku   -> Pờ-lây-cu  (V1/V2 TTS read it as "Pku"; Whisper verify hears
                all 3 syllables but Olivia hears "Pku" — NOT finally settled,
                Olivia will listen head-to-head v1/v2/v4)
  - Gia Lai  -> Dza Lai    (added V3.5 15/11/2026: TTS reads "Gia Lai" flat/
                ambiguous; phonetic input only — subtitles/headlines keep
                standard spelling "Gia Lai")
  - Qatar    -> Ca-ta      (V1 TTS read it as "Wata")
  - TikTok / TikToker -> Tích-tóc / Tích-tóc-cơ
  - VFF      -> Liên đoàn Bóng đá Việt Nam
  - TP.HCM (and variants TP. HCM / Tp.HCM) -> Thành phố Hồ Chí Minh
  - USD      -> đô la Mỹ
  - 100.000  -> một trăm nghìn
  - 24H      -> hai mươi bốn giờ  (brand outro "Nhịp Tin 24H")
  - U23      -> U hai mươi ba    (Breaking phrase: "giải U23 Gia Lai
                                  VTV Cup 2026")
Scores (V3, added 15/11/2026 — regex with word boundaries, only when the
score stands alone, so dates/times are never touched):
  - 1-1 -> một đều, 3-0 -> ba không, 2-1 -> hai một, 1-0 -> một không
  (V2 read bare "1-1" as "mười một" — confirmed by the phonetic tests.)
Kept UNCHANGED (read acceptably by the vi TTS voice, per task brief):
  Hun Sen, VTV Cup, VTV, Minh Tâm, Minh Hoàng, Đinh Hồng Vinh,
  Tô Lâm, Trịnh Văn Quyết, Hương Trần Kiều Dung, Bùi Văn Ba,
  Nguyễn Tấn Phúc, A Tý, Campuchia, Đồng Nai, Hà Nội.
  ("Gia Lai" was in this list until V3.5 — moved to PHONETIC as "Dza Lai".)
"""
import re

# Ordered longest-first so e.g. "TikToker" is replaced before "TikTok"
# and "TP.HCM" before any shorter fragment. Keys are matched case
# -sensitively for proper nouns; the two case variants of TP.HCM are
# listed explicitly.
PHONETIC = {
    "TikToker": "Tích-tóc-cơ",
    "TikTok": "Tích-tóc",
    "Pleiku": "Pờ-lây-cu",
    "Gia Lai": "Dza Lai",  # V3.5 15/11/2026 — TTS input only; on-screen text keeps "Gia Lai"
    "Qatar": "Ca-ta",
    "TP.HCM": "Thành phố Hồ Chí Minh",
    "TP. HCM": "Thành phố Hồ Chí Minh",
    "Tp.HCM": "Thành phố Hồ Chí Minh",
    "VFF": "Liên đoàn Bóng đá Việt Nam",
    "USD": "đô la Mỹ",
    "100.000": "một trăm nghìn",
    "24H": "hai mươi bốn giờ",
    "U23": "U hai mươi ba",
}

# Scores: word-boundary regex so "1-1" inside a date/time is untouched.
# Order matters only for readability; patterns do not overlap.
SCORES = {
    # (?<![\w-]) / (?![\w-]): score must stand alone — a date fragment
    # like "1-1-2026" is NOT replaced (the "-" after the 2nd digit blocks it).
    r"(?<![\w-])1-1(?![\w-])": "một đều",
    r"(?<![\w-])3-0(?![\w-])": "ba không",
    r"(?<![\w-])2-1(?![\w-])": "hai một",
    r"(?<![\w-])1-0(?![\w-])": "một không",
    r"(?<![\w-])0-0(?![\w-])": "không đều",
    r"(?<![\w-])2-0(?![\w-])": "hai không",
    r"(?<![\w-])0-1(?![\w-])": "không một",
    r"(?<![\w-])3-1(?![\w-])": "ba một",
}

# Pre-sorted replacement list (longest key first).
_SORTED = sorted(PHONETIC.items(), key=lambda kv: -len(kv[0]))
_SCORE_RES = [(re.compile(p), dst) for p, dst in SCORES.items()]


def normalize_for_tts(text: str) -> str:
    """Return the TTS input text with phonetic substitutions applied."""
    out = text
    for src, dst in _SORTED:
        out = out.replace(src, dst)
    for pat, dst in _SCORE_RES:
        out = pat.sub(dst, out)
    return out


if __name__ == "__main__":
    tests = [
        ("Phút 48, sân Pleiku như nổ tung.", "Phút 48, sân Pờ-lây-cu như nổ tung."),
        ("Việt Nam gặp Qatar.", "Việt Nam gặp Ca-ta."),
        ("chủ tài khoản TikTok A Tý TikTok.", "chủ tài khoản Tích-tóc A Tý Tích-tóc."),
        ("Công an TP.HCM khởi tố", "Công an Thành phố Hồ Chí Minh khởi tố"),
        ("Phần thưởng: một trăm nghìn đô la Mỹ.", "Phần thưởng: một trăm nghìn đô la Mỹ."),
        ("Theo dõi Nhịp Tin 24H.", "Theo dõi Nhịp Tin hai mươi bốn giờ."),
        ("U23 Việt Nam vô địch", "U hai mươi ba Việt Nam vô địch"),
        ("Minh Tâm sút căng, gỡ hòa 1-1.", "Minh Tâm sút căng, gỡ hòa một đều."),
        ("Việt Nam thắng Thái Lan 3-0, Singapore 1-0.", "Việt Nam thắng Thái Lan ba không, Singapore một không."),
        ("Ngày 1-1-2026 không đổi, giờ 11:30 không đổi.", "Ngày 1-1-2026 không đổi, giờ 11:30 không đổi."),
        ("Chủ tịch nước Tô Lâm hội kiến Chủ tịch Thượng viện Campuchia Hun Sen.",
         "Chủ tịch nước Tô Lâm hội kiến Chủ tịch Thượng viện Campuchia Hun Sen."),
        ("lượt cuối giải U23 Gia Lai VTV Cup 2026,",
         "lượt cuối giải U hai mươi ba Dza Lai VTV Cup 2026,"),
        ("Đội Gia Lai thắng trên sân Gia Lai.",
         "Đội Dza Lai thắng trên sân Dza Lai."),
    ]
    ok = True
    for src, want in tests:
        got = normalize_for_tts(src)
        status = "OK " if got == want else "FAIL"
        if got != want:
            ok = False
        print(f"{status} {src!r}\n     -> {got!r}")
    raise SystemExit(0 if ok else 1)
