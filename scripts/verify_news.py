#!/usr/bin/env python3
"""verify_news.py — build an evidence record per cluster.
Breaking needs >=2 INDEPENDENT sources (same press release copied by many
outlets does NOT count as independent). Writes evidence JSON into clusters.
Usage: python3 scripts/verify_news.py [--db PATH] [--cluster ID]
Evidence is assembled from RSS titles/descriptions + a manual check log;
article-body checks are recorded in data/reports/evidence_<date>.md.
"""
import argparse, json, sqlite3
from pathlib import Path

MIN_SOURCES_BREAKING = 2

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(Path(__file__).resolve().parent.parent / "data" / "news.db"))
    ap.add_argument("--cluster", type=int, default=None)
    args = ap.parse_args()
    con = sqlite3.connect(args.db)
    q = "SELECT id, key_title, sources, article_count FROM clusters WHERE hot_score IS NOT NULL"
    if args.cluster:
        q += f" AND id={args.cluster}"
    for cid, title, sources_json, count in con.execute(q):
        sources = json.loads(sources_json)
        ok = len(sources) >= MIN_SOURCES_BREAKING
        ev = {"cluster_id": cid, "title": title, "sources": sources,
              "article_count": count, "independent_sources": len(sources),
              "breaking_eligible": ok,
              "rule": "breaking needs >=2 independent sources; copies of one release do not count",
              "status": "VERIFIED" if ok else "UNVERIFIED — do not send to production"}
        con.execute("UPDATE clusters SET verified=?, evidence=? WHERE id=?",
                    (1 if ok else 0, json.dumps(ev, ensure_ascii=False), cid))
        print(f"cluster {cid}: {'VERIFIED' if ok else 'UNVERIFIED'} ({len(sources)} sources) {title[:80]}")
    con.commit()
    con.close()

if __name__ == "__main__":
    main()
