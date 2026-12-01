#!/usr/bin/env python3
"""collect_news.py — RSS -> SQLite (data/news.db). Dedup by URL.
Stdlib only (xml.etree.ElementTree); feedparser absent, pip blocked by PEP 668.
Usage: python3 scripts/collect_news.py [--db PATH]
"""
import argparse, html, json, re, sqlite3, sys, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from config_loader import FEEDS  # noqa: E402  (created below if missing)

SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  url TEXT UNIQUE NOT NULL, title TEXT, source TEXT, published TEXT,
  description TEXT, lang TEXT DEFAULT 'vi',
  discovered_at TEXT, cluster_id INTEGER, verified INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS clusters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  key_title TEXT, topic TEXT, first_seen TEXT, last_seen TEXT,
  article_count INTEGER DEFAULT 0, sources TEXT DEFAULT '[]',
  hot_score REAL, score_detail TEXT, verified INTEGER DEFAULT 0,
  evidence TEXT DEFAULT '{}'
);
"""

def clean(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

def fetch_feed(source, url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (NewsHunter/1.0)"})
    try:
        data = urllib.request.urlopen(req, timeout=timeout).read()
    except Exception as e:
        return [], f"{type(e).__name__}: {e}"
    try:
        root = ET.fromstring(data)
    except Exception as e:
        return [], f"XML parse error: {e}"
    out = []
    for it in root.findall(".//item"):
        title = clean(it.findtext("title"))
        link = (it.findtext("link") or "").strip()
        if not title or not link:
            continue
        out.append({"url": link, "title": title, "source": source,
                    "published": clean(it.findtext("pubDate")),
                    "description": clean(it.findtext("description"))[:500]})
    return out, None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "data" / "news.db"))
    args = ap.parse_args()
    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(args.db)
    con.executescript(SCHEMA)
    now = time.strftime("%Y-%m-%dT%H:%M:%S+07:00", time.localtime())
    total = new = 0
    errors = {}
    for source, url in FEEDS.items():
        items, err = fetch_feed(source, url)
        if err:
            errors[source] = err
            print(f"{source}: ERROR {err}")
            continue
        print(f"{source}: {len(items)} items")
        for it in items:
            total += 1
            cur = con.execute(
                "INSERT OR IGNORE INTO articles (url,title,source,published,description,discovered_at) VALUES (?,?,?,?,?,?)",
                (it["url"], it["title"], it["source"], it["published"], it["description"], now))
            new += cur.rowcount
    con.commit()
    print(f"TOTAL fetched={total} new={new} errors={errors}")
    con.close()

if __name__ == "__main__":
    main()
