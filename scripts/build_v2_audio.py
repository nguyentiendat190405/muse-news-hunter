#!/usr/bin/env python3
"""V2 audio build for MUSE NEWS HUNTER / NHIP TIN 24H (15/11/2026).

Audio-first timecode lock: each block is rendered as its own TTS mp3,
its exact duration is measured with ffprobe, and the full narration is
assembled from those blocks with 0.25s pauses between blocks. Images /
headlines / progress bar in the video stage must use the start_ms /
end_ms / duration_ms in timeline.json — never an even split.

Word timing reuses ~/workspace/youtube/tam-thuc-an-nhien/build_subs.py
(silencedetect + uniform word distribution over speech segments). The
module is loaded only up to its function definitions (the file's bottom
section runs the old Tap 5/6 demo builds, so it is NOT executed).

Phonetic input: text sent to TTS goes through phonetic.normalize_for_tts.
Subtitles and timeline phrase text keep the original standard spelling.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

BASE = Path.home() / "workspace" / "custom-skills" / "news-hunter"
sys.path.insert(0, str(BASE / "scripts"))
from phonetic import normalize_for_tts  # noqa: E402

TTS = "/opt/hatch/bin/tts"
PAUSE_S = 0.25
PAUSE_MS = 250
IDENT_S = 0.9
OUTRO = ("Theo dõi Nhịp Tin 24H. Hẹn gặp lại bạn lúc 12 giờ trưa "
         "và 20 giờ tối mỗi ngày.")
IDENT = BASE / "branding" / "audio" / "ident.mp3"
WHOOSH = BASE / "branding" / "audio" / "whoosh.wav"

# ---------------- exact V1 phrases (copied from the script files) -------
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
ROUNDUP = [
    "Bốn tin tối 14 tháng 11.",
    "Tin một, pháp luật.",
    "Công an Thành phố Hồ Chí Minh khởi tố Nguyễn Tấn Phúc,",
    "chủ tài khoản TikTok A Tý TikTok.",
    "Phúc đăng video hướng dẫn mua bán, sử dụng ma túy.",
    "Tin hai, an toàn.",
    "Nổ cửa hàng gas đường Bùi Văn Ba, trưa 13 tháng 11,",
    "hai người tử vong, mười người bị thương.",
    "Hai căn nhà sập hoàn toàn.",
    "Đường vẫn phong tỏa để di dời bình gas.",
    "Tin ba, kinh tế.",
    "Đoàn Luật sư Hà Nội xóa tên Trịnh Văn Quyết",
    "và Hương Trần Kiều Dung,",
    "vì chứng chỉ hành nghề bị thu hồi sau khi bị kết án.",
    "Tin bốn, đối ngoại.",
    "Chủ tịch nước Tô Lâm hội kiến Chủ tịch Thượng viện Campuchia Hun Sen.",
    "Tin nào bạn quan tâm nhất?",
]

VIDEOS = {
    "breaking": {
        "out_dir": BASE / "output" / "videos" / "2026-11-15-breaking-v2" / "audio",
        "blocks": [
            ("hook", "HOOK", BREAKING[0:3]),
            ("context", "CONTEXT", BREAKING[3:7]),
            ("development", "DEVELOPMENT", BREAKING[7:14]),
            ("impact", "IMPACT", BREAKING[14:16]),
            ("ending", "ENDING", BREAKING[16:17]),
            ("outro", "OUTRO", [OUTRO]),
        ],
    },
    "roundup": {
        "out_dir": BASE / "output" / "videos" / "2026-11-15-roundup-v2" / "audio",
        "blocks": [
            ("intro", "INTRO", ROUNDUP[0:1]),
            ("tin1", "TIN1", ROUNDUP[1:5]),
            ("tin2", "TIN2", ROUNDUP[5:10]),
            ("tin3", "TIN3", ROUNDUP[10:14]),
            ("tin4", "TIN4", ROUNDUP[14:16]),
            ("outro", "OUTRO", [ROUNDUP[16], OUTRO]),
        ],
    },
}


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
    """Render one block with TTS voice 3494 speed 90, retry once."""
    for attempt in (1, 2):
        r = subprocess.run(
            [TTS, "speak", "--text", text, "--language", "vi",
             "--voice", "3494", "--speed", "90", "--output", str(out_path)],
            capture_output=True, text=True, timeout=300)
        if r.returncode == 0 and out_path.exists() and out_path.stat().st_size > 0:
            return
        print(f"  TTS attempt {attempt} failed for {out_path.name}: "
              f"{r.stderr[-500:]}", flush=True)
        time.sleep(5)
    raise RuntimeError(f"TTS failed twice for {out_path}")


# ---- reuse build_subs.py functions (definitions only, no demo section) --
_BUILD_SUBS = Path.home() / "workspace" / "youtube" / "tam-thuc-an-nhien" / "build_subs.py"
_src = _BUILD_SUBS.read_text(encoding="utf-8")
_cut = _src.index("# ---------------- Tập 5 ----------------")
_ns = {}
exec(compile(_src[:_cut], str(_BUILD_SUBS), "exec"), _ns)
speech_segments = _ns["speech_segments"]
word_times = _ns["word_times"]
fmt_srt = _ns["fmt_srt"]


def silences_of(path):
    r = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(path), "-af",
         "silencedetect=noise=-45dB:d=0.3", "-f", "null", "-"],
        capture_output=True, text=True)
    starts = re.findall(r"silence_start: ([\d.]+)", r.stderr)
    ends = re.findall(r"silence_end: ([\d.]+)", r.stderr)
    return list(zip([float(x) for x in starts], [float(x) for x in ends]))


def phonetic_word_map(phrases):
    """Per original word, the phonetic tokens actually spoken.

    Returns (phonetic_phrases, spans) where spans[i] = (tok_start, tok_end)
    indexes into the flat phonetic word list for original word i.
    """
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


def block_word_times(phrases, silences, total_s):
    """Word times for ORIGINAL words, timed on the phonetic audio."""
    phon_phrases, spans, flat = phonetic_word_map(phrases)
    segs = speech_segments(silences, total_s)
    wt = word_times(phon_phrases, segs)  # (phonetic_word, t0, t1)
    assert len(wt) == len(flat), f"word_times gave {len(wt)} for {len(flat)} tokens"
    words = []
    for w, (a, b) in zip(" ".join(phrases).split(), spans):
        words.append((w, wt[a][1], wt[b - 1][2]))
    # phrase cues from the phonetic token spans
    cues, idx = [], 0
    for ph in phrases:
        n = len(ph.split())
        ws = words[idx:idx + n]
        idx += n
        cues.append((max(0.0, ws[0][1] - 0.05), ws[-1][2] + 0.12, ph))
    for i in range(len(cues) - 1):
        if cues[i][1] > cues[i + 1][0]:
            cues[i] = (cues[i][0], cues[i + 1][0] - 0.02, cues[i][2])
    if cues and cues[-1][1] > total_s:
        cues[-1] = (cues[-1][0], total_s - 0.05, cues[-1][2])
    return words, cues


def make_whoosh():
    """0.2s whoosh: rising sine sweep 300->4800 Hz with fast decay, low level."""
    if WHOOSH.exists():
        WHOOSH.unlink()
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         "aevalsrc='0.45*sin(2*PI*(300+4500*t)*t)*exp(-6*t)':duration=0.2:sample_rate=24000",
         "-af", "afade=t=out:st=0:d=0.2", "-ac", "1", str(WHOOSH)])
    d = ffprobe_duration(WHOOSH)
    r = subprocess.run(["ffmpeg", "-i", str(WHOOSH), "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"max_volume: ([-\d.]+) dB", r.stderr)
    print(f"whoosh: {d:.0f} ms, max_volume {m.group(1) if m else '?'} dB")
    assert 150 <= d <= 250, f"whoosh duration off: {d}"
    return WHOOSH


def build_full(block_files, out_path, whoosh_at_ms):
    """Concat blocks with 0.25s silence, whoosh over each pause, ident appended."""
    tmp = Path("/tmp/nhiptin_v2_audio")
    tmp.mkdir(exist_ok=True)
    n = len(block_files)
    # step 1: narration with pauses (source filters are separate chains)
    inputs, chain, srcs = [], [], []
    for i, f in enumerate(block_files):
        inputs += ["-i", str(f)]
        chain.append(f"[{i}:a]")
        if i < n - 1:
            srcs.append(f"anullsrc=r=24000:cl=mono:duration={PAUSE_S}[s{i}]")
            chain.append(f"[s{i}]")
    fc = ";".join(srcs + ["".join(chain) +
                  f"concat=n={2 * n - 1}:v=0:a=1[out]"])
    narr = tmp / f"{out_path.parent.parent.name}-narr.mp3"
    run(["ffmpeg", "-y", "-v", "error"] + inputs +
        ["-filter_complex", fc, "-map", "[out]", "-ar", "24000", "-ac", "1",
         "-b:a", "128k", str(narr)])
    # step 2: mix whoosh at each pause start
    mixed = narr
    if whoosh_at_ms:
        inputs = ["-i", str(narr)] + ["-i", str(WHOOSH)] * len(whoosh_at_ms)
        chains = []
        for j, t in enumerate(whoosh_at_ms):
            chains.append(f"[{j + 1}:a]adelay={int(t)}:all=1,volume=0.6[w{j}]")
        mix_in = "[0:a]" + "".join(f"[w{j}]" for j in range(len(whoosh_at_ms)))
        chains.append(f"{mix_in}amix=inputs={1 + len(whoosh_at_ms)}:normalize=0[out]")
        fc = ";".join(chains)
        mixed = tmp / f"{out_path.parent.parent.name}-mixed.mp3"
        run(["ffmpeg", "-y", "-v", "error"] + inputs +
            ["-filter_complex", fc, "-map", "[out]",
             "-ar", "24000", "-ac", "1", "-b:a", "128k", str(mixed)])
    # step 3: append ident (0.9s) after narration
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mixed), "-i", str(IDENT),
         "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[out]",
         "-map", "[out]", "-ar", "24000", "-ac", "1", "-b:a", "128k",
         str(out_path)])
    return out_path


def main():
    make_whoosh()
    summary = {}
    for name, cfg in VIDEOS.items():
        out_dir = cfg["out_dir"]
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"\n===== {name.upper()} =====", flush=True)
        blocks_out, cues_all, phon_lines = [], [], []
        t_ms = 0.0
        block_files = []
        for bid, label, phrases in cfg["blocks"]:
            orig = " ".join(phrases)
            phon = normalize_for_tts(orig)
            f = out_dir / f"{bid}.mp3"
            if f.exists():
                try:
                    dur0 = ffprobe_duration(f)
                    if dur0 > 0:
                        print(f"[{label}] reusing existing {f.name}: "
                              f"{dur0:.0f} ms", flush=True)
                        dur = dur0
                        sil = silences_of(f)
                        words, cues = block_word_times(phrases, sil, dur / 1000.0)
                        blocks_out.append({
                            "id": bid, "label": label, "phrases": phrases,
                            "tts_text": phon, "phonetic_text": phon,
                            "audio_file": f.name,
                            "start_ms": int(round(t_ms)),
                            "end_ms": int(round(t_ms + dur)),
                            "duration_ms": int(round(dur)),
                            "words": [{"w": w, "start_ms": int(round(t_ms + s * 1000)),
                                       "end_ms": int(round(t_ms + e * 1000))}
                                      for w, s, e in words],
                        })
                        for s, e, txt in cues:
                            cues_all.append((t_ms / 1000.0 + s, t_ms / 1000.0 + e, txt))
                        phon_lines.append(f"[{label}] {bid}.mp3\n  ORIG: {orig}\n  TTS : {phon}\n")
                        block_files.append(f)
                        t_ms += dur + PAUSE_MS
                        continue
                except Exception:
                    pass
            print(f"[{label}] rendering ({len(phrases)} phrases, "
                  f"{len(orig.split())} words)...", flush=True)
            render_tts(phon, f)
            dur = ffprobe_duration(f)
            print(f"[{label}] {f.name}: {dur:.0f} ms", flush=True)
            sil = silences_of(f)
            words, cues = block_word_times(phrases, sil, dur / 1000.0)
            blocks_out.append({
                "id": bid, "label": label, "phrases": phrases,
                "tts_text": phon, "phonetic_text": phon,
                "audio_file": f.name,
                "start_ms": int(round(t_ms)),
                "end_ms": int(round(t_ms + dur)),
                "duration_ms": int(round(dur)),
                "words": [{"w": w, "start_ms": int(round(t_ms + s * 1000)),
                           "end_ms": int(round(t_ms + e * 1000))}
                          for w, s, e in words],
            })
            for s, e, txt in cues:
                cues_all.append((t_ms / 1000.0 + s, t_ms / 1000.0 + e, txt))
            phon_lines.append(f"[{label}] {bid}.mp3\n  ORIG: {orig}\n  TTS : {phon}\n")
            block_files.append(f)
            t_ms += dur + PAUSE_MS
        narr_ms = t_ms - PAUSE_MS  # no trailing pause after last block
        # whoosh at each pause start (end of each block except the last)
        whoosh_at = []
        acc = 0.0
        for b in blocks_out[:-1]:
            acc += b["duration_ms"] + PAUSE_MS
            whoosh_at.append(acc - PAUSE_MS)
        full = out_dir / "full.mp3"
        build_full(block_files, full, whoosh_at)
        full_ms = ffprobe_duration(full)
        # full decode check
        run(["ffmpeg", "-v", "error", "-i", str(full), "-f", "null", "-"])
        ident_start = int(round(narr_ms))
        timeline = {
            "video": name,
            "voice": "3494",
            "speed": 90,
            "blocks": blocks_out,
            "pause_between_blocks_ms": PAUSE_MS,
            "pauses_ms": PAUSE_MS * (len(blocks_out) - 1),
            "whoosh_file": str(WHOOSH),
            "whoosh_ms": 200,
            "whoosh_at_ms": [int(x) for x in whoosh_at],
            "ident": {"file": str(IDENT), "start_ms": ident_start,
                      "end_ms": ident_start + 900, "duration_ms": 900},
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
        print(f"[{name}] narration {narr_ms:.0f} ms + ident 900 ms "
              f"-> full {full_ms:.0f} ms ({full_ms / 1000:.2f}s) "
              f"within_59s={full_ms <= 59000}", flush=True)
        summary[name] = timeline
    print("\nDONE")
    for name, tl in summary.items():
        print(f"{name}: total {tl['total_ms']} ms, "
              f"blocks {[(b['id'], b['duration_ms']) for b in tl['blocks']]}")


if __name__ == "__main__":
    main()
