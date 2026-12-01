#!/usr/bin/env python3
"""daily_runner.py — run the full pipeline in order. No cron is created here;
Olivia creates crons after approving. Steps: collect -> cluster -> score ->
verify -> moderate (V3.5 gate, dry-run) -> select -> (scripts + video built
by agent steps) -> QA -> publish (publish refuses until Facebook connected +
auto-publish approved).
Usage: python3 scripts/daily_runner.py [--stage collect|score|moderate|select|all] [--date YYYY-MM-DD]
"""
import argparse, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def run(script, *a):
    print(f"\n=== {script} {' '.join(a)} ===")
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *a])
    if r.returncode != 0:
        print(f"STOP: {script} failed (exit {r.returncode})")
        sys.exit(r.returncode)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all", choices=["collect", "score", "moderate", "select", "all"])
    ap.add_argument("--date", default=None, help="Ngay chay cho stage moderate (YYYY-MM-DD); mac dinh hom nay +07.")
    args = ap.parse_args()
    if args.stage in ("collect", "all"):
        run("collect_news.py")
        run("cluster_news.py")
    if args.stage in ("score", "all"):
        run("score_news.py")
        run("verify_news.py")
    if args.stage in ("moderate", "all"):
        run("moderation_gate.py", *(["--date", args.date] if args.date else []))
    if args.stage in ("select", "all"):
        run("select_stories.py")
    print("\nNext (agent steps): write scripts -> make_video.py -> quality_check.py -> publish_facebook.py (blocked until FB connected + approved).")

if __name__ == "__main__":
    main()
