#!/usr/bin/env python3
"""score_news.py — HotScore = 0.25V + 0.20E + 0.20F + 0.15C + 0.10R + 0.10T (0-100).
Missing signals are recorded explicitly; engagement has NO live data source,
so E is neutral 50 with confidence lowered — never invent views/searches.
Freshness uses the newest pubDate in the cluster vs now (Asia/Ho_Chi_Minh).
Usage: python3 scripts/score_news.py [--db PATH]
"""
import argparse, json, re, sqlite3
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

TOPIC_HIGH = ["vô địch", "cháy", "bắt", "phạt", "tử vong", "tai nạn", "bão", "lũ",
              "chủ tịch", "thủ tướng", "khởi tố", "động đất", "tăng giá", "giảm giá"]
TOPIC_MID = ["tuyển việt nam", "u23", "sea games", "world cup", "bóng đá"]

def parse_pub(s):
    try:
        dt = parsedate_to_datetime(s)
        if dt and dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None

def freshness_score(newest):
    if not newest:
        return 40, "no pubDate"
    age_h = (datetime.now(timezone.utc) - newest).total_seconds() / 3600
    if age_h <= 3: return 95, f"{age_h:.1f}h old"
    if age_h <= 6: return 85, f"{age_h:.1f}h old"
    if age_h <= 12: return 70, f"{age_h:.1f}h old"
    if age_h <= 24: return 50, f"{age_h:.1f}h old"
    return 25, f"{age_h:.1f}h old"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(Path(__file__).resolve().parent.parent / "data" / "news.db"))
    args = ap.parse_args()
    con = sqlite3.connect(args.db)
    rows = con.execute("SELECT id, key_title, article_count, sources, last_seen FROM clusters").fetchall()
    results = []
    for cid, title, count, sources_json, last_seen in rows:
        sources = json.loads(sources_json)
        t = title.lower()
        # Velocity: article count + source diversity (proxy; no time-series yet)
        v = min(100, 30 + 15 * count + 10 * len(sources))
        # Engagement: NO DATA
        e, e_note = 50, "NO engagement data source (no search/view counts available)"
        # Freshness: need newest pubDate among articles in cluster
        pubs = [r[0] for r in con.execute(
            "SELECT published FROM articles WHERE cluster_id=?", (cid,))]
        parsed = [parse_pub(p) for p in pubs if p]
        parsed = [d for d in parsed if d is not None]
        newest = max(parsed) if parsed else None
        f, f_note = freshness_score(newest)
        # Content potential
        c = 60
        if any(k in t for k in TOPIC_HIGH): c = 85
        elif any(k in t for k in TOPIC_MID): c = 80
        elif any(k in t for k in ["khám phá", "lễ hội", "triển lãm", "du lịch"]): c = 55
        # Vietnam relevance
        r = 90 if any(k in t for k in ["việt nam", "việt", "tp.hcm", "hà nội", "sài gòn"]) else 60
        # Trust: established press + independent sources
        tr = 70 + 10 * min(2, len(sources) - 1) if len(sources) >= 1 else 50
        score = round(0.25*v + 0.20*e + 0.20*f + 0.15*c + 0.10*r + 0.10*tr, 1)
        detail = {"V": v, "E": e, "E_note": e_note, "F": f, "F_note": f_note,
                  "C": c, "R": r, "T": tr, "sources": sources, "articles": count,
                  "confidence": "medium-low (no engagement data; velocity is count proxy)"}
        con.execute("UPDATE clusters SET hot_score=?, score_detail=? WHERE id=?",
                    (score, json.dumps(detail, ensure_ascii=False), cid))
        results.append((score, cid, title, count, sources))
    con.commit()
    print("TOP 10 by HotScore:")
    for score, cid, title, count, sources in sorted(results, reverse=True)[:10]:
        print(f"  {score:5.1f}  x{count} [{', '.join(sources)}] {title[:110]}")
    print(f"clusters>=70: {sum(1 for r in results if r[0]>=70)}  >=50: {sum(1 for r in results if r[0]>=50)}  total={len(results)}")
    con.close()

if __name__ == "__main__":
    main()
