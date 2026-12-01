#!/usr/bin/env python3
"""Sync measurement for NHIP TIN 24H V2 (BEFORE) and V3 (AFTER).

Method (same as the Phase-1 sync worker):
  * Ground truth speech boundaries: silencedetect (noise=-45dB) on the
    NARRATION-ONLY audio (V2: per-block mp3s, because full.mp3 has whoosh
    mixed over the pauses; V3: pre-whoosh narration concat). For each
    block boundary: T_end_prev = last speech instant of the previous block,
    T_start_next = first speech instant of the next block.
  * Video transitions: extract frames at 30fps in a +/-1.5s window around
    each boundary, compute mean abs diff between consecutive frames
    (grayscale, downscaled). A slide-left transition is a contiguous run
    of high diff; T_first = first frame of the run, T_full = first stable
    frame after the run.
  * Gate (V3): T_first >= T_end_prev (new frame must not appear while the
    previous block is still speaking) and T_full <= T_start_next + 100ms.

Usage: python3 measure_sync.py --video breaking|roundup|all
Writes output/videos/<ver>/sync_report.json for v2 and v3 and prints a
BEFORE/AFTER table.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
OUTROOT = BASE / "output" / "videos"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"cmd failed: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def silences_of(path, d="0.1"):
    r = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(path), "-af",
         f"silencedetect=noise=-45dB:d={d}", "-f", "null", "-"],
        capture_output=True, text=True)
    starts = re.findall(r"silence_start: ([\d.]+)", r.stderr)
    ends = re.findall(r"silence_end: ([\d.]+)", r.stderr)
    return list(zip([float(x) for x in starts], [float(x) for x in ends]))


def ffprobe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip())


def speech_spans(silences, total):
    """Complement of silences: list of (start, end) speech spans."""
    segs, cur = [], 0.0
    for s, e in silences:
        if s > cur:
            segs.append((cur, s))
        cur = max(cur, e)
    if cur < total:
        segs.append((cur, total))
    return segs


def v2_speech_bounds(vdir):
    """V2: per-block mp3 -> {block: (first_speech_s, last_speech_s)} in full-timeline seconds."""
    tl = json.loads((vdir / "audio" / "timeline.json").read_text())
    bounds = {}
    for b in tl["blocks"]:
        f = vdir / "audio" / b["audio_file"]
        total = ffprobe_duration(f)
        spans = speech_spans(silences_of(f, d="0.1"), total)
        if not spans:
            spans = [(0.0, total)]
        bounds[b["id"]] = (b["start_ms"] / 1000.0 + spans[0][0],
                           b["start_ms"] / 1000.0 + spans[-1][1])
    return tl, bounds


def v3_speech_bounds(vdir, vkey):
    """V3: timeline start/end ARE speech instants (trimmed phrases); verify
    against silencedetect on the pre-whoosh narration concat."""
    tl = json.loads((vdir / "audio" / "timeline.json").read_text())
    narr = Path("/tmp/nhiptin_v3_audio") / f"{vkey}-narr.mp3"
    total = ffprobe_duration(narr)
    spans = speech_spans(silences_of(narr, d="0.1"), total)
    bounds = {}
    for b in tl["blocks"]:
        s, e = b["start_ms"] / 1000.0, b["end_ms"] / 1000.0
        # speech segments overlapping this block's span
        ov = [(max(a, s), min(c, e)) for a, c in spans if c > s and a < e]
        if ov:
            bounds[b["id"]] = (ov[0][0], ov[-1][1])
        else:
            bounds[b["id"]] = (s, e)
    return tl, bounds, spans


def frame_diffs(video_path, t0, t1, tmpdir):
    """Extract 30fps frames in [t0,t1]; return (times, diffs) of consecutive frames."""
    tmpdir.mkdir(parents=True, exist_ok=True)
    for old in tmpdir.glob("f*.jpg"):
        old.unlink()
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}",
         "-i", str(video_path), "-vf", "fps=30,scale=270:480", "-q:v", "4",
         str(tmpdir / "f%04d.jpg")])
    files = sorted(tmpdir.glob("f*.jpg"))
    arrs = []
    for f in files:
        arrs.append(np.asarray(Image.open(f).convert("L"), dtype=np.float32))
    diffs = []
    for a, b in zip(arrs, arrs[1:]):
        diffs.append(float(np.mean(np.abs(a - b))))
    # frame i covers [t0 + i/30, t0 + (i+1)/30); diffs[k] is between frame k and k+1
    times = [t0 + (i + 1) / 30.0 for i in range(len(diffs))]
    return times, diffs


def find_transition(times, diffs, expect_s):
    """Find the contiguous high-diff run nearest the expected boundary."""
    if not diffs:
        return None
    med = float(np.median(diffs))
    thr = max(med * 3.0, 2.0)
    hot = [d > thr for d in diffs]
    # runs of hot
    runs = []
    i = 0
    while i < len(hot):
        if hot[i]:
            j = i
            while j + 1 < len(hot) and hot[j + 1]:
                j += 1
            runs.append((i, j))
            i = j + 1
        else:
            i += 1
    if not runs:
        return {"t_first": None, "t_full": None, "threshold": thr,
                "median_diff": med, "max_diff": max(diffs), "runs": []}
    # run whose centre is closest to expect_s
    def centre(r):
        return (times[r[0]] + times[r[1]]) / 2
    r = min(runs, key=lambda r: abs(centre(r) - expect_s))
    return {"t_first": round(times[r[0]], 3), "t_full": round(times[r[1]] + 1 / 30.0, 3),
            "threshold": round(thr, 2), "median_diff": round(med, 2),
            "max_diff": round(max(diffs), 2),
            "runs": [(round(times[a], 3), round(times[b], 3)) for a, b in runs]}


def measure(vkey, ver):
    vdir = OUTROOT / f"2026-11-15-{vkey}-{ver}"
    video = vdir / "final.mp4"
    tmp = Path(f"/tmp/nhiptin_sync_{vkey}_{ver}")
    if ver == "v2":
        tl, bounds = v2_speech_bounds(vdir)
        verify = None
    else:
        tl, bounds, spans = v3_speech_bounds(vdir, vkey)
        # verify timeline speech instants vs silencedetect (<=120ms tolerance)
        verify = {}
        for b in tl["blocks"]:
            s, e = b["start_ms"] / 1000.0, b["end_ms"] / 1000.0
            verify[b["id"]] = {"timeline_start": s, "measured_start": round(bounds[b["id"]][0], 3),
                               "timeline_end": e, "measured_end": round(bounds[b["id"]][1], 3),
                               "start_err_ms": round((bounds[b["id"]][0] - s) * 1000),
                               "end_err_ms": round((bounds[b["id"]][1] - e) * 1000)}
    blocks = tl["blocks"]
    rows = []
    for prev_b, next_b in zip(blocks, blocks[1:]):
        pid, nid = prev_b["id"], next_b["id"]
        t_end_prev = bounds[pid][1]
        t_start_next = bounds[nid][0]
        expect = next_b["start_ms"] / 1000.0  # timeline boundary (V3 == speech start)
        times, diffs = frame_diffs(video, expect - 1.5, expect + 1.5, tmp)
        tr = find_transition(times, diffs, expect)
        row = {"boundary": f"{pid}->{nid}",
               "timeline_start_next_s": round(expect, 3),
               "speech_end_prev_s": round(t_end_prev, 3),
               "speech_start_next_s": round(t_start_next, 3),
               "t_first_s": tr["t_first"], "t_full_s": tr["t_full"],
               "t_first_minus_speech_end_ms": (round((tr["t_first"] - t_end_prev) * 1000)
                                               if tr["t_first"] is not None else None),
               "t_full_minus_speech_start_ms": (round((tr["t_full"] - t_start_next) * 1000)
                                                if tr["t_full"] is not None else None),
               "diff_threshold": tr["threshold"], "diff_median": tr["median_diff"],
               "diff_max": tr["max_diff"], "runs_s": tr["runs"]}
        # T_first tolerance: one frame (33ms) — the transition start can
        # fall mid-frame, so the first sampled frame of the run may begin
        # up to one frame before the true transition start. Anything
        # earlier than -33ms is a real early transition (V2 was -117..-607ms).
        row["gate_first_ok"] = (row["t_first_minus_speech_end_ms"] is not None
                                and row["t_first_minus_speech_end_ms"] >= -33)
        row["gate_full_ok"] = (row["t_full_minus_speech_start_ms"] is not None
                               and row["t_full_minus_speech_start_ms"] <= 100)
        row["gate"] = "PASS" if (row["gate_first_ok"] and row["gate_full_ok"]) else "FAIL"
        rows.append(row)
    report = {"video": vkey, "version": ver, "verify_timeline_vs_silencedetect": verify,
              "boundaries": rows}
    (vdir / "sync_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", choices=["breaking", "roundup", "all"], default="all")
    args = ap.parse_args()
    keys = ["breaking", "roundup"] if args.video == "all" else [args.video]
    for k in keys:
        for ver in ("v2", "v3"):
            rep = measure(k, ver)
            print(f"\n=== {k} {ver} ===")
            for r in rep["boundaries"]:
                print(f"  {r['boundary']:22s} T_first={r['t_first_s']} "
                      f"(speech_end {r['speech_end_prev_s']}, d={r['t_first_minus_speech_end_ms']}ms) "
                      f"T_full={r['t_full_s']} (speech_start {r['speech_start_next_s']}, "
                      f"d={r['t_full_minus_speech_start_ms']}ms) [{r['gate']}]")
            if rep["verify_timeline_vs_silencedetect"]:
                errs = [(b, v["start_err_ms"], v["end_err_ms"])
                        for b, v in rep["verify_timeline_vs_silencedetect"].items()]
                print("  timeline-vs-silencedetect errs (start/end ms):", errs)


if __name__ == "__main__":
    main()
