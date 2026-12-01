#!/usr/bin/env python3
"""make_video.py — render a 1080x1920 30fps <=59s Reel from a narration mp3 + images.
Reuses the subtitle engine from ~/workspace/youtube/tam-thuc-an-nhien/build_subs.py
(imported, not rewritten) and the proven segment method:
  1. TTS (voice 3494 speed 90) -> narration.mp3 (done by caller or --tts-text)
  2. silencedetect -45dB d=0.3 -> speech segments
  3. build_subs.build() -> .srt + .ass (gold keywords, 56pt, bottom)
  4. 8 vertical images -> segments SEQUENTIAL (parallel OOM-killed before;
     RAM free ~700MB), zoompan slight, 1080x1920 30fps
  5. concat -> mux narration -> burn .ass -> final mp4
  6. brand overlay: reads branding/brand.json (logo, colors, safe zones) when
     present; falls back to plain render and logs the gap.
Usage: python3 scripts/make_video.py --workdir DIR --phrases-file phrases.txt
       --images img1.webp ... (8) --keywords "kw1,kw2" [--tts-text "..."]
"""
import argparse, json, re, shlex, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# NOTE (2026-11-15): V1 legacy file, reference only — production uses
# composite_v3_4.py + build_v3_audio.py. Vendored copy first for portability.
_VENDOR = ROOT / "scripts" / "_vendor" / "build_subs.py"
_SUBS_PATH = _VENDOR if _VENDOR.exists() else Path("/home/hatch/workspace/youtube/tam-thuc-an-nhien/build_subs.py")
_src = _SUBS_PATH.read_text(encoding="utf-8")
_top = _src.split("# ---------------- Tập 5 ----------------")[0]
_ns = {}
exec(_top, _ns)
build, write_srt, write_ass, fmt_srt = _ns["build"], _ns["write_srt"], _ns["write_ass"], _ns["fmt_srt"]

def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"FAILED: {cmd}\n{r.stderr[-500:]}")
    return r.stdout

def silences(mp3, workdir):
    out = run(f"ffmpeg -y -v info -i narration.mp3 -af silencedetect=noise=-45dB:d=0.3 -f null - 2>&1", workdir)
    sil = re.findall(r"silence_start: ([\d.]+)\nsilence_end: ([\d.]+)", out)
    return [(float(a), float(b)) for a, b in sil]

def duration(path, workdir):
    return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {shlex.quote(str(path))}", workdir).strip())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--phrases-file", required=True)
    ap.add_argument("--images", nargs="+", required=True)
    ap.add_argument("--keywords", default="")
    ap.add_argument("--tts-text", default=None)
    ap.add_argument("--out", default="final.mp4")
    args = ap.parse_args()
    wd = Path(args.workdir)
    wd.mkdir(parents=True, exist_ok=True)
    if args.tts_text:
        run(f"/opt/hatch/bin/tts speak --text {shlex.quote(args.tts_text)} --language vi --voice 3494 --speed 90 --output narration.mp3", wd)
    total = duration("narration.mp3", wd)
    print(f"narration duration={total:.2f}s")
    assert total <= 59.5, f"narration {total:.1f}s > 59s — cut words, do not raise speed"
    phrases = [l.strip() for l in open(args.phrases_file, encoding="utf-8") if l.strip()]
    narration = " ".join(phrases)
    sil = silences("narration.mp3", wd)
    cues = build(phrases, sil, total)
    kws = [k.strip() for k in args.keywords.split(",") if k.strip()]
    for kw in kws:
        assert kw.lower() in narration.lower(), f"KEYWORD NOT VERBATIM: {kw}"
    write_srt(cues, str(wd / "subs.vi.srt"))
    write_ass(cues, kws, str(wd / "subs.ass"))
    print(f"{len(cues)} cues -> subs.vi.srt + subs.ass")
    # segments: sequential, slight zoom (alternate in/out), ~total/8 each
    n = len(args.images)
    seg_durs = [round(total / n, 3)] * n
    seg_durs[-1] = round(total - sum(seg_durs[:-1]), 3)
    concat_lines = []
    for i, (img, d) in enumerate(zip(args.images, seg_durs), 1):
        z = "1.00+0.08*on/{}".format(int(d * 30)) if i % 2 else "1.08-0.08*on/{}".format(int(d * 30))
        run(f"ffmpeg -y -v error -loop 1 -i {shlex.quote(img)} -vf \"scale=1080:1920,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(d*30)}:s=1080x1920:fps=30\" -frames:v {int(d*30)} -c:v libx264 -preset veryfast -pix_fmt yuv420p -r 30 seg{i}.mp4", wd)
        print(f"seg{i} ok {d}s")
        concat_lines.append(f"file 'seg{i}.mp4'")
    (wd / "concat.txt").write_text("\n".join(concat_lines) + "\n")
    run("ffmpeg -y -v error -f concat -safe 0 -i concat.txt -c copy nosub.mp4", wd)
    run("ffmpeg -y -v error -i nosub.mp4 -i narration.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart withaudio.mp4", wd)
    # brand overlay: logo top-left per brand.json when available
    brand = ROOT / "branding" / "brand.json"
    if brand.exists():
        b = json.loads(brand.read_text())
        logo = (b.get("logo", {}) or {}).get("main_dark") or (b.get("logo", {}) or {}).get("main_light") or (b.get("assets", {}) or {}).get("logo_primary")
        # NOTE (15/11): main_dark = white text, correct for dark video backgrounds
        # (main_light = navy text, for light backgrounds). Logo input is a still
        # image: MUST use -loop 1 AND -t {total}, otherwise overlay truncates
        # the video to the logo's 1-frame duration (bug found 15/11 roundup build).
        if logo and (ROOT / "branding" / logo).exists():
            logo_path = ROOT / "branding" / logo
            run(f"ffmpeg -y -v error -i withaudio.mp4 -loop 1 -t {total} -i {shlex.quote(str(logo_path))} -filter_complex \"[1:v]scale=380:-1[logo];[0:v][logo]overlay=60:60[vid]\" -map \"[vid]\" -map 0:a -c:v libx264 -preset veryfast -pix_fmt yuv420p -r 30 -c:a copy branded.mp4", wd)
            src = "branded.mp4"
            print(f"brand logo overlaid from brand.json ({logo})")
        else:
            src = "withaudio.mp4"
            print("WARN: brand.json present but logo file missing — plain render")
    else:
        src = "withaudio.mp4"
        print("WARN: no brand.json yet — plain render (brand pending)")
    run(f"ffmpeg -y -v error -i {src} -vf \"ass=subs.ass\" -c:a copy -c:v libx264 -preset veryfast -pix_fmt yuv420p -r 30 {shlex.quote(args.out)}", wd)
    print(f"FINAL {args.out}: {duration(args.out, wd):.2f}s")
    print("run quality_check.py next — do not publish before QA passes")

if __name__ == "__main__":
    main()
