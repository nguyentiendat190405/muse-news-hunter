#!/usr/bin/env python3
"""cluster_news.py — group articles about the same event.
Greedy Jaccard clustering on normalized title tokens (stopwords removed).
Dedup is by URL at collect time; this groups same-event coverage.
Usage: python3 scripts/cluster_news.py [--db PATH]
"""
import argparse, json, re, sqlite3, unicodedata
from pathlib import Path

STOP = set("""và của cho với từ đến trong trên tại về sau khi đã đang sẽ được bị có là một các những người năm ngày giờ tin video ảnh trực tiếp xem ngay mới nhất""".split())

def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[^\w\s]", " ", s, flags=re.UNICODE)
    return set(w for w in s.split() if len(w) > 2 and w not in STOP)

def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(Path(__file__).resolve().parent.parent / "data" / "news.db"))
    args = ap.parse_args()
    con = sqlite3.connect(args.db)
    rows = con.execute("SELECT id,url,title,source,published FROM articles ORDER BY published DESC").fetchall()
    clusters = []  # list of dicts {tokens, ids, sources, titles, pubs}
    for rid, url, title, source, pub in rows:
        toks = norm(title)
        best, best_j = None, 0.0
        for c in clusters:
            j = jaccard(toks, c["tokens"])
            if j > best_j:
                best, best_j = c, j
        if best is not None and best_j >= 0.35:
            best["ids"].append(rid)
            best["sources"].add(source)
            best["titles"].append(title)
            best["pubs"].append(pub or "")
            best["tokens"] |= toks
        else:
            clusters.append({"tokens": toks, "ids": [rid], "sources": {source},
                             "titles": [title], "pubs": [pub or ""]})
    con.execute("DELETE FROM clusters")
    for c in clusters:
        key = c["titles"][0]
        pubs = sorted(p for p in c["pubs"] if p)
        con.execute(
            "INSERT INTO clusters (key_title, first_seen, last_seen, article_count, sources) VALUES (?,?,?,?,?)",
            (key, pubs[0] if pubs else "", pubs[-1] if pubs else "",
             len(c["ids"]), json.dumps(sorted(c["sources"]), ensure_ascii=False)))
        cid = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        for rid in c["ids"]:
            con.execute("UPDATE articles SET cluster_id=? WHERE id=?", (cid, rid))
    con.commit()
    print(f"articles={len(rows)} clusters={len(clusters)} multi-article={sum(1 for c in clusters if len(c['ids'])>1)}")
    for c in sorted(clusters, key=lambda x: -len(x["ids"]))[:15]:
        print(f"  x{len(c['ids'])} [{', '.join(sorted(c['sources']))}] {c['titles'][0][:110]}")
    con.close()

if __name__ == "__main__":
    main()
