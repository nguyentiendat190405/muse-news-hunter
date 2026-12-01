#!/usr/bin/env python3
"""collect_metrics.py — fetch Reel performance ONLY from real API data.
Stores views/reach/reactions/comments/shares + hook/format/topic/duration.
Never invent numbers. If the Facebook connection is absent, exits BLOCKED.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def main():
    cfg = json.loads((ROOT / "config.json").read_text())
    if not cfg.get("facebook", {}).get("connected"):
        print("BLOCKED: Facebook not connected — no metrics available. Do not invent numbers.")
        sys.exit(2)
    print("TODO: implement via facebook-cli insights once connected.")
    sys.exit(0)

if __name__ == "__main__":
    main()
