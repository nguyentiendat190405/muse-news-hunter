#!/usr/bin/env python3
"""News Beat bed for V3 (15/11/2026) — synthesized, no copyrighted music.

Formula reused from ~/workspace/youtube/gpcn3d/remake-ep4/build-audio.sh
(kick 115 BPM sin(2*pi*50*t)*exp(-5*t) + drone 0.5*sin(2*pi*55*t) +
0.35*sin(2*pi*82.41*t)), made LIGHTER for news (kick 0.6 not 0.9,
drone 0.2 not 0.25) and mixed at -26dB (volume 0.05, not GPCN3D -18dB).

Ducking: REAL sidechaincompress (narration as sidechain, threshold 0.03,
ratio 12, attack 10ms, release 300ms, RMS detection). PASS gate: ducked-bed mean level
in pause windows must be >= 6dB above its level in speech windows
(volumedetect per window). If the gate FAILS, the bed is DROPPED —
full.mp3 stays narration+whoosh+ident only, and the report says so.

V3.5 BGM (TEST ONLY, 15/11/2026 — NOT the production standard until Olivia
approves by listening):
  Real royalty-free tracks from Incompetech (Kevin MacLeod, CC BY 4.0,
  attribution required in the Facebook caption) — Pixabay was BLOCKED in
  this environment (browser policy block on pixabay.com + Cloudflare
  Turnstile on the search page; public API does not expose music), and the
  YouTube Audio Library needs a Google sign-in that is not available here.
  See branding/brand.json audio.bgm for track, license and sha256.
  Spec: bed authored at -24 LUFS, sidechain-ducked to -31 dB under
  narration (~7 dB depth), swelled to -18 dB in pauses and under the
  ident tail (+6 dB). Fallback: if the BGM file is missing or the gate
  FAILS, the old synthesized bed is used instead (never silence, never
  an unducked bed).
  Default mode is still the SYNTH bed (production standard V3.4
  unchanged). Use --bgm breaking|roundup|sport to test a BGM track.

Usage:
  python3 build_bed_v3.py --video breaking            # synth bed (default)
  python3 build_bed_v3.py --video breaking --bgm breaking   # BGM test
  python3 build_bed_v3.py --video breaking --bgm auto --vdir output/videos/2026-11-15-breaking-v3.5-bgm-test
Outputs: <vdir>/audio/bed_raw.wav, bed_ducked.wav, bed_report.json
  (synth) or bgm_bed_norm.wav, bgm_bed_ducked.wav, bgm_bed_final.wav,
  bgm_bed_report.json (BGM). full.mp3 is only rewritten on PASS; the
  pre-bed full.mp3 is kept as full_nobed.mp3 for comparison.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# BGM spec (V3.5 TEST): levels in dB relative to the -24 LUFS bed.
BGM_BASE_LUFS = -24.0
BGM_DUCKED_DB = -31.0      # under narration: -24 - 7
BGM_SWELL_DB = -18.0       # pauses + ident tail: -24 + 6
BGM_DUCK_TARGET_DB = 7.0   # sidechain depth target
BGM_SWELL_TARGET_DB = 6.0  # swell lift target
BGM_TRACKS = {  # --bgm value -> brand.json bgm key
    "breaking": "bgm_breaking_urgent",
    "roundup": "bgm_daily_roundup",
    "sport": "bgm_sport_epic",
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"cmd failed ({r.returncode}): {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def ffprobe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip())


def mean_volume(path, start_s, dur_s):
    r = subprocess.run(
        ["ffmpeg", "-ss", f"{start_s:.3f}", "-t", f"{dur_s:.3f}",
         "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True)
    m = re.search(r"mean_volume: ([-\d.]+) dB", r.stderr)
    mx = re.search(r"max_volume: ([-\d.]+) dB", r.stderr)
    if not m:
        return None, None
    return float(m.group(1)), float(mx.group(1))


def measure_lufs(path):
    """Single-pass loudnorm measurement -> integrated LUFS (input_i)."""
    r = subprocess.run(
        ["ffmpeg", "-nostdin", "-i", str(path), "-af",
         "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    m = re.search(r'"input_i"\s*:\s*"([-\d.]+)"', r.stderr)
    if not m:
        return None
    return float(m.group(1))


def build_bed(narr_path, timeline, out_dir):
    narr_ms = timeline["narration_ms"]
    dur = narr_ms / 1000.0
    sr = 24000
    tmp = Path("/tmp/nhiptin_v3_bed")
    tmp.mkdir(exist_ok=True)
    beat = 60 / 115
    # kick-one + loop, drone (same lavfi formulas as GPCN3D ep4)
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         f"aevalsrc='sin(2*PI*50*t)*exp(-5*t)':s={sr}:d={beat}", "-ac", "1",
         str(tmp / "kick-one.wav")])
    run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "200",
         "-i", str(tmp / "kick-one.wav"), "-t", f"{dur:.3f}", "-ac", "1",
         str(tmp / "kick-loop.wav")])
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         f"aevalsrc='0.5*sin(2*PI*55*t)+0.35*sin(2*PI*82.41*t)':s={sr}:d={dur:.3f}",
         "-ac", "1", str(tmp / "drone.wav")])
    # lighter news mix: kick 0.6, drone 0.2
    run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "kick-loop.wav"),
         "-i", str(tmp / "drone.wav"), "-filter_complex",
         "[0:a]volume=0.6[k];[1:a]volume=0.2[d];"
         "[k][d]amix=inputs=2:duration=first:normalize=0",
         "-t", f"{dur:.3f}", str(tmp / "bed_raw.wav")])
    # -26dB bed + real sidechain ducking against the narration
    # Sidechain MUST be the pre-whoosh narration: the whoosh (0.2s at each
    # pause start) would otherwise duck the bed through the whole 0.25s pause.
    pre_whoosh = Path("/tmp/nhiptin_v3_audio") / f"{timeline['video']}-narr.mp3"
    narr_wav = tmp / "narr.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(pre_whoosh),
         "-ar", str(sr), "-ac", "1", str(narr_wav)])
    ducked = out_dir / "bed_ducked.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "bed_raw.wav"),
         "-i", str(narr_wav), "-filter_complex",
         "[0:a]volume=0.05,afade=t=out:st=%.3f:d=0.5[bed];"
         "[bed][1:a]sidechaincompress=threshold=0.03:ratio=12:attack=10:"
         "release=300:detection=rms:makeup=1[ducked]" % max(0.0, dur - 0.5),
         "-map", "[ducked]", "-t", f"{dur:.3f}", str(ducked)])
    # ---- ducking test (same-window comparison, kick-phase proof) ----
    # Compare DUCKED bed vs UNDUCKED bed (same -26dB level, same fade) in
    # IDENTICAL windows, so the 115 BPM kick phase cancels out. The old
    # pause-vs-speech comparison on the ducked file alone was dominated by
    # whether a 0.21s pause window happened to contain a kick pulse.
    raw_scaled = out_dir / "bed_raw_scaled.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "bed_raw.wav"),
         "-af", f"volume=0.05,afade=t=out:st={max(0.0, dur - 0.5):.3f}:d=0.5",
         "-t", f"{dur:.3f}", str(raw_scaled)])
    blocks = timeline["blocks"]
    speech_w, pause_w = [], []
    for b in blocks:
        s, e = b["start_ms"] / 1000.0, b["end_ms"] / 1000.0
        if e - s > 1.0:
            speech_w.append((s + 0.3, e - s - 0.6))  # skip edges
    for a, b in zip(blocks, blocks[1:]):
        ps, pe = a["end_ms"] / 1000.0, b["start_ms"] / 1000.0
        if pe - ps >= 0.2:
            pause_w.append((ps + 0.02, pe - ps - 0.04))
    def avg_db(path, wins):
        vals = [mean_volume(path, s, d)[0] for s, d in wins]
        vals = [v for v in vals if v is not None]
        return (sum(vals) / len(vals)) if vals else None, [round(v, 1) for v in vals]
    sp_raw, sp_raw_list = avg_db(raw_scaled, speech_w)
    sp_duck, sp_duck_list = avg_db(ducked, speech_w)
    pp_raw, pp_raw_list = avg_db(raw_scaled, pause_w)
    pp_duck, pp_duck_list = avg_db(ducked, pause_w)
    depth = (sp_raw - sp_duck) if (sp_raw is not None and sp_duck is not None) else None
    recovery = (pp_raw - pp_duck) if (pp_raw is not None and pp_duck is not None) else None
    # PASS: bed is pushed down >=6dB under speech AND returns to ~full level
    # in pauses (|recovery| <= 3dB).
    passed = depth is not None and depth >= 6.0 and recovery is not None and abs(recovery) <= 3.0
    diff = depth
    report = {
        "video": timeline["video"], "bed_formula": "GPCN3D ep4, lighter (kick 0.6, drone 0.2)",
        "bed_level_db": -26, "bed_volume": 0.05,
        "ducking": "sidechaincompress threshold=0.03 ratio=12 attack=10 release=300 detection=rms (sidechain = narration WITHOUT whoosh, so pauses are not ducked by the whoosh)",
        "speech_windows_raw_db": sp_raw_list,
        "speech_windows_ducked_db": sp_duck_list,
        "pause_windows_raw_db": pp_raw_list,
        "pause_windows_ducked_db": pp_duck_list,
        "ducking_depth_speech_db": round(depth, 1) if depth is not None else None,
        "recovery_in_pause_db": round(recovery, 1) if recovery is not None else None,
        "pause_minus_speech_db": round(depth, 1) if depth is not None else None,
        "gate_db": 6.0, "pass": passed,
    }
    (out_dir / "bed_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return passed, ducked, report


def mix_in_bed(narr_mixed_path, ducked, ident_path, full_out, narr_ms):
    """Mix ducked bed under narration+whoosh, then append ident (bed-free)."""
    tmp = Path("/tmp/nhiptin_v3_bed")
    with_bed = tmp / "narr_with_bed.mp3"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(narr_mixed_path),
         "-i", str(ducked), "-filter_complex",
         "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[out]",
         "-map", "[out]", "-ar", "24000", "-ac", "1", "-b:a", "128k", str(with_bed)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(with_bed), "-i", str(ident_path),
         "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[out]",
         "-map", "[out]", "-ar", "24000", "-ac", "1", "-b:a", "128k", str(full_out)])
    d = ffprobe_duration(full_out)
    assert abs(d * 1000 - (narr_ms + 900)) < 150, f"bed mix duration {d}"
    return d


# ---------------------------------------------------------------- BGM (V3.5 TEST)

def _windows(timeline):
    """(speech windows, pause windows) in seconds, same as build_bed."""
    blocks = timeline["blocks"]
    speech_w, pause_w = [], []
    for b in blocks:
        s, e = b["start_ms"] / 1000.0, b["end_ms"] / 1000.0
        if e - s > 1.0:
            speech_w.append((s + 0.3, e - s - 0.6))
    for a, b in zip(blocks, blocks[1:]):
        ps, pe = a["end_ms"] / 1000.0, b["start_ms"] / 1000.0
        if pe - ps >= 0.2:
            pause_w.append((ps + 0.02, pe - ps - 0.04))
    return speech_w, pause_w


def _avg_db(path, wins):
    vals = [mean_volume(path, s, d)[0] for s, d in wins]
    vals = [v for v in vals if v is not None]
    return ((sum(vals) / len(vals)) if vals else None,
            [round(v, 1) for v in vals])


def build_bgm_bed(narr_path, timeline, out_dir, bgm_path, bgm_meta):
    """Build a ducked+swelled bed from a real BGM track.

    Levels: bed authored at -24 LUFS -> sidechain-ducked ~-31 dB under
    narration -> swelled to -18 dB in pauses + ident tail.
    Returns (passed, bed_final_path, report).
    """
    narr_ms = timeline["narration_ms"]
    total_ms = narr_ms + 900  # + ident tail
    total = total_ms / 1000.0
    narr_s = narr_ms / 1000.0
    sr = 24000
    tmp = Path("/tmp/nhiptin_v3_bgm")
    tmp.mkdir(exist_ok=True)

    # 1) Trim the exact segment that will be used (loop if the track is
    # shorter), measure THAT segment's loudness, and gain it to -24 LUFS.
    # (Measuring the whole file is wrong: e.g. Feral Chase's first 45 s
    # are ~3.3 LUFS quieter than its 67 s average.)
    bed_seg = tmp / "bed_seg.wav"
    run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(bgm_path),
         "-ar", str(sr), "-ac", "1", "-t", f"{total:.3f}", str(bed_seg)])
    lufs = measure_lufs(bed_seg)
    lufs_source = "measured (used segment)"
    if lufs is None:
        lufs = measure_lufs(bgm_path)
        lufs_source = "measured (whole file)"
    if lufs is None:
        lufs = bgm_meta.get("loudness_lufs")
        lufs_source = "brand.json"
    if lufs is None:
        raise RuntimeError(f"cannot measure loudness of {bgm_path}")
    gain_db = BGM_BASE_LUFS - lufs
    bed_norm = out_dir / "bgm_bed_norm.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(bed_seg),
         "-af", f"volume={gain_db:.2f}dB", "-t", f"{total:.3f}", str(bed_norm)])
    norm_lufs = measure_lufs(bed_norm)

    # 2) sidechain ducking vs pre-whoosh narration. Try 3 thresholds,
    # keep the one whose speech depth is closest to the 7 dB target.
    pre_whoosh = Path("/tmp/nhiptin_v3_audio") / f"{timeline['video']}-narr.mp3"
    narr_wav = tmp / "narr.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(pre_whoosh),
         "-ar", str(sr), "-ac", "1", str(narr_wav)])
    speech_w, pause_w = _windows(timeline)
    sp_raw, sp_raw_list = _avg_db(bed_norm, speech_w)
    attempts = []
    best = None
    for thr in (0.03, 0.015, 0.06):
        cand = tmp / f"ducked_{thr}.wav"
        # apad the sidechain to the full total: without it the filter
        # graph EOFs when the (slightly shorter, mp3-rounded) narration
        # ends and the bed loses its ident tail (~44.63s instead of 45.59s).
        run(["ffmpeg", "-y", "-v", "error", "-i", str(bed_norm),
             "-i", str(narr_wav), "-filter_complex",
             f"[1:a]apad=whole_dur={total:.3f}[sc];"
             f"[0:a][sc]sidechaincompress=threshold={thr}:ratio=12:attack=10:"
             f"release=120:detection=rms:makeup=1[ducked]",
             "-map", "[ducked]", "-t", f"{total:.3f}", str(cand)])
        sp_duck, sp_duck_list = _avg_db(cand, speech_w)
        depth = (sp_raw - sp_duck) if (sp_raw is not None and sp_duck is not None) else None
        attempts.append({"threshold": thr,
                         "ducking_depth_speech_db": round(depth, 1) if depth is not None else None})
        if depth is not None and (best is None or abs(depth - BGM_DUCK_TARGET_DB) < abs(best[0] - BGM_DUCK_TARGET_DB)):
            best = (depth, thr, cand, sp_duck, sp_duck_list)
    depth, thr, ducked, sp_duck, sp_duck_list = best

    # 3) swell +6 dB in pause windows and under the ident tail, then
    # fade out over the last 0.4 s. Swell is applied AFTER the compressor
    # (volume expression, per-frame) so it is exact in the windows.
    swell_wins = [(ps, pe) for ps, pe in
                  [(a["end_ms"] / 1000.0, b["start_ms"] / 1000.0)
                   for a, b in zip(timeline["blocks"], timeline["blocks"][1:])]
                  if pe - ps >= 0.2]
    swell_wins.append((narr_s, total))  # ident tail
    expr = "1" + "".join(
        f"+0.995*between(t,{s:.3f},{e:.3f})" for s, e in swell_wins)
    bed_final = out_dir / "bgm_bed_final.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(ducked),
         "-af", f"volume='{expr}':eval=frame,afade=t=out:st={total - 0.4:.3f}:d=0.4",
         "-t", f"{total:.3f}", str(bed_final)])

    # 4) measure the final bed in identical windows.
    sp_fin, sp_fin_list = _avg_db(bed_final, speech_w)
    pp_raw, pp_raw_list = _avg_db(bed_norm, pause_w)
    pp_fin, pp_fin_list = _avg_db(bed_final, pause_w)
    ident_w = [(narr_s, max(0.1, total - 0.4 - narr_s))]  # before fade-out
    id_fin, id_fin_list = _avg_db(bed_final, ident_w)
    lift = (pp_fin - pp_raw) if (pp_fin is not None and pp_raw is not None) else None
    report = {
        "video": timeline["video"], "mode": "BGM (V3.5 TEST — not production standard)",
        "track": bgm_meta.get("track"), "artist": bgm_meta.get("artist"),
        "file": str(bgm_path), "license": bgm_meta.get("license"),
        "track_lufs_measured": lufs, "track_lufs_source": lufs_source,
        "bed_gain_db": round(gain_db, 2), "bed_base_lufs_target": BGM_BASE_LUFS,
        "bed_norm_lufs_measured": norm_lufs,
        "ducking": f"sidechaincompress threshold={thr} ratio=12 attack=10 release=120 detection=rms (sidechain = narration WITHOUT whoosh, apad to full length)",
        "ducking_attempts": attempts,
        "speech_windows_raw_db": sp_raw_list,
        "speech_windows_ducked_db": sp_duck_list,
        "speech_windows_final_db": sp_fin_list,
        "pause_windows_raw_db": pp_raw_list,
        "pause_windows_final_db": pp_fin_list,
        "ident_tail_final_db": id_fin_list,
        "ducking_depth_speech_db": round(depth, 1) if depth is not None else None,
        "swell_lift_pause_db": round(lift, 1) if lift is not None else None,
        "final_speech_mean_db": round(sp_fin, 1) if sp_fin is not None else None,
        "final_pause_mean_db": round(pp_fin, 1) if pp_fin is not None else None,
        "final_ident_mean_db": round(id_fin, 1) if id_fin is not None else None,
        "spec": {"base_db": BGM_BASE_LUFS, "ducked_db": BGM_DUCKED_DB,
                 "swell_db": BGM_SWELL_DB},
        "gate": {"ducking_depth_min_db": 6.0, "swell_lift_db": [4.0, 8.0],
                 "final_speech_db": [BGM_DUCKED_DB - 2, BGM_DUCKED_DB + 2],
                 "final_pause_db": [BGM_SWELL_DB - 2, BGM_SWELL_DB + 2]},
        "pass": bool(
            depth is not None and depth >= 6.0
            and lift is not None and 4.0 <= lift <= 8.0
            and sp_fin is not None and abs(sp_fin - BGM_DUCKED_DB) <= 2.0
            and pp_fin is not None and abs(pp_fin - BGM_SWELL_DB) <= 2.0),
    }
    (out_dir / "bgm_bed_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report["pass"], bed_final, report


def mix_in_bgm_bed(narr_mixed_path, bed_final, ident_path, full_out, narr_ms):
    """Mix BGM bed (full total length, incl. ident tail) under
    narration+whoosh, then overlay the ident at narr end (bed swells under it)."""
    total_ms = narr_ms + 900
    total = total_ms / 1000.0
    tmp = Path("/tmp/nhiptin_v3_bgm")
    with_bed = tmp / "narr_with_bgm.mp3"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(narr_mixed_path),
         "-i", str(bed_final), "-filter_complex",
         "[0:a]apad=whole_dur=%.3f[padded];"
         "[padded][1:a]amix=inputs=2:duration=first:normalize=0[mix]" % total,
         "-map", "[mix]", "-ar", "24000", "-ac", "1", "-b:a", "128k", str(with_bed)])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(with_bed), "-i", str(ident_path),
         "-filter_complex",
         f"[1:a]adelay={narr_ms}:all=1[ident];[0:a][ident]amix=inputs=2:duration=first:normalize=0[out]",
         "-map", "[out]", "-ar", "24000", "-ac", "1", "-b:a", "128k", str(full_out)])
    d = ffprobe_duration(full_out)
    assert abs(d * 1000 - total_ms) < 150, f"bgm mix duration {d}"
    return d


def _bgm_meta(bgm_key):
    bj = json.loads((BASE / "branding" / "brand.json").read_text(encoding="utf-8"))
    return bj.get("audio", {}).get("bgm", {}).get(bgm_key, {})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", choices=["breaking", "roundup", "all"], default="all")
    ap.add_argument("--bgm", choices=["synth", "auto", "breaking", "roundup", "sport"],
                    default="synth",
                    help="synth = V3.4 production bed (default); breaking/roundup/sport/auto = V3.5 BGM TEST")
    ap.add_argument("--vdir", default=None,
                    help="video dir override, e.g. output/videos/2026-11-15-breaking-v3.5-bgm-test (TEST only)")
    args = ap.parse_args()
    keys = ["breaking", "roundup"] if args.video == "all" else [args.video]
    for k in keys:
        if args.vdir:
            vdir = BASE / args.vdir
        else:
            vdir = BASE / "output" / "videos" / f"2026-11-15-{k}-v3"
        adir = vdir / "audio"
        tl = json.loads((adir / "timeline.json").read_text(encoding="utf-8"))
        narr_mixed = adir / "full_narr.mp3"  # narration + whoosh, no ident
        bgm_key = None
        if args.bgm != "synth":
            bgm_key = BGM_TRACKS[k] if args.bgm == "auto" else BGM_TRACKS[args.bgm]
        if bgm_key:
            meta = _bgm_meta(bgm_key)
            bgm_path = BASE / "branding" / "audio" / "bgm" / meta.get("file", "")
            print(f"\n===== BGM BED {k} ({bgm_key}) =====", flush=True)
            if not meta or not bgm_path.exists():
                print(f"[{k}] BGM file missing ({bgm_path}) — FALLBACK to synth bed")
                passed, ducked, rep = build_bed(narr_mixed, tl, adir)
                if passed:
                    import shutil
                    shutil.copyfile(adir / "full.mp3", adir / "full_nobed.mp3")
                    d = mix_in_bed(narr_mixed, ducked, BASE / "branding" / "audio" / "ident.mp3",
                                   adir / "full.mp3", tl["narration_ms"])
                    print(f"[{k}] SYNTH FALLBACK PASS — full.mp3 rewritten, {d:.2f}s")
                else:
                    print(f"[{k}] SYNTH FALLBACK FAIL — NO bed in full.mp3")
                continue
            passed, bed_final, rep = build_bgm_bed(narr_mixed, tl, adir, bgm_path, meta)
            if passed:
                import shutil
                shutil.copyfile(adir / "full.mp3", adir / "full_nobed.mp3")
                d = mix_in_bgm_bed(narr_mixed, bed_final, BASE / "branding" / "audio" / "ident.mp3",
                                   adir / "full.mp3", tl["narration_ms"])
                print(f"[{k}] BGM BED PASS (ducking {rep['ducking_depth_speech_db']}dB, "
                      f"swell +{rep['swell_lift_pause_db']}dB) — full.mp3 rewritten with BGM, {d:.2f}s")
            else:
                print(f"[{k}] BGM BED FAIL — falling back to synth bed")
                passed2, ducked2, rep2 = build_bed(narr_mixed, tl, adir)
                if passed2:
                    import shutil
                    shutil.copyfile(adir / "full.mp3", adir / "full_nobed.mp3")
                    d = mix_in_bed(narr_mixed, ducked2, BASE / "branding" / "audio" / "ident.mp3",
                                   adir / "full.mp3", tl["narration_ms"])
                    print(f"[{k}] SYNTH FALLBACK PASS — full.mp3 rewritten, {d:.2f}s")
                else:
                    print(f"[{k}] SYNTH FALLBACK FAIL — NO bed in full.mp3")
            continue
        print(f"\n===== BED {k} =====", flush=True)
        passed, ducked, rep = build_bed(narr_mixed, tl, adir)
        if passed:
            import shutil
            shutil.copyfile(adir / "full.mp3", adir / "full_nobed.mp3")
            d = mix_in_bed(narr_mixed, ducked, BASE / "branding" / "audio" / "ident.mp3",
                           adir / "full.mp3", tl["narration_ms"])
            print(f"[{k}] BED PASS (ducking {rep['pause_minus_speech_db']}dB) — "
                  f"full.mp3 rewritten with bed, {d:.2f}s")
        else:
            print(f"[{k}] BED FAIL (ducking {rep['pause_minus_speech_db']}dB < 6dB) — "
                  f"NO bed in full.mp3 (narration+whoosh+ident only)")


if __name__ == "__main__":
    main()
