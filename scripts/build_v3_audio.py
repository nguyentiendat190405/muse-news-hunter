#!/usr/bin/env python3
"""V3 audio build for MUSE NEWS HUNTER / NHIP TIN 24H (15/11/2026).

Changes vs build_v2_audio.py (V2 kept untouched):
  * Voice: avocado_v2:vdc_2561 (Tender Cushion) speed 102 — VOICE IS
    **PENDING OLIVIA'S CHOICE** after listening to output/voice-samples/
    (10 files, same 22-word sentence). Fallback if she rejects it: 3494
    speed 102. There is NO native Northern Vietnamese voice in the
    catalogue (1218 voices = 1203 en + 15 fr, 0 vi) — do NOT claim V3
    has a "chuẩn VTV24" voice.
  * Phonetic: phonetic.py V3 (scores 1-1->"một đều" etc. via word-boundary
    regex; Pleiku kept "Pờ-lây-cu", NOT finally settled — Olivia listens
    head-to-head).
  * Per-PHRASE TTS (not per-block): each phrase is rendered separately,
    leading/trailing silence is TRIMMED (silencedetect), so every block's
    start_ms in timeline.json is the TRUE first-speech instant — the V2
    bug (word timestamps estimated, mp3 leading silence 150-510ms) is
    gone. Gaps are then inserted EXPLICITLY:
      - 0.30s after each news-item headline phrase (roundup: "Tin một,
        pháp luật." etc.; breaking: after the hook climax phrase 3,
        i.e. the hook->context boundary is 0.30s instead of 0.25s —
        breaking has a single story, no spoken headline phrase);
      - 0.20s after a phrase ending in "." / "?" (sentence/clause boundary);
      - 0.10s after a phrase ending in "," (comma boundary);
      - 0.25s between blocks (unchanged).
    These gaps are real silence in full.mp3, so the video transitions
    (composite_v3.py) can sit inside them.
  * ROUNDUP: intro block DROPPED ("Bốn tin tối 14 tháng 11." is gone).
    Narration starts straight into Tin 1; the on-screen Tin 1 headline +
    best photo at 00:00 IS the hook. No extra hook sentence was added
    (it would duplicate Tin 1's first phrase).
  * Outro split into 2 phrases ("Theo dõi Nhịp Tin 24H." /
    "Hẹn gặp lại bạn lúc 12 giờ trưa và 20 giờ tối mỗi ngày.").
  * Whoosh 0.2s at each inter-block pause start + ident 0.9s appended
    after narration (as V2). Background bed is NOT mixed here — see
    build_bed_v3.py (News Beat bed, -26dB, sidechain ducking test).
  * Duration gate: total (narration + ident) must be <= 59s; if over,
    trim words (never speed > 105).

Usage: python3 build_v3_audio.py [--video breaking|roundup|all]
Outputs to output/videos/2026-11-15-{breaking,roundup}-v3/audio/:
  <phrase files> ph00.mp3..., full_narr.mp3 (narration+whoosh, no ident),
  full.mp3 (narration+whoosh+ident), timeline.json, subs.vi.srt,
  narration_phonetic.txt
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from phonetic import normalize_for_tts  # noqa: E402

TTS = "/opt/hatch/bin/tts"
VOICE = "avocado_v2:vdc_2561"
SPEED = 102
PAUSE_BLOCK_S = 0.25
PAUSE_HEADLINE_S = 0.30
PAUSE_SENTENCE_S = 0.20
PAUSE_COMMA_S = 0.10
IDENT_S = 0.9
OUTRO = ("Theo dõi Nhịp Tin 24H. Hẹn gặp lại bạn lúc 12 giờ trưa "
         "và 20 giờ tối mỗi ngày.")
OUTRO_PHRASES = ["Theo dõi Nhịp Tin 24H.",
                 "Hẹn gặp lại bạn lúc 12 giờ trưa và 20 giờ tối mỗi ngày."]
IDENT = BASE / "branding" / "audio" / "ident.mp3"
WHOOSH = BASE / "branding" / "audio" / "whoosh.wav"

BREAKING = [
    "Phút 48, sân Pleiku như nổ tung.",
    "Minh Tâm sút căng, gỡ hòa 1-1.",
    "Và U23 Việt Nam lên ngôi vô địch.",
    "Tối 14 tháng 11, lượt cuối giải U23 Gia Lai VTV Cup 2026,",
    "Việt Nam gặp Qatar.",
    "Chỉ cần hòa là vô địch,",
    "nhưng đội chủ nhà bị dẫn trước trong hiệp một.",
    "Đầu hiệp hai, Minh Hoàng căng ngang,",
    "Minh Tâm dứt điểm gỡ hòa.",
    "Việt Nam giữ tỉ số,",
    "vô địch với bảy điểm, hơn Qatar hai điểm.",
    "Trước đó, Việt Nam thắng Thái Lan ba không,",
    "Singapore một không.",
    "Minh Tâm ghi ba trong năm bàn của đội.",
    "Phần thưởng: một trăm nghìn đô la Mỹ.",
    "Huấn luyện viên Đinh Hồng Vinh gọi đây là bước đệm.",
    "Minh Tâm có xứng đáng là cầu thủ hay nhất giải?",
]
ROUNDUP_TIN1 = [
    "Tin một, pháp luật.",
    "Công an Thành phố Hồ Chí Minh khởi tố Nguyễn Tấn Phúc,",
    "chủ tài khoản TikTok A Tý TikTok.",
    "Phúc đăng video hướng dẫn mua bán, sử dụng ma túy.",
]
ROUNDUP_TIN2 = [
    "Tin hai, an toàn.",
    "Nổ cửa hàng gas đường Bùi Văn Ba, trưa 13 tháng 11,",
    "hai người tử vong, mười người bị thương.",
    "Hai căn nhà sập hoàn toàn.",
    "Đường vẫn phong tỏa để di dời bình gas.",
]
ROUNDUP_TIN3 = [
    "Tin ba, kinh tế.",
    "Đoàn Luật sư Hà Nội xóa tên Trịnh Văn Quyết",
    "và Hương Trần Kiều Dung,",
    "vì chứng chỉ hành nghề bị thu hồi sau khi bị kết án.",
]
ROUNDUP_TIN4 = [
    "Tin bốn, đối ngoại.",
    "Chủ tịch nước Tô Lâm hội kiến Chủ tịch Thượng viện Campuchia Hun Sen.",
]
# Roundup V3: NO intro phrase. Outro = question + 2 outro phrases.
ROUNDUP_OUTRO = ["Tin nào bạn quan tâm nhất?"] + OUTRO_PHRASES

VIDEOS = {
    "breaking": {
        "out_dir": BASE / "output" / "videos" / "2026-11-15-breaking-v3" / "audio",
        "blocks": [
            ("hook", "HOOK", BREAKING[0:3], True),        # headline pause at end
            ("context", "CONTEXT", BREAKING[3:7], False),
            ("development", "DEVELOPMENT", BREAKING[7:14], False),
            ("impact", "IMPACT", BREAKING[14:16], False),
            ("ending", "ENDING", BREAKING[16:17], False),
            ("outro", "OUTRO", OUTRO_PHRASES, False),
        ],
    },
    "roundup": {
        "out_dir": BASE / "output" / "videos" / "2026-11-15-roundup-v3" / "audio",
        "blocks": [
            ("tin1", "TIN1", ROUNDUP_TIN1, True),
            ("tin2", "TIN2", ROUNDUP_TIN2, True),
            ("tin3", "TIN3", ROUNDUP_TIN3, True),
            ("tin4", "TIN4", ROUNDUP_TIN4, True),
            ("outro", "OUTRO", ROUNDUP_OUTRO, False),
        ],
    },
}
# headline_phrase: index (within block) of the headline phrase, or None.
# For breaking/hook the headline pause is applied AFTER the block (the
# hook->context boundary becomes 0.30s); see gap_after() below.


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"cmd failed ({r.returncode}): {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def ffprobe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip()) * 1000.0


def render_tts(text, out_path):
    """Render one phrase with TTS vdc_2561 speed 102, retry once."""
    for attempt in (1, 2):
        r = subprocess.run(
            [TTS, "speak", "--text", text, "--language", "vi",
             "--voice", VOICE, "--speed", str(SPEED), "--output", str(out_path)],
            capture_output=True, text=True, timeout=300)
        if r.returncode == 0 and out_path.exists() and out_path.stat().st_size > 0:
            return
        print(f"  TTS attempt {attempt} failed for {out_path.name}: "
              f"{r.stderr[-500:]}", flush=True)
        time.sleep(5)
    raise RuntimeError(f"TTS failed twice for {out_path}")


# ---- reuse build_subs.py helpers (definitions only, no demo section) ----
# Vendored copy FIRST (scripts/_vendor/build_subs.py, vendored 2026-11-15 —
# makes this skill self-contained for transfer to another Muse account);
# falls back to the old youtube workspace path only if the vendor is missing.
_VENDOR_SUBS = Path(__file__).resolve().parent / "_vendor" / "build_subs.py"
_BUILD_SUBS = _VENDOR_SUBS if _VENDOR_SUBS.exists() else (
    Path.home() / "workspace" / "youtube" / "tam-thuc-an-nhien" / "build_subs.py")
_src = _BUILD_SUBS.read_text(encoding="utf-8")
_cut = _src.index("# ---------------- Tập 5 ----------------")
_ns = {}
exec(compile(_src[:_cut], str(_BUILD_SUBS), "exec"), _ns)
speech_segments = _ns["speech_segments"]
word_times = _ns["word_times"]
fmt_srt = _ns["fmt_srt"]


def silences_of(path, d="0.08"):
    r = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(path), "-af",
         f"silencedetect=noise=-45dB:d={d}", "-f", "null", "-"],
        capture_output=True, text=True)
    starts = re.findall(r"silence_start: ([\d.]+)", r.stderr)
    ends = re.findall(r"silence_end: ([\d.]+)", r.stderr)
    return list(zip([float(x) for x in starts], [float(x) for x in ends]))


def trim_speech(src, dst):
    """Trim leading/trailing silence; return (speech_start_s, speech_end_s, dur_s)."""
    total = ffprobe_duration(src) / 1000.0
    sil = silences_of(src)
    start, end = 0.0, total
    if sil:
        if sil[0][0] <= 0.05:
            start = sil[0][1]
        if sil[-1][1] >= total - 0.05:
            end = sil[-1][0]
    if end - start < 0.2:
        start, end = 0.0, total
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-to",
         f"{end:.3f}", "-i", str(src), "-ar", "24000", "-ac", "1",
         "-b:a", "128k", str(dst)])
    return start, end, end - start


def phonetic_word_map(phrases):
    phon_phrases, spans, flat = [], [], []
    for ph in phrases:
        toks = []
        for w in ph.split():
            exp = normalize_for_tts(w).split()
            spans.append((len(flat), len(flat) + len(exp)))
            flat.extend(exp)
            toks.extend(exp)
        phon_phrases.append(" ".join(toks))
    return phon_phrases, spans, flat


def phrase_word_times(phrase, trimmed_path, dur_s):
    """Word times for ORIGINAL words of one phrase, timed on its audio."""
    phon_phrases, spans, flat = phonetic_word_map([phrase])
    sil = silences_of(trimmed_path, d="0.15")
    segs = speech_segments(sil, dur_s)
    if not segs:
        segs = [(0.0, dur_s)]
    wt = word_times(phon_phrases, segs)
    assert len(wt) == len(flat), f"word_times gave {len(wt)} for {len(flat)} tokens"
    words = []
    for w, (a, b) in zip(phrase.split(), spans):
        words.append((w, wt[a][1], wt[b - 1][2]))
    return words



def block_word_times(phrases, trimmed_path, dur_s):
    """Word times + phrase cues for a BLOCK-level render (V2 method).

    Used only for tin3: per-phrase TTS of "Trịnh Văn Quyết" makes the
    model repeat the name 3x (5.5s for 3 words) / hallucinate extra
    sentences (24.8s combined). A single block-level render reads it
    correctly once (8.76s, Whisper-verified). Trade-off, documented:
    tin3 gets NO inserted 0.3s/0.2s intra-block gaps — only the TTS's
    own natural pauses; the 0.25s inter-block pause still applies.
    """
    phon_phrases, spans, flat = phonetic_word_map(phrases)
    sil = silences_of(trimmed_path, d="0.15")
    segs = speech_segments(sil, dur_s)
    if not segs:
        segs = [(0.0, dur_s)]
    wt = word_times(phon_phrases, segs)
    assert len(wt) == len(flat), f"word_times gave {len(wt)} for {len(flat)} tokens"
    words = []
    for w, (a, b) in zip(" ".join(phrases).split(), spans):
        words.append((w, wt[a][1], wt[b - 1][2]))
    cues, idx = [], 0
    for ph in phrases:
        n = len(ph.split())
        ws = words[idx:idx + n]
        idx += n
        cues.append((max(0.0, ws[0][1] - 0.05), ws[-1][2] + 0.12, ph))
    for i in range(len(cues) - 1):
        if cues[i][1] > cues[i + 1][0]:
            cues[i] = (cues[i][0], cues[i + 1][0] - 0.02, cues[i][2])
    if cues and cues[-1][1] > dur_s:
        cues[-1] = (cues[-1][0], dur_s - 0.05, cues[-1][2])
    return words, cues

def gap_after(block_id, phrase_idx, n_phrases_in_block, is_last_block,
              headline_pause_at_end):
    """Gap (seconds) inserted AFTER this phrase."""
    if is_last_block and phrase_idx == n_phrases_in_block - 1:
        return 0.0  # end of narration; ident follows with no gap
    if phrase_idx == n_phrases_in_block - 1:
        # end of block -> inter-block pause; 0.30s if headline pause applies
        return PAUSE_HEADLINE_S if headline_pause_at_end else PAUSE_BLOCK_S
    phrase = None  # filled by caller via text
    return None


def build_video(name, cfg):
    out_dir = cfg["out_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n===== {name.upper()} (V3, voice {VOICE} speed {SPEED}) =====", flush=True)
    tmp = Path("/tmp/nhiptin_v3_audio")
    tmp.mkdir(exist_ok=True)
    blocks_out, cues_all, phon_lines = [], [], []
    # timeline items: ("audio", path) or ("sil", seconds); also track positions
    items = []          # (kind, path_or_seconds)
    phrase_meta = []    # (block_id, phrase_idx, phrase, audio_path, dur_s)
    t_ms = 0.0
    whoosh_at = []
    for bi, (bid, label, phrases, headline_pause_at_end) in enumerate(cfg["blocks"]):
        is_last_block = (bi == len(cfg["blocks"]) - 1)
        block_start_ms = None
        block_end_ms = None
        block_words = []
        if bid == "tin3":
            # BLOCK-LEVEL render (see block_word_times docstring): the
            # per-phrase TTS of "Trịnh Văn Quyết" repeats/hallucinates.
            block_text = " ".join(phrases)
            phon = normalize_for_tts(block_text)
            raw = out_dir / "tin3_block_raw.mp3"
            trim = out_dir / "tin3_block.mp3"
            if not trim.exists():
                print(f"[{label}] TTS whole-block (glitch workaround): "
                      f"{block_text[:60]}...", flush=True)
                render_tts(phon, raw)
                s0, s1, dur = trim_speech(raw, trim)
                print(f"    trimmed {s0:.2f}-{s1:.2f}s -> {dur:.2f}s", flush=True)
            else:
                dur = ffprobe_duration(trim) / 1000.0
                print(f"[{label}] reuse tin3_block.mp3: {dur:.2f}s", flush=True)
            block_start_ms = t_ms
            words, cues = block_word_times(phrases, trim, dur)
            for w, s, e in words:
                block_words.append({"w": w,
                                    "start_ms": int(round(t_ms + s * 1000)),
                                    "end_ms": int(round(t_ms + e * 1000))})
            for s, e, txt in cues:
                cues_all.append((t_ms / 1000.0 + s, t_ms / 1000.0 + e, txt))
            phon_lines.append(f"[{label}] tin3_block.mp3 (whole-block render, "
                              f"glitch workaround)\n  ORIG: {block_text}\n  TTS : {phon}\n")
            items.append(("audio", trim))
            t_ms += dur * 1000.0
            block_end_ms = t_ms
            if not is_last_block:
                items.append(("sil", PAUSE_BLOCK_S))
                t_ms += PAUSE_BLOCK_S * 1000.0
                whoosh_at.append(block_end_ms)
            blocks_out.append({
                "id": bid, "label": label, "phrases": phrases,
                "tts_text": phon,
                "start_ms": int(round(block_start_ms)),
                "end_ms": int(round(block_end_ms)),
                "duration_ms": int(round(block_end_ms - block_start_ms)),
                "words": block_words,
                "render": "block-level (Trịnh Văn Quyết TTS glitch workaround)",
            })
            continue
        for pi, phrase in enumerate(phrases):
            phon = normalize_for_tts(phrase)
            raw = out_dir / f"{bid}_ph{pi:02d}_raw.mp3"
            trim = out_dir / f"{bid}_ph{pi:02d}.mp3"
            if not trim.exists():
                print(f"[{label}] TTS ph{pi}: {phrase[:48]}...", flush=True)
                render_tts(phon, raw)
                s0, s1, dur = trim_speech(raw, trim)
                print(f"    trimmed {s0:.2f}-{s1:.2f}s -> {dur:.2f}s", flush=True)
            else:
                dur = ffprobe_duration(trim) / 1000.0
                print(f"[{label}] reuse {trim.name}: {dur:.2f}s", flush=True)
            if block_start_ms is None:
                block_start_ms = t_ms
            words = phrase_word_times(phrase, trim, dur)
            for w, s, e in words:
                block_words.append({"w": w,
                                    "start_ms": int(round(t_ms + s * 1000)),
                                    "end_ms": int(round(t_ms + e * 1000))})
            cues_all.append((t_ms / 1000.0 + words[0][1],
                             t_ms / 1000.0 + words[-1][2] + 0.12, phrase))
            phon_lines.append(f"[{label}] {bid}_ph{pi:02d}.mp3\n  ORIG: {phrase}\n  TTS : {phon}\n")
            items.append(("audio", trim))
            phrase_meta.append((bid, pi, phrase, trim, dur))
            t_ms += dur * 1000.0
            block_end_ms = t_ms
            # --- gap after this phrase ---
            if is_last_block and pi == len(phrases) - 1:
                gap = 0.0
            elif pi == len(phrases) - 1:
                # end of block -> inter-block pause; breaking hook end is
                # the headline pause (0.30s), otherwise 0.25s
                gap = PAUSE_HEADLINE_S if bid == "hook" else PAUSE_BLOCK_S
            elif pi == 0 and bid.startswith("tin"):
                # headline phrase of a tin (first phrase): 0.30s
                gap = PAUSE_HEADLINE_S
            elif phrase.rstrip().endswith((".", "?", "!")):
                gap = PAUSE_SENTENCE_S
            elif phrase.rstrip().endswith(","):
                gap = PAUSE_COMMA_S
            else:
                gap = PAUSE_SENTENCE_S
            if gap > 0:
                items.append(("sil", gap))
                t_ms += gap * 1000.0
            if pi == len(phrases) - 1 and not is_last_block:
                whoosh_at.append(block_end_ms)  # pause start = speech end
        blocks_out.append({
            "id": bid, "label": label, "phrases": phrases,
            "tts_text": normalize_for_tts(" ".join(phrases)),
            "start_ms": int(round(block_start_ms)),
            "end_ms": int(round(block_end_ms)),
            "duration_ms": int(round(block_end_ms - block_start_ms)),
            "words": block_words,
        })
    narr_ms = t_ms
    # ---- concat narration (phrase audios + explicit silences) ----
    inputs, chain, srcs = [], [], []
    fi = 0   # input-file index (audio files only)
    si = 0   # silence-source counter
    for kind, val in items:
        if kind == "audio":
            inputs += ["-i", str(val)]
            chain.append(f"[{fi}:a]")
            fi += 1
        else:
            srcs.append(f"anullsrc=r=24000:cl=mono:duration={val}[s{si}]")
            chain.append(f"[s{si}]")
            si += 1
    fc = ";".join(srcs + ["".join(chain) +
                  f"concat=n={len(items)}:v=0:a=1[out]"])
    narr = tmp / f"{name}-narr.mp3"
    run(["ffmpeg", "-y", "-v", "error"] + inputs +
        ["-filter_complex", fc, "-map", "[out]", "-ar", "24000", "-ac", "1",
         "-b:a", "128k", str(narr)])
    narr_dur = ffprobe_duration(narr)
    assert abs(narr_dur - narr_ms) < 120, f"narr concat {narr_dur} != planned {narr_ms}"
    # ---- mix whoosh at each inter-block pause start ----
    mixed = tmp / f"{name}-mixed.mp3"
    inputs = ["-i", str(narr)] + ["-i", str(WHOOSH)] * len(whoosh_at)
    chains = []
    for j, t in enumerate(whoosh_at):
        chains.append(f"[{j + 1}:a]adelay={int(t)}:all=1,volume=0.6[w{j}]")
    mix_in = "[0:a]" + "".join(f"[w{j}]" for j in range(len(whoosh_at)))
    chains.append(f"{mix_in}amix=inputs={1 + len(whoosh_at)}:normalize=0[out]")
    run(["ffmpeg", "-y", "-v", "error"] + inputs +
        ["-filter_complex", ";".join(chains), "-map", "[out]",
         "-ar", "24000", "-ac", "1", "-b:a", "128k", str(mixed)])
    narr_only = out_dir / "full_narr.mp3"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mixed), "-c", "copy", str(narr_only)])
    # ---- append ident ----
    full = out_dir / "full.mp3"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mixed), "-i", str(IDENT),
         "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[out]",
         "-map", "[out]", "-ar", "24000", "-ac", "1", "-b:a", "128k", str(full)])
    full_ms = ffprobe_duration(full)
    run(["ffmpeg", "-v", "error", "-i", str(full), "-f", "null", "-"])
    # clamp cue overlaps (same rule as V2)
    for i in range(len(cues_all) - 1):
        if cues_all[i][1] > cues_all[i + 1][0]:
            cues_all[i] = (cues_all[i][0], cues_all[i + 1][0] - 0.02, cues_all[i][2])
    if cues_all and cues_all[-1][1] > narr_ms / 1000.0:
        cues_all[-1] = (cues_all[-1][0], narr_ms / 1000.0 - 0.05, cues_all[-1][2])
    timeline = {
        "video": name,
        "version": "v3",
        "voice": VOICE,
        "voice_status": "PENDING OLIVIA CHOICE — vdc_2561 speed 102 is the V3 render voice, NOT a locked VTV24 voice",
        "speed": SPEED,
        "blocks": blocks_out,
        "pause_between_blocks_ms": 250,
        "pause_headline_ms": 300,
        "pause_sentence_ms": 200,
        "pause_comma_ms": 100,
        "whoosh_file": str(WHOOSH),
        "whoosh_ms": 200,
        "whoosh_at_ms": [int(x) for x in whoosh_at],
        "ident": {"file": str(IDENT), "start_ms": int(round(narr_ms)),
                  "end_ms": int(round(narr_ms + 900)), "duration_ms": 900},
        "narration_ms": int(round(narr_ms)),
        "total_ms": int(round(full_ms)),
        "total_s": round(full_ms / 1000.0, 2),
        "within_59s": full_ms <= 59000,
    }
    (out_dir / "timeline.json").write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(out_dir / "subs.vi.srt", "w", encoding="utf-8") as fh:
        for i, (s, e, txt) in enumerate(cues_all, 1):
            fh.write(f"{i}\n{fmt_srt(s)} --> {fmt_srt(e)}\n{txt}\n\n")
    (out_dir / "narration_phonetic.txt").write_text(
        "".join(phon_lines), encoding="utf-8")
    print(f"[{name}] narration {narr_ms:.0f} ms + ident 900 ms -> full "
          f"{full_ms:.0f} ms ({full_ms / 1000:.2f}s) within_59s={full_ms <= 59000}",
          flush=True)
    return timeline


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", choices=["breaking", "roundup", "all"], default="all")
    args = ap.parse_args()
    keys = ["breaking", "roundup"] if args.video == "all" else [args.video]
    for k in keys:
        tl = build_video(k, VIDEOS[k])
        assert tl["within_59s"], f"{k} exceeds 59s: {tl['total_s']}s"


if __name__ == "__main__":
    main()
