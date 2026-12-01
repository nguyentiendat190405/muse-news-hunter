#!/usr/bin/env python3
"""publish_facebook.py — STUB/BLOCKED until Facebook is connected.
Confirmed method (from connector docs, NOT yet tested live):
  - Reel: `pages posts create` with 1 MP4 file = Reel.
  - Draft: `pages drafts create` to save a draft.
Do NOT attempt to publish until: Olivia connects Facebook, names the Page,
and approves auto-publish. This script refuses to run until
config.json facebook.connected == true and state.json auto_publish_approved.
Anti-duplicate: checks state.json published_video_hashes + Facebook video ID
before any retry; never re-post after a timeout without checking status.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def main():
    cfg = json.loads((ROOT / "config.json").read_text())
    if not cfg.get("facebook", {}).get("connected"):
        print("BLOCKED: Facebook not connected (facebook-cli me = {}). Olivia must connect Facebook and name the Page.")
        sys.exit(2)
    state_path = ROOT / "data" / "state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if not state.get("auto_publish_approved"):
        print("BLOCKED: auto-publish not approved by Olivia.")
        sys.exit(2)
    print("READY (not implemented live yet): use pages posts create with 1 MP4 = Reel; verify post status; save video ID + URL to state.json.")
    sys.exit(0)

if __name__ == "__main__":
    main()
