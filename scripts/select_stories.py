#!/usr/bin/env python3
"""select_stories.py — pick Video 1 (Breaking) + Video 2 (Roundup).
Video 1: highest HotScore VERIFIED cluster. Video 2: 3-5 other VERIFIED
clusters, diverse topics, no overlap with Video 1, no repeat of published
items (checked against data/state.json published_event_ids).
Usage: python3 scripts/select_stories.py [--db PATH] [--date YYYY-MM-DD]
"""
import argparse, json, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "data" / "news.db"))
    args = ap.parse_args()
    state_path = ROOT / "data" / "state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    published = set(state.get("published_event_ids", []))
    con = sqlite3.connect(args.db)
    rows = con.execute(
        "SELECT id, key_title, hot_score, sources FROM clusters WHERE verified=1 AND hot_score IS NOT NULL ORDER BY hot_score DESC").fetchall()
    rows = [r for r in rows if str(r[0]) not in published]
    if not rows:
        print("NO verified stories available — do not produce filler.")
        return
    v1 = rows[0]
    print(f"VIDEO 1 BREAKING: cluster {v1[0]} score={v1[2]} :: {v1[1]}")
    print(f"  sources: {v1[3]}")
    # Roundup: next best, prefer topic diversity (rough keyword buckets)
    def bucket(title):
        t = title.lower().replace(".", "").replace("  ", " ")
        if any(k in t for k in ["u23", "bóng đá", "kyrgyzstan", "thái lan", "sea games", "vô địch", "world cup"]): return "sport"
        if any(k in t for k in ["khởi tố", "bắt", "công an", "tòa", "án "]): return "law"
        if any(k in t for k in ["nổ", "cháy", "bão", "lũ", "tai nạn", "tử vong"]): return "safety"
        if any(k in t for k in ["tổng bí thư", "chủ tịch nước", "thủ tướng", "hội kiến", "asean"]): return "politics"
        if any(k in t for k in ["tỉ", "đồng", "trái phiếu", "doanh nghiệp", "giá"]): return "economy"
        return "other"
    seen = {bucket(v1[1])}
    v2 = []
    for r in rows[1:]:
        b = bucket(r[1])
        if b == bucket(v1[1]):
            continue  # never repeat Video 1's topic bucket in the roundup
        if b in seen and len(v2) >= 2:
            continue
        seen.add(b)
        v2.append(r)
        if len(v2) >= 4:
            break
    print("VIDEO 2 ROUNDUP:")
    for r in v2:
        print(f"  cluster {r[0]} score={r[2]} [{bucket(r[1])}] :: {r[1][:100]}")
    sel = {"video1": {"cluster_id": v1[0], "hot_score": v1[2], "title": v1[1]},
           "video2": [{"cluster_id": r[0], "hot_score": r[2], "title": r[1]} for r in v2]}
    out = ROOT / "data" / "selection.json"
    out.write_text(json.dumps(sel, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out}")
    con.close()

if __name__ == "__main__":
    main()
